AIN | EYE OF THE CITY — INCIDENT MONITOR

QUICK START (Windows)
1. Extract Ain_Incident_Dashboard.zip.
2. Open the Ain_Incident_Dashboard folder and double-click Run_Windows.bat.
   Use 64-bit Python 3.12. The initial setup downloads dependencies.
3. Keep the terminal open and use the localhost URL it displays.
4. Upload JPG/PNG/WEBP/BMP or MP4/WebM, click Start analysis, and review the results.
   Use Download results CSV to export all samples.
5. Select Model performance in the sidebar for the supplied test metrics.

The trained model and matching settings are INCLUDED. No training, Kaggle download,
Colab session, or Gradio is needed to analyze files. After dependencies are installed,
the application runs locally without uploading footage to an external service.

MANUAL START (Python 3.12 environment)
    python -m pip install -r requirements.txt
    python -m streamlit run app.py --server.address localhost

FILES
    app.py                 Streamlit dashboard
    inference.py           Saved model loader and original inference logic
    analysis_utils.py      Video sampling, incident log, and CSV export
    Ain_CNN.keras          Actual user-supplied trained CNN
    model_info.csv         Model settings and evaluation metadata
    results.csv            Held-out per-class metrics
    validation.csv         Validation results for single/flip-average inference
    smoke_review.csv       Smoke results by original image type
    confusion_matrices.png, learning.png   Training and test figures

The model classifies the whole scene; it does not locate objects or detect multiple
simultaneous classes. Video is sampled approximately once per second. An incident log
entry requires two adjacent matching video samples. Image analysis uses one decision.
Unclear predictions indicate low or closely matched model scores. "None detected"
does not guarantee safety. The supplied test decision accuracy is 84.16%, with
95.00% accident recall and 61.56% smoke recall. This is a prototype for human
review, not a real-time emergency notification or dispatch system.

Supported video decoding depends on installed codecs. H.264 MP4 is recommended.
Variable frame-rate timestamps are estimates. Analyses are scoped to the current
upload; download the CSV before switching files.
