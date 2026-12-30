"""Optionale Videoanbindung für MediaPipe Pose Landmarker."""

from dataclasses import dataclass
from pathlib import Path
from typing import List

from .serve_analysis import ServeObservation
from .pose_adapter import observations_from_pose_landmarks
from .serve_phase_detector import ServePhaseFrame, classify_serve_phases


@dataclass(frozen=True)
class VideoFrameAnalysis:
    frame_index: int
    timestamp_ms: int
    observations: List[ServeObservation]
    phase: str = "nicht_beurteilbar"
    phase_confidence: float = 0.0
    phase_explanation: str = ""


def sample_frame_indices(total_frames: int, frame_step: int, max_frames: int):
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
    arm_side: str = "right",
) -> List[VideoFrameAnalysis]:
    """Analysiert ein lokales Video und ordnet Frames grobe Aufschlagphasen zu.

    arm_side ist der Schlagarm aus Sicht des Spielers: 'left' oder 'right'.
    Die Phasenerkennung ist heuristisch und noch nicht mit echten Aufschlägen
    validiert. Es wird kein Ballkontakt erkannt.
    """
    if frame_step < 1 or max_frames < 1:
        raise ValueError("frame_step und max_frames müssen positiv sein")
    if not 0.0 <= min_visibility <= 1.0:
        raise ValueError("min_visibility muss zwischen 0 und 1 liegen")
    if arm_side not in ("left", "right"):
        raise ValueError("arm_side muss 'left' oder 'right' sein")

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
            "Für die Videoanalyse werden OpenCV und MediaPipe benötigt."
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

    raw_frames = []
    phase_frames = []
    frame_index = 0
    processed_frames = 0
    last_timestamp_ms = -1
    shoulder_index, wrist_index = (
        (11, 15) if arm_side == "left" else (12, 16)
    )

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
                    wrist_y = shoulder_y = None
                    confidence = 0.0
                    if result.pose_landmarks:
                        landmarks = result.pose_landmarks[0]
                        observations = observations_from_pose_landmarks(
                            landmarks, min_visibility=min_visibility
                        )
                        if len(landmarks) > max(shoulder_index, wrist_index):
                            shoulder = landmarks[shoulder_index]
                            wrist = landmarks[wrist_index]
                            shoulder_visibility = getattr(shoulder, "visibility", 1.0)
                            wrist_visibility = getattr(wrist, "visibility", 1.0)
                            confidence = min(
                                float(shoulder_visibility or 0.0),
                                float(wrist_visibility or 0.0),
                            )
                            if confidence >= min_visibility:
                                shoulder_y = float(shoulder.y)
                                wrist_y = float(wrist.y)

                    raw_frames.append((frame_index, timestamp_ms, observations))
                    phase_frames.append(
                        ServePhaseFrame(
                            timestamp_ms=timestamp_ms,
                            wrist_y=wrist_y,
                            shoulder_y=shoulder_y,
                            confidence=confidence,
                        )
                    )
                    last_timestamp_ms = timestamp_ms
                    processed_frames += 1
                frame_index += 1
    finally:
        capture.release()

    labels = classify_serve_phases(phase_frames, min_visibility=min_visibility)
    analyses = []
    for (idx, timestamp, observations), label in zip(raw_frames, labels):
        tagged = [
            ServeObservation(
                phase=label.phase,
                metric=item.metric,
                value=item.value,
                unit=item.unit,
                confidence=min(item.confidence, label.confidence),
            )
            for item in observations
        ]
        analyses.append(
            VideoFrameAnalysis(
                frame_index=idx,
                timestamp_ms=timestamp,
                observations=tagged,
                phase=label.phase,
                phase_confidence=label.confidence,
                phase_explanation=label.explanation,
            )
        )
    return analyses
