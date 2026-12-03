import streamlit as st
import pandas as pd
from utils.api import api_get, format_wib

st.set_page_config(
    page_title="Aqua Smart",
    layout="wide"
)

# --- CSS biar lebih padat & tidak kaku ---
st.markdown("""
<style>
    .block-container { padding-top: 1rem; padding-bottom: 1rem; }
    div[data-testid="stMetricValue"] { font-size: 1.6rem; font-weight: 600; }
    div[data-testid="stMetricLabel"] { font-size: 0.9rem; }
    h1 { margin-bottom: 0rem; }
    h2, h3 { margin-top: 0.5rem; margin-bottom: 0.5rem; }
</style>
""", unsafe_allow_html=True)

# --- Cek Status Backend ---
health, err_health = api_get("/api/v1/health")
is_online = health is not None and health.get("status") == "ok"

# --- Header ---
col_head1, col_head2, col_head3 = st.columns([4, 1, 1])
with col_head1:
    st.title("Aqua Smart Monitoring")
    st.caption("Sistem Monitoring & Prediksi Aquaponik Berbasis IoT")
with col_head2:
    st.write("")
    st.write("")
    if is_online:
        st.success("Backend: Terhubung", icon="🟢")
    else:
        st.error("Backend: Tidak Terhubung", icon="🔴")
with col_head3:
    st.write("")
    st.write("")
    if st.button("Refresh", use_container_width=True):
        st.rerun()

# --- Ambil data global ---
telemetry, err_tel = api_get("/api/v1/telemetry/latest")
prediction, err_pred = api_get("/api/v1/predictions/latest")
stats, err_stats = api_get("/api/v1/stats/summary", params={"window_hours": 24})
history, err_hist = api_get("/api/v1/telemetry/history", params={"limit": 500})
devices, err_dev = api_get("/api/v1/devices")

# ==========================================
# SEKSI 1: RINGKASAN METRIK
# ==========================================
st.divider()
col1, col2, col3, col4 = st.columns(4)

if telemetry:
    col1.metric("Suhu Air", f"{telemetry.get('water_temp', '-')} °C")
    col2.metric("pH Air", f"{telemetry.get('water_pH', '-')}")
    col3.metric("Ketinggian Air", f"{telemetry.get('water_level', '-')} cm")
    col4.metric("Status Device", telemetry.get('device_id', '-'), delta="Online", delta_color="normal")
else:
    col1.metric("Suhu Air", "-")
    col2.metric("pH Air", "-")
    col3.metric("Ketinggian Air", "-")
    col4.metric("Status Device", "-")

st.divider()

# ==========================================
# SEKSI 2: MONITORING & PREDIKSI
# ==========================================
st.subheader("Monitoring & Prediksi")
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("**Data Sensor Terbaru**")
    if telemetry:
        st.info(f"**Device:** {telemetry['device_id']}  \n**Waktu:** {format_wib(telemetry['timestamp'])}")
        st.write(f"**Suhu:** {telemetry['water_temp']} °C")
        st.write(f"**pH:** {telemetry['water_pH']}")
        st.write(f"**Level:** {telemetry['water_level']} cm")
    else:
        st.warning(err_tel or "Data sensor belum tersedia.")

with col_right:
    st.markdown("**Prediksi (60 Menit ke Depan)**")
    if prediction and prediction.get("status") == "available":
        pred_vals = prediction["predictions"]
        st.success(f"**Target Waktu:** {format_wib(prediction['target_at'])}")
        st.metric("Prediksi Suhu", f"{pred_vals['water_temp']:.2f} °C")
        st.metric("Prediksi pH", f"{pred_vals['water_pH']:.2f}")
        st.caption(f"Model: v{prediction.get('model_version', '-')}")
    else:
        msg = prediction.get("message") if prediction else err_pred
        st.info(msg or "Prediksi belum tersedia. Butuh 30 menit data kontinu.")

st.divider()

# ==========================================
# SEKSI 3: STATISTIK 24 JAM
# ==========================================
st.subheader("Statistik 24 Jam Terakhir")
if stats:
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("Total Data Masuk", f"{stats.get('telemetry_count', 0)} baris")
    
    # Suhu
    avg_t = stats.get('avg_water_temp')
    min_t = stats.get('min_water_temp')
    max_t = stats.get('max_water_temp')
    if avg_t is not None:
        sc2.metric("Suhu (Avg / Min / Max)", f"{avg_t:.2f} / {min_t:.2f} / {max_t:.2f} °C")
    else:
        sc2.metric("Suhu (Avg / Min / Max)", "-")

    # pH
    avg_p = stats.get('avg_water_pH')
    min_p = stats.get('min_water_pH')
    max_p = stats.get('max_water_pH')
    if avg_p is not None:
        sc3.metric("pH (Avg / Min / Max)", f"{avg_p:.2f} / {min_p:.2f} / {max_p:.2f}")
    else:
        sc3.metric("pH (Avg / Min / Max)", "-")
else:
    st.warning(err_stats or "Statistik belum tersedia.")

st.divider()

# ==========================================
# SEKSI 4: RIWAYAT & GRAFIK
# ==========================================
st.subheader("Riwayat & Grafik Telemetri")

if history:
    df = pd.DataFrame(history)
    df['timestamp'] = pd.to_datetime(df['timestamp']).dt.tz_convert('Asia/Jakarta')
    
    # --- Grafik ---
    st.markdown("**Grafik Suhu & pH**")
    chart_df = df.set_index('timestamp')[['water_temp', 'water_pH']]
    chart_df.columns = ['Suhu (°C)', 'pH']
    st.line_chart(chart_df, height=250)
    
    # --- Filter & Tabel ---
    st.markdown("**Tabel Data (500 Terakhir)**")
    search_query = st.text_input("Filter berdasarkan Device ID:", "")
    
    display_df = df[['timestamp', 'device_id', 'water_temp', 'water_pH', 'water_level']].copy()
    display_df.columns = ['Waktu (WIB)', 'Device', 'Suhu (°C)', 'pH', 'Level (cm)']
    
    if search_query:
        display_df = display_df[display_df['Device'].str.contains(search_query, case=False, na=False)]
        
    st.dataframe(display_df, use_container_width=True, height=300)
else:
    st.warning(err_hist or "Belum ada data riwayat.")

st.divider()

# ==========================================
# SEKSI 5: DEVICE STATUS
# ==========================================
st.subheader("Status Perangkat")
if devices:
    dev_cols = st.columns(2)
    for idx, d in enumerate(devices):
        col = dev_cols[idx % 2]
        status_icon = "🟢 Online" if d['status'] == 'online' else "🔴 Offline"
        with col:
            with st.expander(f"{d['device_id']} — {status_icon}"):
                st.write(f"**Terakhir terlihat:** {format_wib(d['last_seen'])}")
                if d.get('last_telemetry'):
                    lt = d['last_telemetry']
                    st.write(f"Suhu: {lt['water_temp']} °C | pH: {lt['water_pH']} | Level: {lt['water_level']} cm")
else:
    st.warning(err_dev or "Belum ada perangkat terdaftar.")
