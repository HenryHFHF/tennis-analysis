"""Kostenlose lokale Bewegungsanalyse für CourtPro AI.

Die erste Ausbaustufe erkennt Körper-Landmarks in Tennisvideos und zeichnet
ein Skelett-Overlay ein. Sie bewertet noch keine Aufschlagtechnik.
"""
from pathlib import Path
import tempfile

import cv2
import mediapipe as mp


def analysiere_video(video_bytes: bytes, max_sekunden: int = 30):
    """Gibt ein annotiertes MP4 und eine kurze, vorsichtige Auswertung zurück."""
    if not video_bytes:
        raise ValueError("Die Videodatei ist leer.")

    with tempfile.TemporaryDirectory() as temp_dir:
        eingang = Path(temp_dir) / "eingang_video"
        ausgang = Path(temp_dir) / "courtpro_ai_analyse.mp4"
        eingang.write_bytes(video_bytes)

        capture = cv2.VideoCapture(str(eingang))
        if not capture.isOpened():
            raise ValueError("Das Video konnte nicht gelesen werden.")

        fps = capture.get(cv2.CAP_PROP_FPS)
        if not fps or fps < 1 or fps > 120:
            fps = 25.0
        breite = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        hoehe = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if breite < 2 or hoehe < 2:
            capture.release()
            raise ValueError("Die Videogröße konnte nicht erkannt werden.")

        # Für eine stabile Verarbeitung auf dem kostenlosen App-Server verkleinern.
        faktor = min(1.0, 960 / max(breite, hoehe))
        ziel_breite = max(2, int(breite * faktor))
        ziel_hoehe = max(2, int(hoehe * faktor))
        writer = cv2.VideoWriter(
            str(ausgang),
            cv2.VideoWriter_fourcc(*"mp4v"),
            fps,
            (ziel_breite, ziel_hoehe),
        )
        if not writer.isOpened():
            capture.release()
            raise RuntimeError("Das Analysevideo konnte nicht erstellt werden.")

        pose = mp.solutions.pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        frame_limit = int(fps * max_sekunden)
        frame_count = 0
        detected_frames = 0
        visibility_total = 0.0
        visibility_samples = 0

        try:
            while frame_count < frame_limit:
                ok, frame = capture.read()
                if not ok:
                    break
                if faktor != 1.0:
                    frame = cv2.resize(frame, (ziel_breite, ziel_hoehe))

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = pose.process(rgb)
                if result.pose_landmarks:
                    detected_frames += 1
                    landmarks = result.pose_landmarks.landmark
                    sichtbarkeiten = [
                        float(p.visibility)
                        for p in landmarks
                        if p.visibility is not None
                    ]
                    if sichtbarkeiten:
                        visibility_total += sum(sichtbarkeiten) / len(sichtbarkeiten)
                        visibility_samples += 1
                    mp.solutions.drawing_utils.draw_landmarks(
                        frame,
                        result.pose_landmarks,
                        mp.solutions.pose.POSE_CONNECTIONS,
                        landmark_drawing_spec=mp.solutions.drawing_styles.get_default_pose_landmarks_style(),
                    )

                writer.write(frame)
                frame_count += 1
        finally:
            capture.release()
            writer.release()
            pose.close()

        if frame_count == 0 or not ausgang.exists() or ausgang.stat().st_size == 0:
            raise ValueError("Im Video wurden keine auswertbaren Einzelbilder gefunden.")

        output_bytes = ausgang.read_bytes()
        anteil = detected_frames / frame_count * 100
        mittlere_sichtbarkeit = (
            visibility_total / visibility_samples if visibility_samples else 0.0
        )
        bericht = {
            "frames": frame_count,
            "dauer": frame_count / fps,
            "erkennungsquote": anteil,
            "sichtbarkeit": mittlere_sichtbarkeit * 100,
            "video": output_bytes,
        }
        return bericht
