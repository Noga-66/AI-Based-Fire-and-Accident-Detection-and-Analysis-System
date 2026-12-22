"""Sampling and reporting helpers for the offline dashboard."""
from pathlib import Path
import cv2
import math
import tempfile
import io
import csv

EVENTS = ("Accident", "Fire", "Smoke")
LABELS = (*EVENTS, "None detected", "Unclear")

def sample_video(upload, predict):
    """Sample approximately once per second using the reported frame rate."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / ("clip" + Path(upload.name).suffix.lower())
        path.write_bytes(upload.getbuffer())
        cap = cv2.VideoCapture(str(path))
        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            if not cap.isOpened() or not math.isfinite(fps) or fps <= 0:
                raise ValueError("Cannot read video. Try an MP4 encoded with H.264.")
            total = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            total = total if math.isfinite(total) and total > 0 else 0
            frame_number = 0
            second = 0
            while cap.grab():
                if frame_number >= round(second * fps):
                    ok, frame = cap.retrieve()
                    if not ok:
                        raise ValueError("Cannot decode a video frame.")
                    h, w = frame.shape[:2]
                    if max(h,w) > 1280:
                        scale = 1280 / max(h,w)
                        frame = cv2.resize(frame,(max(1,round(w*scale)),max(1,round(h*scale))))
                    ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY,95])
                    if not ok:
                        raise ValueError("Cannot encode video frame.")
                    yield second, predict(encoded.tobytes()), frame, min(1.,(frame_number+1)/total) if total else None
                    second = max(second+1, math.ceil((frame_number+1)/fps - .5/fps))
                frame_number += 1
            if not frame_number:
                raise ValueError("No readable video frames.")
            if total and frame_number+1 < total:
                raise ValueError("Video decoding ended early. Try another encoding.")
        finally:
            cap.release()

def detected_events(rows, video):
    """Return event starts. Video requires two adjacent matching frames."""
    events = []
    previous = confirmed = None
    for t,label in rows:
        if not video:
            if label in EVENTS: events.append((t, label))
        elif previous == label and confirmed != label:
            confirmed = label
            if label in EVENTS:
                events.append((max(0,t-1),label))
        previous = label
    return events

def export_csv(rows):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["seconds","prediction"])
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")
