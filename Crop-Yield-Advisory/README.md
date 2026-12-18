# CropVision AI

A Streamlit crop-yield analytics and agricultural advisory dashboard.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Place your CSV at `data/crop_yield.csv`, then run:

```bash
python -m streamlit run app.py
```

Optional Groq AI setup: copy `.env.example` to `.env`, add your Groq API key, and keep `.env` private.

## Required CSV columns

`farm_id`, `district`, `crop`, `season`, `rainfall_mm`, `fertilizer_kg`, `yield_qtl`

The low-yield monitor flags records below 80% of the mean for the same district and crop. This is a screening indicator, not an agronomic diagnosis.
