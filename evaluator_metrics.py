# File: evaluator_metrics.py
# Role: Anggota D (Data Scientist) - Andrew Setiawan
# Deskripsi: Menghitung metrik evaluasi 3 dimensi (Detection, Counting, Application),
#            mendeteksi ID Switch, dan memverifikasi kalkulasi emisi CO2 serta ambang batas.

import json
import os
import numpy as np
from ultralytics import YOLO


class TrafficSystemEvaluator:
    def __init__(self, model_path: str = "best_traffic_yolov8n.pt", data_yaml: str = "traffic_dataset.yaml"):
        self.model_path = model_path
        self.data_yaml = data_yaml
        # Asal angka: DEFRA/IPCC g CO2/km x panjang segmen 0.1 km (100 meter)
        self.segment_length_km = 0.10
        self.traversal_sec = 5.0
        self.factors_per_km = {"car": 200.0, "bus": 1000.0, "truck": 1500.0}
        self.co2_factors = {
            k: round(v * self.segment_length_km, 2) for k, v in self.factors_per_km.items()
        }
        self.thresholds_gs = {"good_limit": 35.0, "danger_limit": 75.0}

    def evaluate_detection_metrics(self):
        """
        1. Dimensi Deteksi: Menghitung Precision, Recall, mAP per kelas pada Unseen Test Set.
        """
        model = YOLO(self.model_path)
        metrics = model.val(data=self.data_yaml, split="test", verbose=False)
        return {
            "precision_mean": round(float(metrics.box.mp), 4),
            "recall_mean": round(float(metrics.box.mr), 4),
            "map50_mean": round(float(metrics.box.map50), 4),
            "map50_95_mean": round(float(metrics.box.map), 4),
            "map50_by_class": {
                "car": round(float(metrics.box.maps[0]), 4),
                "bus": round(float(metrics.box.maps[1]), 4),
                "truck": round(float(metrics.box.maps[2]), 4),
            },
        }

    def evaluate_counting_and_id_switches(self, ground_truth_videos: dict, system_predicted_videos: dict, track_logs: list):
        """
        2. Dimensi Counting: Menghitung Absolute Error per video, Mean Absolute Counting Error (MAE),
           serta akurasi hitungan dan kejadian ID Switch.
        """
        video_errors = {}
        abs_errors_list = []

        for vid_name, gt_counts in ground_truth_videos.items():
            pred_counts = system_predicted_videos.get(vid_name, {})
            gt_total = sum(gt_counts.values())
            pred_total = sum(pred_counts.values())

            class_abs_err = {cls: abs(gt_counts[cls] - pred_counts.get(cls, 0)) for cls in gt_counts}
            total_abs_err = abs(gt_total - pred_total)
            accuracy_pct = (1.0 - (total_abs_err / max(1, gt_total))) * 100.0

            video_errors[vid_name] = {
                "ground_truth_total": gt_total,
                "predicted_total": pred_total,
                "class_absolute_error": class_abs_err,
                "video_absolute_error": total_abs_err,
                "counting_accuracy_pct": round(accuracy_pct, 2),
            }
            abs_errors_list.append(total_abs_err)

        mae_counting = float(np.mean(abs_errors_list)) if abs_errors_list else 0.0

        id_switches = 0
        for log in track_logs:
            if log.get("spatial_jump_px", 100) < 25 and log.get("prev_id") != log.get("curr_id"):
                id_switches += 1

        return {
            "per_video_evaluation": video_errors,
            "mean_absolute_counting_error_mae": round(mae_counting, 2),
            "total_id_switches_detected": id_switches,
        }

    def calculate_derived_co2_metric(self, crossings_by_class: dict) -> dict:
        """
        Menghitung metrik turunan CO2 sesuai formula:
        Estimated CO2 = Sigma (crossings_by_class * (EF_km * segment_length_km))
        """
        breakdown_grams = {}
        total_grams = 0.0
        for cls_name, count in crossings_by_class.items():
            factor = self.co2_factors.get(cls_name, 0.0)
            g_val = count * factor
            breakdown_grams[cls_name] = round(g_val, 2)
            total_grams += g_val

        return {
            "formula": "Estimated CO2 = Sum(crossings_by_class * (EF_km * segment_length_km))",
            "segment_length_km": self.segment_length_km,
            "factors_per_km_g": self.factors_per_km,
            "factors_grams": self.co2_factors,
            "breakdown_grams": breakdown_grams,
            "total_co2_grams": round(total_grams, 2),
            "total_co2_kg": round(total_grams / 1000.0, 4),
            "scientific_limitation": (
                "Faktor menggunakan baseline DEFRA/IPCC untuk segmen 100 meter (0.1 km). "
                "Bukan sensor gas buang langsung karena belum memperhitungkan kendaraan listrik (EV), "
                "kecepatan sesaat, jenis BBM spesifik, dan muatan."
            ),
        }

    def evaluate_realtime_timeline(self, state_file: str = "runtime_dashboard_state.json") -> dict:
        """
        Menganalisis distribusi zona emisi Baik / Waspada / Bahaya dari timeline per detik aktual.
        """
        if not os.path.exists(state_file):
            return {"error": f"{state_file} tidak ditemukan"}
        with open(state_file, "r", encoding="utf-8") as f:
            state = json.load(f)
        timeline = state.get("per_second_timeline", [])
        if not timeline:
            return {"error": "per_second_timeline kosong"}

        rates = [row["active_co2_rate_gs"] for row in timeline]
        good_sec = sum(1 for r in rates if r <= self.thresholds_gs["good_limit"])
        warn_sec = sum(1 for r in rates if self.thresholds_gs["good_limit"] < r < self.thresholds_gs["danger_limit"])
        danger_sec = sum(1 for r in rates if r >= self.thresholds_gs["danger_limit"])
        peak_row = max(timeline, key=lambda x: x["active_co2_rate_gs"])
        min_row = min(timeline, key=lambda x: x["active_co2_rate_gs"])

        return {
            "total_seconds_analyzed": len(timeline),
            "min_rate_gs": min_row["active_co2_rate_gs"],
            "min_at_second": min_row["time_label"],
            "max_rate_gs": peak_row["active_co2_rate_gs"],
            "peak_at_second": peak_row["time_label"],
            "mean_rate_gs": round(float(np.mean(rates)), 2),
            "zones_seconds": {"BAIK": good_sec, "WASPADA": warn_sec, "BAHAYA": danger_sec},
            "thresholds_gs": self.thresholds_gs,
            "summary": state.get("summary", {}),
        }


if __name__ == "__main__":
    evaluator = TrafficSystemEvaluator()
    timeline_report = evaluator.evaluate_realtime_timeline("runtime_dashboard_state.json")
    print("=== LAPORAN EVALUASI REAL-TIME & EMISI CO2 (ANGGOTA D) ===")
    print(json.dumps(timeline_report, indent=2))
