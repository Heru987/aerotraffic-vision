# File: ai_worker.py
# Role: Anggota C (AI Engineer) - Nouvaly Zahran
# Deskripsi: Modul Offline Training YOLOv8 dan Runtime AI Processing Worker
#            (7-Step Inference Pipeline + Real-Time Per-Second Carbon Telemetry).

import os
import time
import json
import cv2
import numpy as np
from ultralytics import YOLO


# ==============================================================================
# PARAMETER & SUMBER PERHITUNGAN EMISI CO2 (TRANSPARAN & TERDOKUMENTASI)
# ==============================================================================
# Referensi intensitas emisi rata-rata armada berbasis literatur konversi GRK
# (UK DEFRA / DESNZ GHG Conversion Factors & IPCC Mobile Combustion Baseline):
#   - Car (Mobil Penumpang)  : ~200 g CO2/km  x 0.10 km (100 m) = 20 g / lintasan
#   - Bus (Angkutan Besar)   : ~1000 g CO2/km x 0.10 km (100 m) = 100 g / lintasan
#   - Truck (Angkutan Berat) : ~1500 g CO2/km x 0.10 km (100 m) = 150 g / lintasan
EMISSION_SEGMENT_KM = 0.10       # Panjang segmen jalan observasi kamera (~100 meter)
EMISSION_TRAVERSAL_SEC = 5.0     # Estimasi waktu tempuh melintasi segmen 100 m (~72 km/jam)
EMISSION_FACTORS_PER_KM = {
    "car": 200.0,
    "bus": 1000.0,
    "truck": 1500.0,
}
CO2_THRESHOLDS = {
    "good_rate_gs": 35.0,        # <= 35 g CO2/detik : Baik / Lancar (<= ~8 mobil atau tanpa konvoi berat)
    "danger_rate_gs": 75.0,      # >= 75 g CO2/detik : Bahaya / Padat Emisi Tinggi (dominasi bus/truk/padat)
    "good_crossing_per_min": 1200.0,
    "danger_crossing_per_min": 2500.0,
}


def compute_crossing_factors(segment_km: float = EMISSION_SEGMENT_KM) -> dict:
    """Menurunkan faktor emisi per lintasan (gram CO2) dari g/km x panjang segmen (km)."""
    return {
        cls_name: round(ef_km * segment_km, 2)
        for cls_name, ef_km in EMISSION_FACTORS_PER_KM.items()
    }


def classify_emission_status(rate_gs: float, good_limit: float = 35.0, danger_limit: float = 75.0) -> str:
    """Mengklasifikasikan status emisi real-time menjadi BAIK, WASPADA, atau BAHAYA."""
    if rate_gs <= good_limit:
        return "BAIK"
    if rate_gs < danger_limit:
        return "WASPADA"
    return "BAHAYA"


def _resolve_class_map(model) -> dict:
    """
    Memetakan indeks kelas pada bobot model secara otomatis agar kompatibel
    baik dengan model custom 3-kelas (0:car, 1:bus, 2:truck) maupun model COCO
    pretrained yolov8n.pt (2:car, 5:bus, 7:truck).
    """
    target_names = {"car", "bus", "truck"}
    resolved = {}
    names_dict = getattr(model, "names", {}) or {}
    for cls_id, cls_label in names_dict.items():
        norm = str(cls_label).strip().lower()
        if norm in target_names:
            resolved[int(cls_id)] = norm
    if not resolved:
        resolved = {0: "car", 1: "bus", 2: "truck"}
    return resolved


def train_offline_model(data_yaml_path: str = "traffic_dataset.yaml"):
    """
    Tahap Offline Model Development: Melatih model YOLOv8 pada dataset lalu lintas.
    """
    model = YOLO("yolov8n.pt")
    results = model.train(
        data=data_yaml_path,
        epochs=50,
        imgsz=640,
        batch=16,
        project="traffic_intelligence_exp",
        name="yolov8n_traffic_v1",
        pretrained=True,
    )
    return results


