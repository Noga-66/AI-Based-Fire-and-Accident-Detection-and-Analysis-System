"""Inference helpers for the supplied Ain_CNN_simple model."""
from collections import Counter
from pathlib import Path
import math
import cv2
import numpy as np
from tensorflow import keras
import tensorflow as tf

CLASSES = ("Fire", "Smoke", "Accident", "Normal")
IMG_SIZE = 128
MAX_SAMPLE_FRAMES = 240
MODEL_PATH = Path(__file__).resolve().parent / "ain_cnn_simple.keras"


def load_model():
    model = keras.models.load_model(MODEL_PATH, compile=False)
    if tuple(model.input_shape[1:]) != (IMG_SIZE, IMG_SIZE, 3) or model.output_shape[-1] != len(CLASSES):
        raise ValueError("The model must accept 128 × 128 RGB images and return four probabilities.")
    return model


def infer_batch(model, images):
    # Rescaling 1/255 is already inside the supplied model. Do NOT divide here.
    probs = np.asarray(model(np.asarray(images, dtype=np.uint8), training=False))
    if probs.ndim != 2 or probs.shape[1] != len(CLASSES) or not np.isfinite(probs).all():
        raise ValueError("Unexpected model output.")
    return probs


def decode_image(data):
    # Replicate notebook image decoding and bilinear resize, including its uint8 cast.
    rgb = tf.io.decode_image(data, channels=3, expand_animations=False)
    small = tf.cast(tf.image.resize(rgb, [IMG_SIZE, IMG_SIZE]), tf.uint8).numpy()
    return rgb.numpy(), small


def predict_image(model, data):
    _, small = decode_image(data)
    probs = infer_batch(model, small[None])[0]
    return {"kind": "image", "label": CLASSES[int(probs.argmax())],
            "scores": probs.tolist(), "score": float(probs.max())}


def predict_video(model, path, every_seconds=0.5, on_progress=None):
    """Use the notebook's per-frame vote, with bounded memory and sampling."""
    video = cv2.VideoCapture(str(path))
    if not video.isOpened():
        video.release()
        raise ValueError("Could not open this video codec or file.")
    fps = float(video.get(cv2.CAP_PROP_FPS))
    if not math.isfinite(fps) or fps <= 0:
        fps = 25.0
    count = float(video.get(cv2.CAP_PROP_FRAME_COUNT))
    total = int(count) if math.isfinite(count) and count > 0 else 0
    step = max(1, int(fps * every_seconds))
    frames, times, rows = [], [], []
    i = 0
    truncated = False

    def flush():
        if not frames:
            return
        probs = infer_batch(model, np.stack(frames))
        for at, p in zip(times, probs):
            idx = int(p.argmax())
            rows.append({"Time (s)": round(at, 2), "Class": CLASSES[idx],
                         "Score": float(p[idx]), **{c: float(v) for c, v in zip(CLASSES, p)}})
        frames.clear()
        times.clear()

    try:
        while True:
            ok, frame = video.read()
            if not ok:
                break
            if i % step == 0:
                if len(rows) + len(frames) >= MAX_SAMPLE_FRAMES:
                    truncated = True
                    break
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(cv2.resize(frame, (IMG_SIZE, IMG_SIZE)))
                times.append(i / fps)
                if len(frames) >= 32:
                    flush()
            i += 1
            if on_progress and i % max(1, int(fps)) == 0:
                on_progress(min(0.98, i / total) if total else None, len(rows) + len(frames))
        flush()
    finally:
        video.release()
    if not rows:
        raise ValueError("No readable video frames were found.")
    votes = Counter(row["Class"] for row in rows)
    label = votes.most_common(1)[0][0]
    return {"kind": "video", "label": label, "score": votes[label] / len(rows),
            "scores": [votes[c] / len(rows) for c in CLASSES], "votes": [votes[c] for c in CLASSES],
            "rows": rows, "truncated": truncated, "interval": every_seconds,
            "tie": sum(v == votes[label] for v in votes.values()) > 1}
