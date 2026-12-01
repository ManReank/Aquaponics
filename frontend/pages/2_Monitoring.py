
import streamlit as st
import requests
import pandas as pd
import math
from datetime import datetime, timedelta


API_URL = "http://127.0.0.1:8000"


# ==========================================
# CUSTOM STYLE - AQUA SMART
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
# AMBIL DATA SENSOR DARI FASTAPI
# ==========================================

def get_sensor_data():

    try:
        response = requests.get(
            f"{API_URL}/sensor/latest",
            timeout=5
        )

        if response.status_code == 200:

            result = response.json()

            required_fields = [
                "suhu_air",
                "ketinggian_air",
                "ph_air"
            ]

            if isinstance(result, dict) and all(
                field in result for field in required_fields
            ):
                return result, True

            return None, True

        return None, False

    except requests.exceptions.RequestException:
        return None, False


data, backend_online = get_sensor_data()


# ==========================================
# HEADER
# ==========================================

header1, header2 = st.columns([4, 1])

with header1:

    st.title("📡 Monitoring Sensor")

    st.caption(
        "Pemantauan kondisi air aquaponik secara real-time."
    )

with header2:

    st.write("")

    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()


st.divider()


# ==========================================
# STATUS SISTEM
# ==========================================

col1, col2 = st.columns([1, 3])

with col1:

    st.caption("STATUS BACKEND")

    if backend_online:
        st.success("● Terhubung")
    else:
        st.error("● Tidak Terhubung")

with col2:

    st.caption("SUMBER DATA")

    st.markdown("**FastAPI REST API | /sensor/latest**")


# ==========================================
# DATA SENSOR TERBARU
# ==========================================

st.subheader("📊 Data Sensor Terbaru")

if data:

    suhu = float(data["suhu_air"])
    ketinggian = float(data["ketinggian_air"])
    ph = float(data["ph_air"])

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(border=True):

            st.markdown("🌡️ **Suhu Air**")

            st.metric(
                "Pembacaan Terbaru",
                f"{suhu:.1f} °C"
            )

            st.caption("Sensor DS18B20")

    with col2:

        with st.container(border=True):

            st.markdown("💧 **Ketinggian Air**")

            st.metric(
                "Pembacaan Terbaru",
                f"{ketinggian:.1f} cm"
            )

            st.caption("Sensor JSN-SR04T")

    with col3:

        with st.container(border=True):

            st.markdown("🧪 **Tingkat Keasaman Air**")

            st.metric(
                "Pembacaan Terbaru",
                f"{ph:.2f}"
            )

            st.caption("Sensor pH-4502C")

    st.success("Data sensor berhasil diterima dari FastAPI.")

else:

    if backend_online:
        st.warning("Belum ada data sensor yang tersedia.")
    else:
        st.error("Backend tidak dapat dihubungi.")


# ==========================================
# DETAIL PEMBACAAN SENSOR
# ==========================================

st.divider()

st.subheader("🔍 Detail Pembacaan Sensor")

if data:

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.markdown("**Informasi Perangkat**")

            st.write("🌡️ Sensor Suhu: DS18B20")

            st.write("💧 Sensor Ketinggian Air: JSN-SR04T")

            st.write("🧪 Sensor pH: pH-4502C")

    with col2:

        with st.container(border=True):

            st.markdown("**Informasi Pembacaan**")

            if data.get("created_at"):

                st.write(
                    f"**Waktu Pembacaan:** {data['created_at']}"
                )

            else:

                st.write(
                    "**Waktu Pembacaan:** Tidak tersedia dari API"
                )

            st.write("**Sumber:** FastAPI")

            st.write("**Status:** Data berhasil diterima")

else:

    st.info("Detail sensor akan tersedia setelah data diterima.")


# ==========================================
# GRAFIK MONITORING SENSOR
# ==========================================

st.divider()

st.subheader("📈 Grafik Monitoring Sensor")

st.caption(
    "Visualisasi perubahan parameter kondisi air."
)

st.warning(
    "DATA SIMULASI: Grafik berikut belum menggunakan data historis database."
)


if data:

    waktu = [
        (datetime.now() - timedelta(hours=23-i)).strftime("%H:%M")
        for i in range(24)
    ]

    # Simulasi berdasarkan pembacaan sensor terbaru

    suhu_values = [
        round(
            suhu + 0.7 * math.sin(i / 2.8)
            + 0.25 * math.cos(i / 1.7),
            2
        )
        for i in range(24)
    ]

    air_values = [
        round(
            ketinggian + 1.2 * math.sin(i / 4)
            + 0.3 * math.cos(i / 2),
            2
        )
        for i in range(24)
    ]

    ph_values = [
        round(
            ph + 0.12 * math.sin(i / 3)
            + 0.04 * math.cos(i / 2),
            2
        )
        for i in range(24)
    ]

    tab1, tab2, tab3 = st.tabs([
        "🌡️ Suhu Air",
        "💧 Ketinggian Air",
        "🧪 pH Air"
    ])

    with tab1:

        with st.container(border=True):

            st.markdown("**Grafik Perubahan Suhu Air**")

            suhu_df = pd.DataFrame({
                "Waktu": waktu,
                "Suhu (°C)": suhu_values
            }).set_index("Waktu")

            st.line_chart(
                suhu_df,
                color="#15966C",
                height=300
            )

            st.metric(
                "Suhu Terakhir",
                f"{suhu:.1f} °C"
            )

    with tab2:

        with st.container(border=True):

            st.markdown("**Grafik Perubahan Ketinggian Air**")

            air_df = pd.DataFrame({
                "Waktu": waktu,
                "Ketinggian (cm)": air_values
            }).set_index("Waktu")

            st.line_chart(
                air_df,
                color="#2697C5",
                height=300
            )

            st.metric(
                "Ketinggian Terakhir",
                f"{ketinggian:.1f} cm"
            )

    with tab3:

        with st.container(border=True):

            st.markdown("**Grafik Perubahan pH Air**")

            ph_df = pd.DataFrame({
                "Waktu": waktu,
                "pH": ph_values
            }).set_index("Waktu")

            st.line_chart(
                ph_df,
                color="#D6A33B",
                height=300
            )

            st.metric(
                "pH Terakhir",
                f"{ph:.2f}"
            )

else:

    st.info("Grafik menunggu data sensor tersedia.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Aqua Smart Monitoring System | Monitoring Sensor | Version 1.0"
)