class LineCrossingCounter:
    """
    Mengimplementasikan geometri perpotongan garis (Side B <-> Side A) dan 4 syarat validasi counting.
    """

    def __init__(self, line_start: tuple, line_end: tuple, class_factors: dict):
        self.p1 = np.array(line_start, dtype=float)
        self.p2 = np.array(line_end, dtype=float)
        self.class_factors = class_factors  # Faktor emisi CO2 (gram per lintasan)
        self.previous_positions = {}        # Posisi bottom-center sebelumnya per track_id
        self.counted_ids = set()            # Mencegah double counting (Syarat ke-4)
        self.events = []                    # Log lengkap kejadian perpotongan
        self.counts = {
            "car": {"IN": 0, "OUT": 0},
            "bus": {"IN": 0, "OUT": 0},
            "truck": {"IN": 0, "OUT": 0},
        }

    def _get_side(self, point: np.ndarray) -> float:
        """Menentukan sisi titik terhadap garis menggunakan cross product 2D."""
        v = self.p2 - self.p1
        w = point - self.p1
        return float(v[0] * w[1] - v[1] * w[0])

    def _segments_intersect(self, q1: np.ndarray, q2: np.ndarray) -> bool:
        """Memeriksa apakah segmen gerak kendaraan (q1 -> q2) memotong segmen garis hitung (p1 -> p2)."""
        def ccw(A, B, C):
            return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])

        return (ccw(self.p1, q1, q2) != ccw(self.p2, q1, q2)) and (
            ccw(self.p1, self.p2, q1) != ccw(self.p1, self.p2, q2)
        )

    def check_and_record(
        self,
        track_id: int,
        vehicle_class: str,
        bottom_center: tuple,
        video_time_str: str,
        video_second: int,
    ):
        # Syarat 1: Track ID harus ada (valid) dan masuk dalam kelas target
        if track_id is None or vehicle_class not in self.counts:
            return None

        curr_pos = np.array(bottom_center, dtype=float)

        if track_id in self.previous_positions:
            prev_pos = self.previous_positions[track_id]
            prev_side = self._get_side(prev_pos)
            curr_side = self._get_side(curr_pos)

            # Syarat 2: Berpindah sisi (Side B <-> Side A)
            # Syarat 3: Lintasan memotong segmen garis hitung
            # Syarat 4: Track ID belum pernah dihitung sebelumnya
            if (
                (prev_side * curr_side < 0)
                and self._segments_intersect(prev_pos, curr_pos)
                and (track_id not in self.counted_ids)
            ):
                direction = "IN" if (prev_side < 0 and curr_side > 0) else "OUT"
                self.counted_ids.add(track_id)
                self.counts[vehicle_class][direction] += 1
                event_co2 = round(float(self.class_factors.get(vehicle_class, 0.0)), 2)

                event = {
                    "second": int(video_second),
                    "time": video_time_str,
                    "track_id": int(track_id),
                    "class": vehicle_class,
                    "direction": direction,
                    "co2_grams": event_co2,
                    "line": "Main_Counting_Line_01",
                }
                self.events.append(event)
                self.previous_positions[track_id] = curr_pos
                return event

        self.previous_positions[track_id] = curr_pos
        return None

    def get_summary_and_co2(self) -> dict:
        """Menghitung agregasi total per kelas dan estimasi metrik turunan CO2."""
        total_co2_grams = 0.0
        class_totals = {}
        co2_by_class_grams = {}
        for cls_name, dir_counts in self.counts.items():
            cls_total = dir_counts["IN"] + dir_counts["OUT"]
            cls_co2 = cls_total * self.class_factors.get(cls_name, 0.0)
            class_totals[cls_name] = cls_total
            co2_by_class_grams[cls_name] = round(cls_co2, 2)
            total_co2_grams += cls_co2

        return {
            "counts_by_class_and_dir": {
                k: dict(v) for k, v in self.counts.items()
            },
            "total_by_class": class_totals,
            "co2_by_class_grams": co2_by_class_grams,
            "grand_total": sum(class_totals.values()),
            "estimated_co2_grams": round(total_co2_grams, 2),
            "estimated_co2_kg": round(total_co2_grams / 1000.0, 4),
        }


