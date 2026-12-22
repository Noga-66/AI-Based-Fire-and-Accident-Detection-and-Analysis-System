"""Inference with the saved training settings."""
from pathlib import Path
import io, csv, sys, cv2
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow import keras

import zipfile, tempfile
from contextlib import contextmanager

@contextmanager
def model_files(root):
    if (root / "Ain_CNN_Results.zip").is_file():
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(root / "Ain_CNN_Results.zip") as z:
            for name in ("Ain_CNN.keras", "model_info.csv"):
                (Path(tmp) / name).write_bytes(z.read(name))
            yield Path(tmp)
    else:
        yield root

def load_predictor(root):
    with model_files(root) as folder:
        with (folder / "model_info.csv").open(encoding="utf-8") as f:
            metadata = next(csv.DictReader(f))
        labels = metadata["classes"].split("|")
        if labels != ["Fire", "Smoke", "Accident", "Normal"]:
            raise ValueError("Unexpected class order.")
        answers = ["Fire", "Smoke", "Accident", "None detected", "Unclear"]
        MIN_SCORE = float(metadata["min_score"])
        MIN_GAP = float(metadata["min_gap"])
        SIZE = int(metadata["size"])
        model = keras.models.load_model(str(folder / "Ain_CNN.keras"), compile=False, safe_mode=True)
        USE_FLIP = bool(int(metadata.get("use_flip", "0")))


    def encode_for_cnn(bgr):
        if bgr is None or bgr.size == 0:
            raise ValueError("Unreadable image")
        resized = cv2.resize(bgr, (SIZE, SIZE), interpolation=cv2.INTER_LINEAR)
        ok, encoded = cv2.imencode(".jpg", resized, [cv2.IMWRITE_JPEG_QUALITY, 95])
        if not ok:
            raise ValueError("JPEG encoding failed")
        return encoded.tobytes()

    def tensor_from_jpeg(encoded):
        rgb = tf.io.decode_jpeg(encoded, channels=3)
        return tf.ensure_shape(tf.cast(rgb, tf.float32) / 255., [SIZE, SIZE, 3])

    def decode(raw):
        if not 0 < len(raw) <= 12 * 1024**2:
            raise ValueError("The maximum image size is 12 MB.")
        with Image.open(io.BytesIO(raw)) as img:
            if img.width * img.height > 24_000_000 or img.format not in ("JPEG","PNG","BMP","WEBP"):
                raise ValueError("Use a supported image with no more than 24 million pixels.")
        bgr = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        return tensor_from_jpeg(encode_for_cnn(bgr))

    def decide(scores):
        scores = np.asarray(scores)
        if scores.ndim != 2 or scores.shape[1] != len(labels) or not np.isfinite(scores).all():
            raise ValueError("Invalid model output")
        ranked = np.sort(scores, axis=1)
        best = ranked[:, -1]
        gap = best - ranked[:, -2]
        unsure = (best < MIN_SCORE) | (gap < MIN_GAP) | (gap == 0)
        return np.where(unsure, len(labels), scores.argmax(axis=1))

    def score_batch(images, use_flip):
        scores = model(images, training=False)
        if use_flip:
            scores = (scores + model(tf.image.flip_left_right(images), training=False)) * 0.5
        return scores.numpy()

    def predict_bytes(raw):
        x = decode(raw)
        scores = score_batch(x[None], USE_FLIP)
        return answers[int(decide(scores)[0])]

    return predict_bytes
