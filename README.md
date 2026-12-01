# Aquaponics Smart Monitoring

Sistem monitoring & prediksi aquaponik berbasis IoT + Machine Learning.

## Arsitektur

```
ESP32 ──MQTT──> Broker ──> Backend (FastAPI) ──> SQLite
                              │                     ↑
                              ├── Random Forest ────┘
                              └── REST API ──> Frontend (Streamlit)
```

## Struktur

```
├── backend/          # FastAPI + MQTT subscriber + inference
├── frontend/         # Streamlit multi-page dashboard
├── ml/               # model.joblib + predict + train
├── data/             # SQLite DB
└── docs/             # api-contract.md, iot-spec.md
```

## Menjalankan Lokal

### 1. MQTT Broker

```bash
# Fedora
sudo dnf install mosquitto
sudo systemctl enable --now mosquitto

# Ubuntu
sudo apt install mosquitto
sudo systemctl enable --now mosquitto
```

### 2. Backend

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Backend: `http://127.0.0.1:8000` · Swagger: `/docs`

### 3. Frontend

```bash
cd frontend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`.

### 4. Simulasi ESP32

```bash
TS=$(date -u +%Y-%m-%dT%H:%M:00+00:00)
mosquitto_pub -h 127.0.0.1 -t aquaponics/esp32-test/telemetry -m "{
  \"device_id\":\"esp32-test\",
  \"timestamp\":\"$TS\",
  \"water_temp\":26.9,
  \"water_pH\":7.22,
  \"water_level\":45.1
}"
sleep 2
curl -s localhost:8000/api/v1/predictions/latest | jq
```

Prediksi muncul setelah **30 data kontinu** (30 menit) terkumpul.

## Model ML

- Algoritma: Random Forest Regressor (13 fitur, 2 target)
- Horizon: 60 menit ke depan
- Warm-up: butuh 30 baris kontinu
- File model: `ml/model.joblib` (207 MB, **tidak di-commit**)

Kalau model tidak ada, backend tetap start tapi prediksi `unavailable`.

## Dokumentasi

- [`docs/api-contract.md`](docs/api-contract.md) — kontrak REST API
- [`docs/iot-spec.md`](docs/iot-spec.md) — spesifikasi firmware ESP32
- Swagger UI: `http://127.0.0.1:8000/docs`

## Status Proyek

| Komponen | Status |
|---|---|
| Backend MQTT ingest | ✅ |
| REST API | ✅ |
| RF inference | ✅ |
| Model ML | ✅ (di-luar-git) |
| Frontend migrasi API | ⏳ tim FE |
| Firmware ESP32 | ⏳ tim IoT |
| Docker + EC2 | ⏳ |

## Kontributor

- Backend + deployment: @angel
- ML: [tim ML]
- Frontend: [tim FE]
- IoT: [tim IoT]
