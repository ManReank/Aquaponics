
import streamlit as st

st.set_page_config(
    page_title="Pengaturan | Aqua Smart",
    page_icon="⚙️",
    layout="wide"
)

# HEADER
st.title("⚙️ Pengaturan Sistem")
st.caption("Kelola konfigurasi dan informasi sistem Aqua Smart Monitoring.")

st.divider()

# INFORMASI PERANGKAT
st.subheader("🔌 Informasi Perangkat")

col1, col2 = st.columns(2)

with col1:
    st.info("**ESP32 Controller**\n\nMikrokontroler utama sistem.")
    st.info("**DS18B20**\n\nSensor suhu air.")

with col2:
    st.info("**JSN-SR04T**\n\nSensor ketinggian air.")
    st.info("**pH-4502C**\n\nSensor tingkat keasaman air.")

st.divider()

# BATAS NORMAL SENSOR
st.subheader("📊 Batas Normal Sensor")
st.caption("Atur rentang nilai sensor sebagai acuan monitoring.")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**🌡️ Suhu Air (°C)**")

    suhu_min = st.number_input(
        "Suhu Minimum",
        min_value=0.0,
        max_value=50.0,
        value=24.0,
        step=0.5
    )

    suhu_max = st.number_input(
        "Suhu Maksimum",
        min_value=0.0,
        max_value=50.0,
        value=30.0,
        step=0.5
    )

    st.markdown("**💧 pH Air**")

    ph_min = st.number_input(
        "pH Minimum",
        min_value=0.0,
        max_value=14.0,
        value=6.0,
        step=0.1
    )

    ph_max = st.number_input(
        "pH Maksimum",
        min_value=0.0,
        max_value=14.0,
        value=7.5,
        step=0.1
    )

with col2:
    st.markdown("**📏 Ketinggian Air (cm)**")

    air_min = st.number_input(
        "Ketinggian Minimum",
        min_value=0.0,
        max_value=500.0,
        value=10.0,
        step=1.0
    )

    air_max = st.number_input(
        "Ketinggian Maksimum",
        min_value=0.0,
        max_value=500.0,
        value=30.0,
        step=1.0
    )

st.divider()

# SIMPAN PENGATURAN
st.subheader("💾 Simpan Pengaturan")

if st.button("Simpan Pengaturan", type="primary"):

    if suhu_min >= suhu_max:
        st.error("Suhu minimum harus lebih kecil dari maksimum.")

    elif ph_min >= ph_max:
        st.error("pH minimum harus lebih kecil dari maksimum.")

    elif air_min >= air_max:
        st.error("Ketinggian minimum harus lebih kecil dari maksimum.")

    else:
        st.session_state["batas_sensor"] = {
            "suhu_min": suhu_min,
            "suhu_max": suhu_max,
            "ph_min": ph_min,
            "ph_max": ph_max,
            "air_min": air_min,
            "air_max": air_max
        }

        st.success("Pengaturan berhasil disimpan!")

st.divider()

# INFORMASI SISTEM
st.subheader("🖥️ Informasi Sistem")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Versi Sistem", "1.0")

with col2:
    st.metric("Backend", "FastAPI")

with col3:
    st.metric("Frontend", "Streamlit")

st.caption("Aqua Smart Monitoring System © 2026")
