# Spesifikasi IoT — Firmware ESP32

**Status:** WAJIB DISEPAKATI sebelum firmware final.
**Versi:** 1.0 (2026-12-01)

---

## 1. Topik MQTT

**Publish ke:** `aquaponics/{device_id}/telemetry`

- `{device_id}`: lowercase, tanpa spasi, unik. Contoh: `esp32-01`, `esp32-kolam-a`.
- **Jangan** pakai topic lain. Backend subscribe `aquaponics/+/telemetry`.

**QoS:** 1.
**Retained:** `false`.

---

## 2. Format Payload

JSON, satu objek per publish:

```json
{
  "device_id": "esp32-01",
  "timestamp": "2026-12-01T15:34:00+00:00",
  "water_temp": 26.5,
  "water_pH": 7.2,
  "water_level": 45.0
}
```

### Field wajib

| Field | Tipe | Satuan | Range | Catatan |
|---|---|---|---|---|
| `device_id` | string | — | 3–32 char | Harus sama dengan topic |
| `timestamp` | ISO 8601 | — | — | **UTC + timezone** (`+00:00` atau `Z`) |
| `water_temp` | float | °C | 0–50 | |
| `water_pH` | float | — | **0.0–14.0** | Di luar range = ditolak |
| `water_level` | float | cm | 0–500 | Monitoring saja |

### Timestamp — yang valid vs tidak

- `"2026-12-01T15:34:00+00:00"` ✅
- `"2026-12-01T15:34:00Z"` ✅
- `"2026-12-01T15:34:00"` ❌ (tidak ada timezone)
- `"2026-12-01 15:34:00"` ❌ (format salah)

---

## 3. Interval Kirim — KRITIS

**WAJIB: tepat 1 data per 60 detik.**

- Backend deteksi gap **55–65 detik**. Di luar itu → data masuk, tapi **prediksi ML di-skip**.
- Kirim tiap 30 detik → duplikat, hanya 1 disimpan.
- Kirim tiap 2 menit → prediksi **tidak akan pernah jalan**.

### Wajib NTP, jangan `millis()`

```cpp
#include <time.h>

// Setup
configTime(0, 0, "pool.ntp.org", "time.nist.gov");
while (time(nullptr) < 1000000000) {
  delay(500);
  Serial.println("NTP sync...");
}

// Loop
int lastMinute = -1;
void loop() {
  time_t now = time(nullptr);
  struct tm* t = gmtime(&now);
  if (t->tm_min != lastMinute) {
    lastMinute = t->tm_min;
    kirim_telemetri();
  }
  delay(1000);
}
```

`millis()` drift 10–100 ms/menit → setelah jam-an, gap >65s → prediksi hilang.

---

## 4. Konektivitas

### Broker

- **Alamat:** `<IP_EC2>:1883` (produksi) atau `192.168.x.x:1883` (dev)
- **Auth:** saat ini **anonymous**. Kalau backend pakai password, spec diupdate.
- **Keepalive:** 60 detik.
- **Reconnect otomatis:** WAJIB.

```cpp
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

void ensureConnected() {
  while (!mqtt.connected()) {
    if (mqtt.connect(DEVICE_ID)) {
      Serial.println("MQTT OK");
    } else {
      Serial.println("MQTT FAIL, retry 5s");
      delay(5000);
    }
  }
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    WiFi.reconnect();
    delay(1000);
    return;
  }
  ensureConnected();
  mqtt.loop();
  // ... cek menit, kirim
}
```

### WiFi putus

- Buffer **5–10 data terakhir** di RAM/flash.
- Saat reconnect, kirim ulang dengan timestamp asli.
- Backend dedup by `(device_id, menit)` — aman kirim ulang.

---

## 5. Kalibrasi Sensor

### pH — paling krusial

- Kalibrasi 2 titik: buffer pH 4.0 dan 7.0.
- Ulangi minimal **1×/minggu**.
- Tanpa kalibrasi → drift 1–2 poin → data sampah.
- **Range valid 0–14.** Di luar → jangan kirim, skip menit itu.

### Suhu

DS18B20 / DHT22 — kalibrasi opsional, cek vs thermometer referensi.

### Level air

Ultrasonic HC-SR04 / JSN-SR04T — kalibrasi jarak kosong vs penuh.

---

## 6. Test Lokal Sebelum Lapangan

1. Broker lokal: `mosquitto -v`
2. Backend lokal: `uvicorn app.main:app --port 8000`
3. ESP32 arahkan ke IP laptop:1883
4. Kirim **35 data berturut-turut** (35 menit)
5. `curl localhost:8000/api/v1/predictions/latest` → harus `status: available`

Kalau < 30 data → prediksi belum jalan (model butuh 30 baris kontinu).

---

## 7. Checklist Serah Terima Firmware

- [ ] Topic: `aquaponics/{device_id}/telemetry`
- [ ] Payload JSON: 5 field, tipe benar
- [ ] Timestamp UTC + timezone
- [ ] NTP sync sebelum kirim pertama
- [ ] Interval 60 detik (cek menit berubah, bukan `delay(60000)`)
- [ ] Reconnect WiFi + MQTT otomatis
- [ ] Buffer 5–10 data saat offline
- [ ] pH divalidasi 0–14 sebelum kirim
- [ ] Sensor pH dikalibrasi
- [ ] `device_id` unik & konsisten
- [ ] Test 40 menit berturut-turut → `predictions/latest` = `available`

---

## 8. Kontak

Format/endpoint: cek `docs/api-contract.md` atau test di `http://<IP>:8000/docs`.