def _build_per_second_timeline(
    per_sec_active_samples: dict,
    events: list,
    co2_factors: dict,
    max_second: int,
    traversal_sec: float = EMISSION_TRAVERSAL_SEC,
) -> list:
    """
    Menyusun deret waktu per detik (0 .. max_second) dari pengamatan nyata setiap detik video:
    - Kepadatan kendaraan aktif per kelas di zona observasi
    - Laju emisi sesaat di koridor jalan (gram CO2 / detik) -> berfluktuasi naik-turun per detik
    - Kejadian perpotongan garis dan emisi crossing per detik
    - Akumulasi kumulatif kendaraan & emisi CO2
    """
    timeline = []
    cum_car = 0
    cum_bus = 0
    cum_truck = 0
    cum_in = 0
    cum_out = 0
    cum_co2_g = 0.0

    events_by_sec = {}
    for ev in events:
        events_by_sec.setdefault(int(ev["second"]), []).append(ev)

    for sec in range(max_second + 1):
        samples = per_sec_active_samples.get(sec, [])
        if samples:
            avg_car = sum(s["car"] for s in samples) / len(samples)
            avg_bus = sum(s["bus"] for s in samples) / len(samples)
            avg_truck = sum(s["truck"] for s in samples) / len(samples)
        else:
            avg_car = avg_bus = avg_truck = 0.0

        active_total = avg_car + avg_bus + avg_truck
        # Laju emisi sesaat (g CO2 / detik) dari kendaraan aktif yang melintasi koridor ~100 m
        active_co2_rate_gs = (
            avg_car * co2_factors["car"]
            + avg_bus * co2_factors["bus"]
            + avg_truck * co2_factors["truck"]
        ) / max(0.5, traversal_sec)

        sec_events = events_by_sec.get(sec, [])
        cr_car = sum(1 for e in sec_events if e["class"] == "car")
        cr_bus = sum(1 for e in sec_events if e["class"] == "bus")
        cr_truck = sum(1 for e in sec_events if e["class"] == "truck")
        cr_in = sum(1 for e in sec_events if e["direction"] == "IN")
        cr_out = sum(1 for e in sec_events if e["direction"] == "OUT")
        cr_co2_g = sum(float(e["co2_grams"]) for e in sec_events)

        cum_car += cr_car
        cum_bus += cr_bus
        cum_truck += cr_truck
        cum_in += cr_in
        cum_out += cr_out
        cum_co2_g += cr_co2_g
        cum_total = cum_car + cum_bus + cum_truck

        timeline.append(
            {
                "second": sec,
                "time_label": f"{sec // 60:02d}:{sec % 60:02d}",
                "active_car": round(avg_car, 2),
                "active_bus": round(avg_bus, 2),
                "active_truck": round(avg_truck, 2),
                "active_total": round(active_total, 2),
                "active_co2_rate_gs": round(active_co2_rate_gs, 2),
                "emission_status": classify_emission_status(
                    active_co2_rate_gs,
                    CO2_THRESHOLDS["good_rate_gs"],
                    CO2_THRESHOLDS["danger_rate_gs"],
                ),
                "crossing_car": cr_car,
                "crossing_bus": cr_bus,
                "crossing_truck": cr_truck,
                "crossing_in": cr_in,
                "crossing_out": cr_out,
                "crossing_total": len(sec_events),
                "crossing_co2_g": round(cr_co2_g, 2),
                "cum_car": cum_car,
                "cum_bus": cum_bus,
                "cum_truck": cum_truck,
                "cum_in": cum_in,
                "cum_out": cum_out,
                "cum_vehicles": cum_total,
                "cum_co2_grams": round(cum_co2_g, 2),
                "cum_co2_kg": round(cum_co2_g / 1000.0, 4),
            }
        )
    return timeline


