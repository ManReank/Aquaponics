
import streamlit as st
import requests
import pandas as pd
import math
from datetime import datetime, timedelta

API_URL = "http://127.0.0.1:8000"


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

def get_latest_data():
    try:
        response = requests.get(
            f"{API_URL}/sensor/latest",
            timeout=5
        )

        if response.status_code == 200:
            result = response.json()

            required = [
                "suhu_air",
                "ketinggian_air",
                "ph_air"
            ]

            if isinstance(result, dict) and all(
                key in result for key in required
            ):
                return result, True

        return None, True

    except requests.exceptions.RequestException:
        return None, False


data, backend_online = get_latest_data()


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

        if data:
            st.metric(
                "Pembacaan",
                f"{float(data['suhu_air']):.1f} °C"
            )
        else:
            st.metric("Pembacaan", "--")

    with col3:
        st.caption("KETINGGIAN AIR")

        if data:
            st.metric(
                "Pembacaan",
                f"{float(data['ketinggian_air']):.1f} cm"
            )
        else:
            st.metric("Pembacaan", "--")

    with col4:
        st.caption("TINGKAT pH")

        if data:
            st.metric(
                "Pembacaan",
                f"{float(data['ph_air']):.2f}"
            )
        else:
            st.metric("Pembacaan", "--")

if data:
    st.success("Data sensor berhasil diterima dari FastAPI.")
elif backend_online:
    st.warning("Backend aktif, tetapi belum ada data sensor.")
else:
    st.error("Backend tidak dapat dihubungi.")


# ==========================================
# RINGKASAN PARAMETER AIR
# ==========================================

st.divider()

st.subheader("💧 Ringkasan Parameter Air")

col1, col2, col3 = st.columns(3)

if data:

    with col1:
        with st.container(border=True):
            st.markdown("🌡️ **Suhu Air Kolam**")
            st.metric(
                "Suhu Terkini",
                f"{float(data['suhu_air']):.1f} °C"
            )
            st.caption("Sensor DS18B20")

    with col2:
        with st.container(border=True):
            st.markdown("💧 **Ketinggian Air**")
            st.metric(
                "Ketinggian Terkini",
                f"{float(data['ketinggian_air']):.1f} cm"
            )
            st.caption("Sensor JSN-SR04T")

    with col3:
        with st.container(border=True):
            st.markdown("🧪 **Tingkat Keasaman pH**")
            st.metric(
                "pH Terkini",
                f"{float(data['ph_air']):.2f}"
            )
            st.caption("Sensor pH-4502C")

else:
    st.info("Data parameter sensor belum tersedia.")


# ==========================================
# GRAFIK FLUKTUASI 24 JAM
# ==========================================

st.divider()

st.subheader("📈 Analisis Kondisi Air")

col1, col2 = st.columns([1.15, 1])

with col1:

    with st.container(border=True):

        st.markdown("**Tren Fluktuasi Parameter 24 Jam**")

        st.caption(
            "Perubahan suhu, ketinggian air, dan pH."
        )

        st.caption("🟡 DATA SIMULASI - BUKAN DATA HISTORIS ASLI")

        if data:

            suhu_now = float(data["suhu_air"])
            air_now = float(data["ketinggian_air"])
            ph_now = float(data["ph_air"])

            waktu = [
                (datetime.now() - timedelta(hours=23-i))
                .strftime("%H:%M")
                for i in range(24)
            ]

            suhu_values = [
                round(
                    suhu_now
                    + 0.7 * math.sin(i / 2.8)
                    + 0.25 * math.cos(i / 1.7),
                    2
                )
                for i in range(24)
            ]

            air_values = [
                round(
                    air_now
                    + 1.2 * math.sin(i / 4)
                    + 0.3 * math.cos(i / 2),
                    2
                )
                for i in range(24)
            ]

            ph_values = [
                round(
                    ph_now
                    + 0.12 * math.sin(i / 3)
                    + 0.04 * math.cos(i / 2),
                    2
                )
                for i in range(24)
            ]

            tab1, tab2, tab3 = st.tabs([
                "🌡️ Suhu",
                "💧 Ketinggian",
                "🧪 pH"
            ])

            with tab1:
                chart_suhu = pd.DataFrame({
                    "Waktu": waktu,
                    "Suhu (°C)": suhu_values
                }).set_index("Waktu")

                st.line_chart(
                    chart_suhu,
                    color="#15966C",
                    height=220
                )

            with tab2:
                chart_air = pd.DataFrame({
                    "Waktu": waktu,
                    "Ketinggian (cm)": air_values
                }).set_index("Waktu")

                st.line_chart(
                    chart_air,
                    color="#2697C5",
                    height=220
                )

            with tab3:
                chart_ph = pd.DataFrame({
                    "Waktu": waktu,
                    "pH": ph_values
                }).set_index("Waktu")

                st.line_chart(
                    chart_ph,
                    color="#D6A33B",
                    height=220
                )

        else:
            st.info("Grafik menunggu data sensor.")


# ==========================================
# PREDIKSI SUHU AIR 6 JAM
# ==========================================

with col2:

    with st.container(border=True):

        st.markdown("**🤖 Prediksi Suhu Air (6 Jam ke Depan)**")

        st.caption(
            "Estimasi perubahan suhu air."
        )

        st.caption("🟡 DATA SIMULASI - BELUM DARI MODEL ML")

        if data:

            suhu_now = float(data["suhu_air"])

            jam = [
                "Sekarang",
                "+1 Jam",
                "+2 Jam",
                "+3 Jam",
                "+4 Jam",
                "+5 Jam",
                "+6 Jam"
            ]

            prediksi = [
                round(
                    suhu_now + 0.18 * i
                    + 0.08 * math.sin(i),
                    2
                )
                for i in range(7)
            ]

            prediction_df = pd.DataFrame({
                "Waktu": jam,
                "Suhu Prediksi (°C)": prediksi
            }).set_index("Waktu")

            st.line_chart(
                prediction_df,
                color="#15966C",
                height=220
            )

            st.success(
                f"Estimasi suhu 6 jam: {prediksi[-1]:.1f} °C"
            )

        else:
            st.info("Prediksi menunggu data sensor.")


# ==========================================
# LOG TELEMETRI
# ==========================================

st.divider()

st.subheader("📋 Log Telemetri Terbaru")

with st.container(border=True):

    if data:

        telemetry = pd.DataFrame({
            "Parameter": [
                "Suhu Air",
                "Ketinggian Air",
                "pH Air"
            ],
            "Node Sensor": [
                "DS18B20",
                "JSN-SR04T",
                "pH-4502C"
            ],
            "Nilai Terbaru": [
                f"{float(data['suhu_air']):.1f} °C",
                f"{float(data['ketinggian_air']):.1f} cm",
                f"{float(data['ph_air']):.2f}"
            ],
            "Status": [
                "Diterima",
                "Diterima",
                "Diterima"
            ]
        })

        st.dataframe(
            telemetry,
            use_container_width=True,
            hide_index=True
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
