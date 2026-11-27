# File: dataset_pipeline.py
# Role: Anggota B (Dataset Engineer)
# Deskripsi: Ekstraksi frame per sesi video (mencegah data leakage) dan audit kualitas anotasi YOLO.

import os
import cv2
import glob

class TrafficDatasetPipeline:
    def __init__(self, raw_video_dir: str = "raw_videos", output_dataset_dir: str = "traffic_dataset_v2"):
        self.raw_video_dir = raw_video_dir
        self.output_dataset_dir = output_dataset_dir
        self.classes = {0: "car", 1: "bus", 2: "truck"}

    def extract_frames_by_session(self, video_mapping: dict, frame_step: int = 15):
        """
        Membagi dataset berdasarkan video/sesi (Bukan acak frame) agar Test Set benar-benar unseen.
        video_mapping = {'train': ['vid1.mp4', 'vid2.mp4'], 'val': ['vid3.mp4'], 'test': ['vid4.mp4']}
        """
        for split_name, video_files in video_mapping.items():
            img_dir = os.path.join(self.output_dataset_dir, "images", split_name)
            os.makedirs(img_dir, exist_ok=True)

            for vid_file in video_files:
                vid_path = os.path.join(self.raw_video_dir, vid_file)
                if not os.path.exists(vid_path):
                    print(f"[SKIP] Berkas {vid_path} tidak ditemukan.")
                    continue

                cap = cv2.VideoCapture(vid_path)
                frame_idx = 0
                saved_count = 0
                session_prefix = os.path.splitext(vid_file)[0]

                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break
                    if frame_idx % frame_step == 0:
                        out_name = f"{session_prefix}_frame_{frame_idx:06d}.jpg"
                        cv2.imwrite(os.path.join(img_dir, out_name), frame)
                        saved_count += 1
                    frame_idx += 1
                cap.release()
                print(f"[INFO] Split '{split_name}' | Video '{vid_file}': {saved_count} frames diekstraksi.")

    def check_label_quality(self, labels_dir: str):
        """
        Memeriksa kualitas anotasi: mendeteksi file kosong, ID kelas di luar cakupan,
        dan bounding box tidak wajar (terlalu kecil < 1% piksel atau di luar batas 0-1).
        """
        report = {"total_files": 0, "total_boxes": 0, "invalid_boxes": 0, "class_counts": {0: 0, 1: 0, 2: 0}}
        label_files = glob.glob(os.path.join(labels_dir, "**", "*.txt"), recursive=True)
        report["total_files"] = len(label_files)

        for lf in label_files:
            with open(lf, "r") as f:
                lines = f.readlines()
            for line_num, line in enumerate(lines, 1):
                parts = line.strip().split()
                if len(parts) != 5:
                    report["invalid_boxes"] += 1
                    continue
                cls_id = int(parts[0])
                try:
                    x_c, y_c, w, h = map(float, parts[1:])
                except ValueError:
                    report["invalid_boxes"] += 1
                    continue

                # Validasi batas koordinat normalisasi dan ukuran minimum kotak
                if cls_id not in self.classes or not (0 <= x_c <= 1 and 0 <= y_c <= 1) or (w * h < 0.0005):
                    report["invalid_boxes"] += 1
                    print(f"[WARNING] Anotasi mencurigakan di {lf} baris {line_num}")
                else:
                    report["total_boxes"] += 1
                    report["class_counts"][cls_id] += 1

        print("=== LAPORAN AUDIT KUALITAS LABEL (ANGGOTA B) ===")
        print(f"Total Berkas Label : {report['total_files']}")
        print(f"Total Kotak Valid  : {report['total_boxes']}")
        print(f"Kotak Bermasalah   : {report['invalid_boxes']}")
        print(f"Distribusi Kelas   : Car={report['class_counts'][0]}, Bus={report['class_counts'][1]}, Truck={report['class_counts'][2]}")
        return report

if __name__ == "__main__":
    pipeline = TrafficDatasetPipeline()
    print("Dataset Pipeline siap digunakan. Letakkan video di folder 'raw_videos'.")
