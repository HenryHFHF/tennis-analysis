"""Optionale Videoanbindung für MediaPipe Pose Landmarker.

Die Abhängigkeiten werden erst beim Aufruf importiert. Dadurch bleibt die
restliche CourtPro-AI-Grundlage auch ohne OpenCV/MediaPipe nutzbar.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List

from .serve_analysis import ServeObservation
from .pose_adapter import observations_from_pose_landmarks


@dataclass(frozen=True)
class VideoFrameAnalysis:
    frame_index: int
    timestamp_ms: int
    observations: List[ServeObservation]


def sample_frame_indices(total_frames: int, frame_step: int, max_frames: int):
    """Liefert begrenzte, gleichmäßig verteilte Frame-Indizes."""
    if total_frames < 0:
        raise ValueError("total_frames darf nicht negativ sein")
    if frame_step < 1:
        raise ValueError("frame_step muss mindestens 1 sein")
    if max_frames < 1:
        raise ValueError("max_frames muss mindestens 1 sein")

    return list(range(0, total_frames, frame_step))[:max_frames]


def analyze_video_file(
    video_path: str,
    model_asset_path: str,
    frame_step: int = 5,
    max_frames: int = 300,
    min_visibility: float = 0.35,
) -> List[VideoFrameAnalysis]:
    """Analysiert begrenzt Videoframes und gibt reine Messbeobachtungen zurück.

    Benötigt optional installierte Pakete 'opencv-python-headless' und
    'mediapipe' sowie eine lokal vorhandene MediaPipe .task Modelldatei.
    Es werden keine Videos hochgeladen oder an externe Dienste gesendet.
    """
    if frame_step < 1 or max_frames < 1:
        raise ValueError("frame_step und max_frames müssen positiv sein")
    if not 0.0 <= min_visibility <= 1.0:
        raise ValueError("min_visibility muss zwischen 0 und 1 liegen")

    video_file = Path(video_path)
    model_file = Path(model_asset_path)
    if not video_file.is_file():
        raise FileNotFoundError(f"Videodatei nicht gefunden: {video_file}")
    if not model_file.is_file():
        raise FileNotFoundError(f"MediaPipe-Modell nicht gefunden: {model_file}")

    try:
        import cv2
        import mediapipe as mp
    except ImportError as exc:
        raise RuntimeError(
            "Für die Videoanalyse werden OpenCV und MediaPipe benötigt. "
            "Installiere die optionalen CourtPro-AI-Abhängigkeiten."
        ) from exc

    capture = cv2.VideoCapture(str(video_file))
    if not capture.isOpened():
        capture.release()
        raise ValueError("Die Videodatei konnte nicht geöffnet werden.")

    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
    if fps <= 0.0:
        fps = 30.0

    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model_file)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_poses=1,
    )

    analyses = []
    frame_index = 0
    processed_frames = 0
    last_timestamp_ms = -1

    try:
        with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
            while processed_frames < max_frames:
                success, frame = capture.read()
                if not success:
                    break

                if frame_index % frame_step == 0:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    mp_image = mp.Image(
                        image_format=mp.ImageFormat.SRGB,
                        data=rgb_frame,
                    )
                    timestamp_ms = int(round(frame_index * 1000.0 / fps))
                    timestamp_ms = max(timestamp_ms, last_timestamp_ms + 1)
                    result = landmarker.detect_for_video(mp_image, timestamp_ms)

                    observations = []
                    if result.pose_landmarks:
                        observations = observations_from_pose_landmarks(
                            result.pose_landmarks[0],
                            min_visibility=min_visibility,
                        )

                    analyses.append(
                        VideoFrameAnalysis(
                            frame_index=frame_index,
                            timestamp_ms=timestamp_ms,
                            observations=observations,
                        )
                    )
                    last_timestamp_ms = timestamp_ms
                    processed_frames += 1

                frame_index += 1
    finally:
        capture.release()

    return analyses
