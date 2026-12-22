"""Eye of the City — Streamlit dashboard for the supplied CNN."""
import hashlib
import os
from pathlib import Path
import tempfile
import time

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "ain_cnn_simple.keras"
CLASSES = ("Fire", "Smoke", "Accident", "Normal")
COLORS = {"Fire": "#ff706a", "Smoke": "#ffbd66", "Accident": "#57baff", "Normal": "#43dea2"}
ICONS = {"Fire": "🔥", "Smoke": "☁", "Accident": "🚗", "Normal": "✓"}
DESCRIPTIONS = {
    "Fire": "The model detected visual patterns associated with fire.",
    "Smoke": "The model detected visual patterns associated with smoke.",
    "Accident": "The model detected visual patterns associated with a road accident.",
    "Normal": "The model classified the scene as normal; this does not guarantee safety.",
}
st.set_page_config(page_title="AIN • Eye of the City", page_icon="◉", layout="wide", initial_sidebar_state="collapsed")
st.markdown("<style>" + (ROOT / "style.css").read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)


def markup(value):
    st.markdown(value, unsafe_allow_html=True)


@st.cache_resource(show_spinner=False)
def get_model():
    from engine import load_model
    return load_model()


def heading(title, icon, subtitle):
    markup(f'<div class="panel-heading"><i>{icon}</i>{title}</div><div class="panel-sub">{subtitle}</div>')


def legend():
    markup('<div class="class-legend">' + "".join(
        f'<div class="legend-card"><i class="legend-dot" style="--c:{COLORS[c]}"></i>{ICONS[c]} &nbsp;{c}</div>'
        for c in CLASSES) + "</div>")


def scan_animation():
    return '<div class="scan-stage"><div class="scan-grid"></div><div class="scan-line"></div><b>ANALYZING VISUAL PATTERNS</b></div>'


def render_result(result):
    label = result["label"]
    video = result["kind"] == "video"
    score_name = "Frame vote share" if video else "Model probability"
    markup(f'''<div class="result" style="--c:{COLORS[label]}">
      <div class="result-top"><div><small><i class="indicator"></i>{"Majority classification" if video else "Top classification"}</small>
      <div class="result-name">{ICONS[label]} {label}</div></div>
      <div><div class="score">{result["score"]:.1%}</div><div class="score-label">{score_name}</div></div></div>
      <p>{DESCRIPTIONS[label]}</p></div>''')
    if not video and result["score"] < 0.65:
        st.warning("Low model probability (below 65%): review the scene manually.")
    if video and result["tie"]:
        st.warning("Two or more classes tied for the most votes. Review the timeline manually.")
    if video and result["truncated"]:
        st.warning("The analysis reached its 240-frame limit; only the sampled portion is represented.")
    markup('<div class="panel-heading" style="font-size:16px">' + ("Frame votes" if video else "Class probabilities") + "</div>")
    for i, (c, p) in enumerate(zip(CLASSES, result["scores"])):
        right = f'{result["votes"][i]} · {p:.1%}' if video else f'{p:.1%}'
        markup(f'''<div class="bar-row"><div class="bar-label"><span>{ICONS[c]} &nbsp;{c}</span><strong>{right}</strong></div>
          <div class="bar-track"><div class="bar-fill" style="--c:{COLORS[c]};--w:{p * 100:.4f}%"></div></div></div>''')
    if video:
        rows = result["rows"]
        markup('<div class="panel-heading" style="font-size:16px;margin-top:17px">Detection timeline</div>')
        markup('<div class="timeline">' + "".join(
            f'<span title="{r["Time (s)"]:.2f}s · {r["Class"]}" style="--c:{COLORS[r["Class"]]}"></span>'
            for r in rows) + "</div>")
        st.caption(f'{len(rows)} sampled frames · {rows[0]["Time (s)"]:.1f}s–{rows[-1]["Time (s)"]:.1f}s')
        with st.expander("Frame-level results"):
            df = pd.DataFrame(rows)
            show = df[["Time (s)", "Class", "Score"]].copy()
            show["Score"] = show["Score"].map(lambda p: f"{p:.1%}")
            st.dataframe(show, hide_index=True, width="stretch")
        st.download_button("Download frame report (CSV)", pd.DataFrame(rows).to_csv(index=False),
                           "ain_frame_report.csv", "text/csv", width="stretch")
    else:
        df = pd.DataFrame({"Class": CLASSES, "Probability": result["scores"]})
        st.download_button("Download result (CSV)", df.to_csv(index=False), "ain_image_report.csv",
                           "text/csv", width="stretch")
    st.caption(f'Analysis runtime: {result["elapsed"]:.2f}s · excludes preview and upload')


with st.sidebar:
    st.title("◉ AIN")
    st.markdown("**Eye of the City**")
    st.caption("Scene intelligence · CNN")
    st.divider()
    st.markdown("### Model information")
    st.write("Input: 128 × 128 RGB")
    st.write("Architecture: 5 convolution blocks")
    st.write("Output: 4-class Softmax")
    st.write("Inference: trained Keras model")
    st.divider()
    st.markdown("### Video settings")
    interval = st.select_slider("Sample a frame every", options=[0.25, 0.5, 1.0, 2.0],
                                value=0.5, format_func=lambda x: f"{x:g} sec")
    st.caption("Up to 240 frames per video. Short clips work best.")
    st.divider()
    st.caption("Research prototype · Not an emergency monitoring service.")

