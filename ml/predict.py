
import os
import json
import joblib
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model = joblib.load(os.path.join(BASE_DIR, "model.joblib"))

with open(os.path.join(BASE_DIR, "metadata.json"), "r") as f:
    metadata = json.load(f)

FEATURES = metadata["features"]

def predict(input_data):

    if not isinstance(input_data, pd.DataFrame):
        raise TypeError("Input harus berupa DataFrame")

    missing = [col for col in FEATURES if col not in input_data.columns]

    if missing:
        raise ValueError(f"Fitur belum lengkap: {missing}")

    x = input_data[FEATURES].tail(1)

    if x.empty or x.isna().any().any():
        raise ValueError("Input kosong atau mengandung nilai kosong")

    if not np.isfinite(x.to_numpy(dtype=float)).all():
        raise ValueError("Input mengandung nilai tidak valid")

    hasil = model.predict(x)[0]

    return {
        "minute_ahead": 60,
        "water_temp": float(hasil[0]),
        "water_pH": float(hasil[1])
    }
