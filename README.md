# AIN | Eye of the City · عين المدينة

**AI-based fire, smoke and accident classification for images and short videos**

[Open the Streamlit demo](https://ain-eye-of-the-city.streamlit.app/) · [Get sample images](./AIN_Test_Images.zip) · [Run locally](#run-locally) · [Explore the notebook](./simple_project.ipynb)

<img width="1847" height="956" alt="Screenshot 2026-12-24 011653" src="https://github.com/user-attachments/assets/d53a19a8-e454-4f63-baeb-2669d09db7fa" />


<img width="1850" height="957" alt="Screenshot 2026-12-24 011724" src="https://github.com/user-attachments/assets/7e3d3469-717c-4622-9e1e-3d661063a9f1" />


<img width="1848" height="951" alt="Screenshot 2026-12-24 011809" src="https://github.com/user-attachments/assets/c71953ea-da21-40be-9e6a-c111a17d6b51" />


<img width="1846" height="952" alt="Screenshot 2026-12-24 011843" src="https://github.com/user-attachments/assets/5609459d-7bd8-41dc-9579-fb9d88b3869b" />





AIN uses a convolutional neural network (CNN) to classify a scene as **Fire**, **Smoke**, **Accident** or **Normal**. Upload a photo to compare all four scores, or review a video frame by frame to see when the prediction changes.

## Try it in a minute

1. Download and extract [AIN_Test_Images.zip](./AIN_Test_Images.zip).
2. Open the [dashboard](https://ain-eye-of-the-city.streamlit.app/), upload one of the extracted images and select **Analyze scene**.
3. Compare the top prediction with the other three scores. Try a second image from a different class.
4. For a short video, choose a sampling interval in the sidebar before analysis. Review the frame predictions or download them as a CSV.

## How to read the results

| Input | What the dashboard shows | How to interpret it |
| --- | --- | --- |
| Image | Top label and four softmax scores | The highest score determines the scene label. |
| Video | Winning label, vote share and frame predictions | Each sampled frame contributes one vote. The most frequent label wins. |

For example, if 15 of 20 sampled frames are classified as **Normal** and 5 as **Smoke**, the summary shows **Normal** with a **75% vote share**. The five smoke predictions still appear in the frame results. Review those rows when looking for brief events.

The default sampling interval is **0.5 seconds**. The dashboard processes up to **240 sampled frames** per video and accepts uploads up to **100 MB**. A brief event can fall between samples.

## Model and evaluation

The project reports **91.31% accuracy on 11,142 test images** for the original CNN. This measures image classification on the test set. Video vote share measures agreement across sampled frames.

| Model detail | Value |
| --- | --- |
| Original model | [ain_cnn_simple.keras](./ain_cnn_simple.keras) |
| Input | 128 × 128 RGB image |
| Output order | 0 → Fire, 1 → Smoke, 2 → Accident, 3 → Normal |
| Preprocessing | The model rescales pixels internally. If you reuse it, skip any additional division by 255. |

<details>
<summary><strong>View training curves and confusion matrices</strong></summary>

### Learning curves

![Learning curves from the project experiments](./learning.png)

### Confusion matrices

![Confusion matrices comparing predicted and actual scene labels](./confusion_matrices.png)

</details>

Explore the [original notebook](./simple_project.ipynb), [optimized CNN notebook](./Ain_CNN_Optimized.ipynb) and [recorded results](./results.csv) for more detail.

## Run locally

Use **Python 3.12 (64-bit)**. Clone the repository with Git or download and extract the full project ZIP.

```bash
git clone https://github.com/Noga-66/AI-Based-Fire-and-Accident-Detection-and-Analysis-System.git ain
cd ain
```

### Windows

Double-click [Run_AIN.bat](./Run_AIN.bat) in the project folder. The first run needs internet access to install dependencies. If you prefer PowerShell, run these commands from the same folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### macOS and Linux

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501) or the local URL printed by Streamlit. To stop the server, press **Ctrl+C** in the terminal.

## Project guide

| Files | Purpose |
| --- | --- |
| [app.py](./app.py) · [style.css](./style.css) | Streamlit interface, layout and animations |
| [engine.py](./engine.py) | Image and video processing and model inference |
| [requirements.txt](./requirements.txt) | Python dependencies |
| [Ain_CNN.keras](./Ain_CNN.keras) · [ain_cnn_simple.keras](./ain_cnn_simple.keras) | Saved Keras models |
| [model_info.csv](./model_info.csv) · [validation.csv](./validation.csv) · [smoke_review.csv](./smoke_review.csv) | Model information, validation data and smoke review |

## Scope and limitations

AIN assigns one label to each scene. It does not draw bounding boxes or locate individual objects. The radar and scanning animations illustrate the analysis process. They do not display a live sensor feed.

This is a research and demonstration project. A **Normal** prediction cannot establish that a scene is safe. Do not rely on AIN for emergency alerts.

## License

Released under the [MIT License](./LICENSE).