markup('''<div class="topbar"><div class="brand"><div class="mark">◉</div> AIN <span style="color:#57798d">/</span> EYE OF THE CITY</div>
<div class="model-chip"><span class="dot"></span>'''+ (" CNN model file ready" if MODEL_PATH.is_file() else " Model file missing") + '''</div></div>
<section class="hero">
<div><div class="eyebrow">Urban scene intelligence</div>
<h1>See the scene.<br><span>Understand the risk.</span></h1>
<p>Classify fire, smoke, road accidents and normal scenes from images or short videos using the trained convolutional neural network.</p>
<div class="hero-tags"><span>IMAGE ANALYSIS</span><span>VIDEO ANALYSIS</span><span>4-CLASS CNN</span></div></div>
<div class="radar-frame" aria-label="Illustrative animated radar, not live monitoring"><div class="radar"><div class="sweep"></div><i class="blip b1"></i><i class="blip b2"></i><i class="blip b3"></i><i class="blip b4"></i><i class="center"></i></div><div class="radar-label">ILLUSTRATIVE SCENE SCAN</div></div>
</section>
<div class="stats"><div class="stat"><small>Test accuracy</small><strong style="color:#67e6cc">91.31%</strong><span>Reported in training notebook</span></div>
<div class="stat"><small>Model input</small><strong>128 × 128</strong><span>RGB image tensor</span></div>
<div class="stat"><small>Output classes</small><strong>04</strong><span>Softmax classification</span></div></div>''')

if not MODEL_PATH.is_file():
    st.error("Model file not found. Place ain_cnn_simple.keras next to app.py.")
    st.stop()

left, right = st.columns([1.13, 1], gap="medium")
data = None
kind = None
key = None
with left:
    with st.container(border=True):
        heading("Scene input", "⌖", "Upload a photo or short video to start the analysis.")
        uploaded = st.file_uploader("Choose an image or video", type=["jpg", "jpeg", "png", "webp", "bmp", "mp4", "mov", "avi", "mkv", "webm"],
                                    label_visibility="collapsed", help="Maximum file size: 100 MB.")
        if uploaded:
            data = uploaded.getvalue()
            suffix = Path(uploaded.name).suffix.lower()
            kind = "image" if suffix in {".jpg", ".jpeg", ".png", ".webp", ".bmp"} else "video"
            key = (hashlib.sha256(data).hexdigest(), kind, interval if kind == "video" else None)
            st.caption(f"{uploaded.name} · {len(data) / 1024 / 1024:.2f} MB")
            try:
                if kind == "image":
                    st.image(data, width="stretch")
                else:
                    st.video(data, format=uploaded.type or "video/mp4")
                    st.caption(f"Sampling interval: {interval:g} s · maximum 240 frames")
            except Exception:
                st.warning("This media could not be previewed. You can try analyzing it or select another file.")
        else:
            markup('''<div class="empty"><div class="empty-symbol">⌖</div><strong>Ready for scene input</strong><span>Upload JPG, PNG, WEBP or a video file. Your source media will appear here.</span></div>''')
        run = st.button("Analyze scene", type="primary", width="stretch", disabled=not bool(data))
        st.caption("Classification is run locally with your uploaded model.")

with right:
    with st.container(border=True):
        heading("Analysis results", "◉", "Model output and per-class breakdown.")
        if run and data:
            activity = st.empty()
            activity.markdown(scan_animation(), unsafe_allow_html=True)
            progress = st.progress(0, text="Loading CNN model…")
            start = time.perf_counter()
            try:
                from engine import predict_image, predict_video
                model = get_model()
                progress.progress(0.12, text="Preparing media…")
                if kind == "image":
                    result = predict_image(model, data)
                else:
                    with tempfile.TemporaryDirectory(prefix="ain-") as directory:
                        path = Path(directory) / ("video" + suffix)
                        path.write_bytes(data)

                        def update(fraction, sample_count):
                            value = 0.12 + 0.85 * fraction if fraction is not None else min(0.95, 0.12 + sample_count / 240 * 0.85)
                            progress.progress(float(value), text=f"Classifying video · {sample_count} frames sampled…")

                        result = predict_video(model, path, interval, update)
                result["elapsed"] = time.perf_counter() - start
                st.session_state["analysis"] = {"key": key, "result": result}
                progress.progress(1.0, text="Analysis complete")
            except Exception as exc:
                st.session_state.pop("analysis", None)
                st.error(f"Unable to analyze this file: {exc}")
            finally:
                activity.empty()
                progress.empty()
        cached = st.session_state.get("analysis")
        if key is not None and cached and cached["key"] == key:
            render_result(cached["result"])
        else:
            markup('''<div class="empty"><div class="empty-symbol">◎</div><strong>Waiting for analysis</strong><span>Select media and click Analyze scene to view the predicted class and detailed results.</span></div>''')
            legend()

with st.expander("About the model & evaluation"):
    st.markdown("The supplied CNN uses rescaling, five convolution blocks, batch normalization, max pooling, global average pooling and a four-class Softmax output. The input and class order match the original notebook.")
    st.markdown("**Reported held-out test result:** 91.31% accuracy on 11,142 images. These metrics are from the supplied notebook, not a new evaluation.")
    st.dataframe(pd.DataFrame({"Class": CLASSES, "Precision": [0.906, 0.954, 0.706, 0.968],
                               "Recall": [0.987, 0.942, 0.915, 0.834], "F1": [0.945, 0.948, 0.797, 0.896],
                               "Test images": [3500, 2444, 1014, 4184]}),
                 hide_index=True, width="stretch")
    st.caption("The model classifies entire scenes; it does not locate objects or verify emergencies. Video decisions use majority voting, which can miss brief incidents.")
markup('<div class="footer">AIN AL-MADINA · Scene classification prototype &nbsp; / &nbsp; AI predictions require human review. The radar is a visual illustration, not a live sensor feed.</div>')
