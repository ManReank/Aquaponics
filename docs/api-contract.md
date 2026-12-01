# API Contract v1 — Aquaponics Backend

**Status:** FROZEN (2026-12-01).
**Base URL lokal:** `http://127.0.0.1:8000`
**Base URL produksi:** `http://<EC2_IP>:8000` (nanti diganti domain)
**Format:** JSON, field `snake_case`, waktu ISO 8601 UTC.

---

## 1. Health

```
GET /api/v1/health
→ 200 { "status": "ok", "service": "aquaponics-backend" }
```

---

## 2. Telemetry

### 2.1. Data terbaru

```
GET /api/v1/telemetry/latest
→ 200 {
    "id": 42,
    "device_id": "esp32-01",
    "timestamp": "2026-12-01T15:34:00+00:00",
    "water_temp": 26.5,
    "water_pH": 7.2,
    "water_level": 45.0
  }
→ 404 { "detail": "No telemetry data available" }
```

### 2.2. Riwayat

```
GET /api/v1/telemetry/history?limit=100
→ 200 [ { ...shape sama... }, ... ]   # urut lama → baru
```

`limit` default 100, max 1000.

---

## 3. Predictions

Model prediksi **60 menit ke depan** dari 30 menit data kontinu terakhir.

### 3.1. Prediksi terbaru

```
GET /api/v1/predictions/latest
→ 200 {
    "status": "available",
    "model_version": "1.0.0",
    "horizon_minutes": 60,
    "generated_at": "2026-12-01T15:35:07Z",
    "target_at": "2026-12-01T16:35:00Z",
    "input_cutoff_at": "2026-12-01T15:35:00Z",
    "predictions": { "water_temp": 25.93, "water_pH": 7.66 },
    "message": null
  }

→ 200 {
    "status": "unavailable",
    "model_version": null,
    "horizon_minutes": 60,
    "generated_at": null,
    "target_at": null,
    "input_cutoff_at": null,
    "predictions": null,
    "message": "Prediction not available yet"
  }
```

### 3.2. Riwayat

```
GET /api/v1/predictions/history?limit=100
→ 200 [ { ...shape sama... }, ... ]
```

**Label UI wajib:** "Prediksi 60 menit ke depan". BUKAN "real-time", BUKAN "1 menit".

---

## 4. Devices

```
GET /api/v1/devices
→ 200 [
    {
      "device_id": "esp32-01",
      "status": "online",
      "last_seen": "2026-12-01T15:34:00Z",
      "last_telemetry": {
        "water_temp": 26.5,
        "water_pH": 7.2,
        "water_level": 45.0
      }
    }
  ]

GET /api/v1/devices/{device_id}
→ 200 { ...shape sama... }
→ 404 { "detail": "Device not found" }
```

`online` jika `last_seen` < 5 menit.

---

## 5. Stats

```
GET /api/v1/stats/summary?window_hours=24
→ 200 {
    "window_hours": 24,
    "telemetry_count": 1440,
    "avg_water_temp": 26.4,
    "min_water_temp": 24.1,
    "max_water_temp": 28.3,
    "avg_water_pH": 7.1,
    "min_water_pH": 6.5,
    "max_water_pH": 7.9,
    "avg_water_level": 45.0,
    "last_updated": "2026-12-01T15:34:00Z"
  }
```

`window_hours` default 24, range 1–168.

---

## 6. Settings (BELUM ADA)

```
GET /api/v1/settings
PUT /api/v1/settings
```

Halaman 5 **jangan implementasi** sampai endpoint ini ready.

---

## Aturan Frontend

1. **Jangan** hardcode `API_URL` di 6 file → pakai env (`st.secrets`).
2. **Semua endpoint pakai `/api/v1/...`** — jangan `/sensor/latest`.
3. **Field Inggris**: `water_temp`, `water_pH`, `water_level` — BUKAN `suhu_air`/`ph_air`/`ketinggian_air`.
4. **Timestamp** ISO 8601 UTC. Konversi ke WIB (`+07:00`) di UI.
5. **`status: unavailable`** valid, bukan error — tampilkan "menunggu 30 menit data".
6. **Handle 404** — jangan crash.

---

## Migrasi per Halaman

| File | Endpoint lama | Endpoint baru | Field |
|---|---|---|---|
| `1_Dashboard.py` | `/sensor/latest` | `/api/v1/telemetry/latest` | `suhu_air`→`water_temp`, `ph_air`→`water_pH`, `ketinggian_air`→`water_level` |
| `2_Monitoring.py` | `/sensor/latest` | `/api/v1/telemetry/latest` | sama |
| `3_Prediksi_ML.py` | `/sensor/latest` | `/api/v1/telemetry/latest` **+** `/api/v1/predictions/latest` | sama + `predictions.water_temp`, `predictions.water_pH` |
| `4_Riwayat_Data.py` | dummy | `/api/v1/telemetry/history?limit=500` | sama |
| `5_Pengaturan.py` | kosong | tunggu `/api/v1/settings` | — |
| `6_Device_Status.py` | dummy | `/api/v1/devices` | lihat §4 |

---

## Test Cepat

```bash
curl -s localhost:8000/api/v1/health | jq
curl -s localhost:8000/api/v1/telemetry/latest | jq
curl -s localhost:8000/api/v1/predictions/latest | jq
curl -s localhost:8000/api/v1/devices | jq
curl -s "localhost:8000/api/v1/stats/summary?window_hours=24" | jq
```

Swagger: `http://127.0.0.1:8000/docs`