def _draw_video_hud(
    frame: np.ndarray,
    video_time_str: str,
    total_dur_str: str,
    summary: dict,
    active_rate_gs: float,
    status: str,
):
    """Menambahkan HUD telemetri real-time pada bagian atas kiri frame video beranotasi."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (16, 14), (730, 126), (12, 18, 34), -1)
    cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, frame)
    cv2.rectangle(frame, (16, 14), (730, 126), (56, 189, 248), 2)

    status_bgr = {
        "BAIK": (129, 211, 52),
        "WASPADA": (36, 191, 251),
        "BAHAYA": (113, 113, 248),
    }.get(status, (226, 232, 240))

    c_dir = summary["counts_by_class_and_dir"]
    t_in = sum(v["IN"] for v in c_dir.values())
    t_out = sum(v["OUT"] for v in c_dir.values())
    by_cls = summary["total_by_class"]

    cv2.putText(
        frame,
        f"AEROTRAFFIC-VISION | VIDEO {video_time_str} / {total_dur_str}",
        (30, 42),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (248, 250, 252),
        2,
    )
    cv2.putText(
        frame,
        f"Total: {summary['grand_total']} (IN:{t_in} OUT:{t_out}) | Car:{by_cls['car']} Bus:{by_cls['bus']} Truck:{by_cls['truck']}",
        (30, 74),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.58,
        (248, 189, 56),
        2,
    )
    cv2.putText(
        frame,
        f"Laju CO2: {active_rate_gs:5.1f} g/s [{status}] | Akumulasi: {summary['estimated_co2_grams']:,.0f} g",
        (30, 108),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.60,
        status_bgr,
        2,
    )


def run_inference_worker(
    video_source: str = "test_traffic.mp4",
    model_weights: str = "best_traffic_yolov8n.pt",
    line_coords: tuple = ((50, 380), (1380, 380)),
    output_state_file: str = "runtime_dashboard_state.json",
    output_video_file: str = "annotated_stream.mp4",
    output_browser_video: str = "annotated_browser.mp4",
    segment_km: float = EMISSION_SEGMENT_KM,
    traversal_sec: float = EMISSION_TRAVERSAL_SEC,
):
    """
    7-Step Inference Pipeline (Frame to Insight) yang berjalan di AI Worker terpisah.
    Menghasilkan video beranotasi dan state JSON lengkap termasuk deret waktu emisi per detik.
    """
    co2_factors = compute_crossing_factors(segment_km)

    # Fallback ke pretrained yolov8n jika bobot custom belum tersedia
    active_weights = model_weights if os.path.exists(model_weights) else "yolov8n.pt"
    print(f"[AI WORKER] Memuat model: {active_weights}")
    model = YOLO(active_weights)
    class_map = _resolve_class_map(model)
    print(f"[AI WORKER] Pemetaan kelas aktif: {class_map}")

    tracker_cfg = "bytetrack_custom.yaml" if os.path.exists("bytetrack_custom.yaml") else "bytetrack.yaml"
    counter = LineCrossingCounter(line_coords[0], line_coords[1], co2_factors)

    emission_methodology = {
        "segment_length_km": segment_km,
        "segment_length_m": int(round(segment_km * 1000)),
        "traversal_time_sec": traversal_sec,
        "factors_per_km_g": EMISSION_FACTORS_PER_KM,
        "factors_per_crossing_g": co2_factors,
        "per_active_vehicle_rate_gs": {
            k: round(v / max(0.5, traversal_sec), 2) for k, v in co2_factors.items()
        },
        "thresholds": CO2_THRESHOLDS,
        "source_note": (
            "Faktor emisi berasal dari rata-rata intensitas emisi literatur konversi GRK "
            "(DEFRA/IPCC baseline: Car ~200 g/km, Bus ~1000 g/km, Truck ~1500 g/km) "
            "dikalikan panjang koridor observasi kamera (~100 m = 0.1 km)."
        ),
    }

    if not os.path.exists(video_source):
        print(f"[AI WORKER ERROR] Berkas {video_source} tidak ditemukan.")
        with open(output_state_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "camera_status": "FAILED / SOURCE DISCONNECTED",
                    "active_model": active_weights,
                    "class_mapping_used": class_map,
                    "processing_fps": 0.0,
                    "current_frame": 0,
                    "video_fps": 25.0,
                    "total_frames": 0,
                    "duration_sec": 0.0,
                    "line_coords": [list(line_coords[0]), list(line_coords[1])],
                    "emission_methodology": emission_methodology,
                    "summary": counter.get_summary_and_co2(),
                    "recent_events": [],
                    "all_events": [],
                    "per_second_timeline": [],
                },
                f,
                indent=2,
            )
        return

    cap = cv2.VideoCapture(video_source)
    if not cap.isOpened():
        with open(output_state_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "camera_status": "FAILED / CANNOT OPEN VIDEO",
                    "active_model": active_weights,
                    "class_mapping_used": class_map,
                    "processing_fps": 0.0,
                    "current_frame": 0,
                    "video_fps": 25.0,
                    "total_frames": 0,
                    "duration_sec": 0.0,
                    "line_coords": [list(line_coords[0]), list(line_coords[1])],
                    "emission_methodology": emission_methodology,
                    "summary": counter.get_summary_and_co2(),
                    "recent_events": [],
                    "all_events": [],
                    "per_second_timeline": [],
                },
                f,
                indent=2,
            )
        return

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps_video = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames_est = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
    dur_est_sec = int(total_frames_est / fps_video) if fps_video > 0 else 0
    total_dur_str = f"{dur_est_sec // 60:02d}:{dur_est_sec % 60:02d}"

    # Pastikan koordinat garis sesuai resolusi video input
    x_min = max(0, min(width - 1, int(line_coords[0][0])))
    x_max = max(x_min + 10, min(width - 1, int(line_coords[1][0])))
    y_line = max(10, min(height - 10, int(line_coords[0][1])))
    active_line = ((x_min, y_line), (x_max, y_line))
    counter.p1 = np.array(active_line[0], dtype=float)
    counter.p2 = np.array(active_line[1], dtype=float)

    writer = cv2.VideoWriter(
        output_video_file,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps_video,
        (width, height),
    )

    frame_idx = 0
    per_sec_active_samples = {}
    fps_samples = []
    class_colors = {
        "car": (248, 189, 56),     # Biru cerah (BGR)
        "bus": (252, 132, 192),    # Ungu cerah (BGR)
        "truck": (11, 158, 245),   # Oranye (BGR)
    }

    print(f"[AI WORKER] Mulai inferensi pada {video_source} ({width}x{height} @ {fps_video:.2f} FPS)...")
    while cap.isOpened():
        t_start = time.time()

        # STEP 1: Read frame
        ret, frame = cap.read()
        if not ret:
            break
        frame_idx += 1
        video_sec = int((frame_idx - 1) / fps_video)
        video_time_str = f"{video_sec // 60:02d}:{video_sec % 60:02d}"

        # STEP 2 & STEP 3: Detect boxes + classes AND Assign persistent track IDs
        results = model.track(
            frame,
            persist=True,
            tracker=tracker_cfg,
            conf=0.30,
            iou=0.50,
            agnostic_nms=True,
            verbose=False,
        )[0]

        # Visualisasi counting line pada frame
        cv2.line(frame, active_line[0], active_line[1], (0, 140, 255), 3)
        cv2.putText(
            frame,
            f"COUNTING LINE (Y={y_line}px)",
            (active_line[0][0] + 6, max(20, y_line - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 165, 255),
            2,
        )

        active_frame_counts = {"car": 0, "bus": 0, "truck": 0}

        if results.boxes is not None and results.boxes.id is not None:
            boxes = results.boxes.xyxy.cpu().numpy()
            track_ids = results.boxes.id.int().cpu().tolist()
            cls_ids = results.boxes.cls.int().cpu().tolist()
            confs = results.boxes.conf.cpu().tolist()

            for box, track_id, cls_id, conf in zip(boxes, track_ids, cls_ids, confs):
                if cls_id not in class_map:
                    continue
                x1, y1, x2, y2 = map(int, box)
                cls_name = class_map[cls_id]

                # STEP 4: Find bottom-center point
                bc_x = int((x1 + x2) / 2)
                bc_y = int(y2)

                # Hitung kendaraan aktif yang berada di koridor jalan teramati
                if x_min <= bc_x <= x_max:
                    active_frame_counts[cls_name] += 1

                # STEP 5 & STEP 6: Check line crossing & Record event
                counter.check_and_record(
                    track_id, cls_name, (bc_x, bc_y), video_time_str, video_sec
                )

                # Anotasi visual pada video
                is_counted = track_id in counter.counted_ids
                color = (0, 255, 100) if is_counted else class_colors.get(cls_name, (255, 200, 0))
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                cv2.circle(frame, (bc_x, bc_y), 5, (0, 0, 255), -1)
                label = f"ID:{track_id} {cls_name} ({conf:.2f})"
                cv2.putText(frame, label, (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)

        per_sec_active_samples.setdefault(video_sec, []).append(active_frame_counts)

        # Hitung laju emisi instan frame ini untuk HUD video
        frame_rate_gs = (
            active_frame_counts["car"] * co2_factors["car"]
            + active_frame_counts["bus"] * co2_factors["bus"]
            + active_frame_counts["truck"] * co2_factors["truck"]
        ) / max(0.5, traversal_sec)
        frame_status = classify_emission_status(
            frame_rate_gs, CO2_THRESHOLDS["good_rate_gs"], CO2_THRESHOLDS["danger_rate_gs"]
        )
        summary_now = counter.get_summary_and_co2()
        _draw_video_hud(frame, video_time_str, total_dur_str, summary_now, frame_rate_gs, frame_status)

        proc_fps = 1.0 / max(1e-5, (time.time() - t_start))
        fps_samples.append(proc_fps)
        writer.write(frame)

        # STEP 7: Update dashboard state secara periodik
        if frame_idx % 25 == 0:
            timeline_partial = _build_per_second_timeline(
                per_sec_active_samples, counter.events, co2_factors, video_sec, traversal_sec
            )
            state_payload = {
                "camera_status": "ONLINE / STREAMING",
                "active_model": active_weights,
                "class_mapping_used": {str(k): v for k, v in class_map.items()},
                "processing_fps": round(float(np.mean(fps_samples[-25:])), 1),
                "current_frame": frame_idx,
                "video_fps": round(float(fps_video), 2),
                "total_frames": total_frames_est,
                "duration_sec": round(frame_idx / fps_video, 2),
                "line_coords": [list(active_line[0]), list(active_line[1])],
                "emission_methodology": emission_methodology,
                "summary": summary_now,
                "recent_events": counter.events[-15:],
                "all_events": counter.events,
                "per_second_timeline": timeline_partial,
            }
            with open(output_state_file, "w", encoding="utf-8") as f:
                json.dump(state_payload, f, indent=2)

    cap.release()
    writer.release()

    # Flush final state lengkap hingga frame & detik terakhir
    max_second = int((frame_idx - 1) / fps_video) if frame_idx > 0 else 0
    final_timeline = _build_per_second_timeline(
        per_sec_active_samples, counter.events, co2_factors, max_second, traversal_sec
    )
    avg_proc_fps = round(float(np.mean(fps_samples)), 1) if fps_samples else 0.0
    final_state = {
        "camera_status": "ONLINE / STREAMING",
        "active_model": active_weights,
        "class_mapping_used": {str(k): v for k, v in class_map.items()},
        "processing_fps": avg_proc_fps,
        "current_frame": frame_idx,
        "video_fps": round(float(fps_video), 2),
        "total_frames": frame_idx,
        "duration_sec": round(frame_idx / fps_video, 2),
        "line_coords": [list(active_line[0]), list(active_line[1])],
        "emission_methodology": emission_methodology,
        "summary": counter.get_summary_and_co2(),
        "recent_events": counter.events[-15:],
        "all_events": counter.events,
        "per_second_timeline": final_timeline,
    }
    with open(output_state_file, "w", encoding="utf-8") as f:
        json.dump(final_state, f, indent=2)

    print(
        f"[AI WORKER] Inferensi selesai: {frame_idx} frame, "
        f"{final_state['summary']['grand_total']} kendaraan, "
        f"{final_state['summary']['estimated_co2_grams']} g CO2, "
        f"avg {avg_proc_fps} FPS."
    )

    # Otomatis konversi ke format H264 yang dapat diputar langsung di browser
    try:
        import imageio_ffmpeg
        import subprocess

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [
            ffmpeg_exe,
            "-y",
            "-i",
            output_video_file,
            "-vcodec",
            "libx264",
            "-crf",
            "26",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            output_browser_video,
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print(f"[AI WORKER] Video kompatibel browser siap: {output_browser_video}")
    except Exception as e:
        print("[AI WORKER] Info konversi browser video:", e)


if __name__ == "__main__":
    run_inference_worker()
