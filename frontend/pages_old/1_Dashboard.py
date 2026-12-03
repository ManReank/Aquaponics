import streamlit as st
import pandas as pd

from utils.api import api_get, format_wib


# ==========================================
# CUSTOM STYLE - AQUA SMART LIGHT THEME
# ==========================================

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.stApp {
    background-color: #F7FAF9;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2EAE6;
    padding: 15px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #145C46;
    font-weight: 650;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 12px;
}

h1, h2, h3 {
    color: #183B32;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# AMBIL DATA DARI FASTAPI
# ==========================================

health_data, health_error = api_get("/api/v1/health")
data, telemetry_error = api_get("/api/v1/telemetry/latest")
history, history_error = api_get(
    "/api/v1/telemetry/history",
    params={"limit": 500}
)
prediction_data, prediction_error = api_get(
    "/api/v1/predictions/latest"
)

backend_online = health_data is not None
has_telemetry = isinstance(data, dict)
history = history if isinstance(history, list) else []

if has_telemetry:
    suhu = data.get("water_temp")
    ketinggian = data.get("water_level")
    ph = data.get("water_pH")
    timestamp = data.get("timestamp")
else:
    suhu = ketinggian = ph = timestamp = None

history_rows = []
for item in history:
    if not isinstance(item, dict):
        continue

    history_rows.append({
        "Waktu": format_wib(item.get("timestamp"), "%d/%m %H:%M"),
        "Suhu (°C)": item.get("water_temp"),
        "Ketinggian (cm)": item.get("water_level"),
        "pH": item.get("water_pH")
    })

history_df = pd.DataFrame(history_rows)
if not history_df.empty:
    history_df = history_df.dropna(subset=["Waktu"])
    history_df = history_df.set_index("Waktu")


# ==========================================
# HEADER DASHBOARD
# ==========================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:
    st.title("🐟 Aqua Smart Dashboard")
    st.caption(
        "Pantau kondisi sistem aquaponik secara real-time."
    )

with header_col2:
    st.write("")
    if st.button("🔄 Segarkan Telemetri", use_container_width=True):
        st.rerun()

st.divider()


# ==========================================
# STATUS SISTEM
# ==========================================

col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    st.caption("AQUA SMART | AQUAPONICS MONITORING")
    st.markdown("**Dashboard Utama**")
    st.caption("Monitoring kondisi air dan aktivitas sistem.")

with col2:
    st.caption("STATUS BACKEND")
    if backend_online:
        st.success("● Online")
    else:
        st.error("● Offline")

with col3:
    st.caption("VERSI SISTEM")
    st.markdown("**Aqua Smart v1.0**")


# ==========================================
# STASIUN ESP32 TELEMETRI
# ==========================================

st.subheader("📡 Stasiun ESP32 Telemetri")

with st.container(border=True):
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.caption("STATUS API")
        if backend_online:
            st.markdown("**🟢 Terhubung**")
        else:
            st.markdown("**🔴 Terputus**")

    with col2:
        st.caption("SUHU AIR")
        st.metric(
            "Pembacaan",
            f"{float(suhu):.1f} °C" if suhu is not None else "--"
        )

    with col3:
        st.caption("KETINGGIAN AIR")
        st.metric(
            "Pembacaan",
            f"{float(ketinggian):.1f} cm"
            if ketinggian is not None else "--"
        )

    with col4:
        st.caption("TINGKAT pH")
        st.metric(
            "Pembacaan",
            f"{float(ph):.2f}" if ph is not None else "--"
        )

if has_telemetry:
    st.success("Data sensor berhasil diterima dari FastAPI.")
elif backend_online:
    st.warning("Backend aktif, tetapi belum ada data sensor.")
else:
    st.error("Backend tidak dapat dihubungi.")

if telemetry_error and "belum tersedia" not in telemetry_error.lower():
    st.caption(f"Info telemetri: {telemetry_error}")


# ==========================================
# RINGKASAN PARAMETER AIR
# ==========================================

st.divider()
st.subheader("💧 Ringkasan Parameter Air")

col1, col2, col3 = st.columns(3)

if has_telemetry:
    with col1:
        with st.container(border=True):
            st.markdown("🌡️ **Suhu Air Kolam**")
            st.metric(
                "Suhu Terkini",
                f"{float(suhu):.1f} °C" if suhu is not None else "--"
            )
            st.caption("Sensor DS18B20")

    with col2:
        with st.container(border=True):
            st.markdown("💧 **Ketinggian Air**")
            st.metric(
                "Ketinggian Terkini",
                f"{float(ketinggian):.1f} cm"
                if ketinggian is not None else "--"
            )
            st.caption("Sensor JSN-SR04T")

    with col3:
        with st.container(border=True):
            st.markdown("🧪 **Tingkat Keasaman pH**")
            st.metric(
                "pH Terkini",
                f"{float(ph):.2f}" if ph is not None else "--"
            )
            st.caption("Sensor pH-4502C")
else:
    st.info("Data parameter sensor belum tersedia.")


# ==========================================
# GRAFIK FLUKTUASI BERDASARKAN RIWAYAT API
# ==========================================

st.divider()
st.subheader("📈 Analisis Kondisi Air")

col1, col2 = st.columns([1.15, 1])

with col1:
    with st.container(border=True):
        st.markdown("**Tren Fluktuasi Parameter**")
        st.caption(
            "Grafik menggunakan data riwayat telemetri dari backend."
        )

        if not history_df.empty:
            tab1, tab2, tab3 = st.tabs([
                "🌡️ Suhu",
                "💧 Ketinggian",
                "🧪 pH"
            ])

            with tab1:
                chart = history_df[["Suhu (°C)"]].dropna()
                if not chart.empty:
                    st.line_chart(
                        chart, color="#15966C", height=220
                    )
                else:
                    st.info("Data historis suhu belum tersedia.")

            with tab2:
                chart = history_df[["Ketinggian (cm)"]].dropna()
                if not chart.empty:
                    st.line_chart(
                        chart, color="#2697C5", height=220
                    )
                else:
                    st.info("Data historis ketinggian belum tersedia.")

            with tab3:
                chart = history_df[["pH"]].dropna()
                if not chart.empty:
                    st.line_chart(
                        chart, color="#D6A33B", height=220
                    )
                else:
                    st.info("Data historis pH belum tersedia.")
        else:
            st.info("Grafik menunggu data riwayat telemetri.")

        if history_error:
            st.caption(f"Info riwayat: {history_error}")


# ==========================================
# PREDIKSI SUHU AIR 60 MENIT
# ==========================================

with col2:
    with st.container(border=True):
        st.markdown("**🤖 Prediksi Suhu Air**")
        st.caption("Prediksi 60 menit ke depan.")

        if isinstance(prediction_data, dict):
            prediction_status = prediction_data.get("status")

            if prediction_status == "available":
                predictions = prediction_data.get("predictions") or {}
                predicted_temp = predictions.get("water_temp")
                target_at = prediction_data.get("target_at")

                st.metric(
                    "Prediksi Suhu 60 Menit",
                    f"{float(predicted_temp):.1f} °C"
                    if predicted_temp is not None else "--"
                )

                if target_at:
                    st.caption(
                        f"Waktu target: {format_wib(target_at)} WIB"
                    )

                st.success("Prediksi berhasil diterima dari model ML.")

            elif prediction_status == "unavailable":
                st.info(
                    "Prediksi belum tersedia. Sistem menunggu "
                    "30 menit data telemetri kontinu."
                )
            else:
                st.warning("Status prediksi dari backend tidak dikenali.")
        else:
            st.info(
                "Prediksi belum dapat diambil dari backend. "
                "Periksa koneksi API."
            )

        if prediction_error:
            st.caption(f"Info prediksi: {prediction_error}")


# ==========================================
# LOG TELEMETRI
# ==========================================

st.divider()
st.subheader("📋 Log Telemetri Terbaru")

with st.container(border=True):
    if has_telemetry:
        telemetry = pd.DataFrame({
            "Parameter": ["Suhu Air", "Ketinggian Air", "pH Air"],
            "Node Sensor": ["DS18B20", "JSN-SR04T", "pH-4502C"],
            "Nilai Terbaru": [
                f"{float(suhu):.1f} °C" if suhu is not None else "--",
                f"{float(ketinggian):.1f} cm"
                if ketinggian is not None else "--",
                f"{float(ph):.2f}" if ph is not None else "--"
            ],
            "Status": ["Diterima", "Diterima", "Diterima"]
        })

        st.dataframe(
            telemetry,
            use_container_width=True,
            hide_index=True
        )

        if timestamp:
            st.caption(
                f"Telemetri terakhir: {format_wib(timestamp)} WIB"
            )
    else:
        st.info("Belum ada data telemetri.")


# ==========================================
# FOOTER
# ==========================================

st.divider()
st.caption(
    "Aqua Smart Monitoring System | IoT Aquaponics | Version 1.0"
)
