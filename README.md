# Steam Network Analysis Dashboard

Interactive Streamlit dashboard for a campus/plant steam distribution network:
pipe hydraulics, thermal expansion, outage-case analysis, and a **self-learning
ML surrogate model** that predicts pressure drop and the required pipe diameter.

## Features
- **Prediction Studio** — a connected, drag-to-shape pipe-network editor (pipes, elbows, expansion loops) that feeds a Random-Forest surrogate model.
- **ML Learning Dashboard** — model metrics (R², MAE), actual-vs-predicted, residuals, feature importance, learning curve, all trained on logged solver runs.
- **Results / Charts / Network Maps** for the three outage cases (A, B, C).
- Dynamic, editable engineering equations.

## Run locally
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deploy (public URL)
Deployed via [Streamlit Community Cloud](https://share.streamlit.io):
point it at this repo, branch `main`, main file `streamlit_app.py`.

> Note: the **Run Simulation** button uses OCR/PDF steam tables + Tesseract that are
> only available on the original workstation. The **ML Learning Dashboard** runs
> anywhere from the committed `run_history.json`.

## Main files
| File | Purpose |
|------|---------|
| `streamlit_app.py` | Dashboard UI |
| `pipe_editor_3d.py` | Interactive SVG pipe-network router |
| `smartlogic.py` | Engineering solver + ML surrogate model |
| `run_history.json` | Logged solver runs (ML training data) |
