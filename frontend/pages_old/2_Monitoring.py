import streamlit as st
import pandas as pd

from utils.api import api_get, format_wib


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

health_data, health_error = api_get("/api/v1/health")
data, telemetry_error = api_get("/api/v1/telemetry/latest")
history, history_error = api_get(
    "/api/v1/telemetry/history",
    params={"limit": 500}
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
    st.markdown("**FastAPI REST API | /api/v1/telemetry/latest**")


# ==========================================
# DATA SENSOR TERBARU
# ==========================================

st.subheader("📊 Data Sensor Terbaru")

if has_telemetry:
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("🌡️ **Suhu Air**")
            st.metric(
                "Pembacaan Terbaru",
                f"{float(suhu):.1f} °C" if suhu is not None else "--"
            )
            st.caption("Sensor DS18B20")

    with col2:
        with st.container(border=True):
            st.markdown("💧 **Ketinggian Air**")
            st.metric(
                "Pembacaan Terbaru",
                f"{float(ketinggian):.1f} cm"
                if ketinggian is not None else "--"
            )
            st.caption("Sensor JSN-SR04T")

    with col3:
        with st.container(border=True):
            st.markdown("🧪 **Tingkat Keasaman Air**")
            st.metric(
                "Pembacaan Terbaru",
                f"{float(ph):.2f}" if ph is not None else "--"
            )
            st.caption("Sensor pH-4502C")

    st.success("Data sensor berhasil diterima dari FastAPI.")
else:
    if backend_online:
        st.warning("Belum ada data sensor yang tersedia.")
    else:
        st.error("Backend tidak dapat dihubungi.")

    if telemetry_error:
        st.caption(f"Info telemetri: {telemetry_error}")


# ==========================================
# DETAIL PEMBACAAN SENSOR
# ==========================================

st.divider()
st.subheader("🔍 Detail Pembacaan Sensor")

if has_telemetry:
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

            if timestamp:
                st.write(
                    f"**Waktu Pembacaan:** {format_wib(timestamp)} WIB"
                )
            else:
                st.write("**Waktu Pembacaan:** Tidak tersedia dari API")

            st.write("**Sumber:** FastAPI REST API")
            st.write("**Status:** Data berhasil diterima")
else:
    st.info("Detail sensor akan tersedia setelah data diterima.")


# ==========================================
# GRAFIK MONITORING SENSOR DARI RIWAYAT API
# ==========================================

st.divider()
st.subheader("📈 Grafik Monitoring Sensor")
st.caption(
    "Visualisasi perubahan parameter berdasarkan riwayat telemetri backend."
)

if not history_df.empty:
    tab1, tab2, tab3 = st.tabs([
        "🌡️ Suhu Air",
        "💧 Ketinggian Air",
        "🧪 pH Air"
    ])

    with tab1:
        with st.container(border=True):
            st.markdown("**Grafik Perubahan Suhu Air**")
            chart = history_df[["Suhu (°C)"]].dropna()

            if not chart.empty:
                st.line_chart(
                    chart,
                    color="#15966C",
                    height=300
                )
            else:
                st.info("Data historis suhu belum tersedia.")

            st.metric(
                "Suhu Terakhir",
                f"{float(suhu):.1f} °C"
                if suhu is not None else "--"
            )

    with tab2:
        with st.container(border=True):
            st.markdown("**Grafik Perubahan Ketinggian Air**")
            chart = history_df[["Ketinggian (cm)"]].dropna()

            if not chart.empty:
                st.line_chart(
                    chart,
                    color="#2697C5",
                    height=300
                )
            else:
                st.info("Data historis ketinggian belum tersedia.")

            st.metric(
                "Ketinggian Terakhir",
                f"{float(ketinggian):.1f} cm"
                if ketinggian is not None else "--"
            )

    with tab3:
        with st.container(border=True):
            st.markdown("**Grafik Perubahan pH Air**")
            chart = history_df[["pH"]].dropna()

            if not chart.empty:
                st.line_chart(
                    chart,
                    color="#D6A33B",
                    height=300
                )
            else:
                st.info("Data historis pH belum tersedia.")

            st.metric(
                "pH Terakhir",
                f"{float(ph):.2f}" if ph is not None else "--"
            )
else:
    st.info("Grafik menunggu data riwayat telemetri tersedia.")

if history_error:
    st.caption(f"Info riwayat: {history_error}")


# ==========================================
# FOOTER
# ==========================================

st.divider()
st.caption(
    "Aqua Smart Monitoring System | Monitoring Sensor | Version 1.0"
)
