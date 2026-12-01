
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, timezone


# ==========================================
# KONFIGURASI
# ==========================================

API_URL = "http://127.0.0.1:8000"

# Sementara menggunakan dummy
USE_DUMMY_DATA = True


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
# DUMMY DATA PERANGKAT
# ==========================================

def get_device_data():

    now = datetime.now(timezone.utc)

    return [
        {
            "device_id": "device-01",
            "status": "online",
            "timestamp": (
                now - timedelta(seconds=8)
            ).isoformat()
        }
    ]


# ==========================================
# AMBIL DATA
# ==========================================

devices = get_device_data()


# ==========================================
# HEADER
# ==========================================

header1, header2 = st.columns([4, 1])

with header1:

    st.title("📡 Device Status")

    st.caption(
        "Pemantauan status konektivitas perangkat ESP32 "
        "pada sistem aquaponik."
    )

with header2:

    st.write("")

    if st.button(
        "🔄 Refresh Status",
        use_container_width=True
    ):
        st.rerun()


st.divider()


# ==========================================
# STATUS MODE
# ==========================================

st.warning(
    "MODE DEMO: Informasi perangkat masih menggunakan "
    "data dummy dan belum terhubung ke REST API."
)


# ==========================================
# RINGKASAN PERANGKAT
# ==========================================

st.subheader("📊 Ringkasan Perangkat")

total_devices = len(devices)

online_devices = sum(
    1 for device in devices
    if device["status"].lower() == "online"
)

offline_devices = total_devices - online_devices

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total Perangkat",
        total_devices
    )

with col2:

    st.metric(
        "Perangkat Online",
        online_devices
    )

with col3:

    st.metric(
        "Perangkat Offline",
        offline_devices
    )


# ==========================================
# DETAIL PERANGKAT
# ==========================================

st.divider()

st.subheader("🖥️ Informasi Perangkat")


for device in devices:

    with st.container(border=True):

        col1, col2 = st.columns([3, 1])

        with col1:

            st.markdown("### 🔌 " + device["device_id"])

            st.caption(
                "Node perangkat ESP32 | Sistem Aquaponik"
            )

        with col2:

            if device["status"].lower() == "online":

                st.success("● Online")

            else:

                st.error("● Offline")


        st.divider()

        timestamp = datetime.fromisoformat(
            device["timestamp"]
        )

        local_timestamp = timestamp.astimezone()

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Status Perangkat**")

            st.write(device["status"].upper())

            st.markdown("**Device ID**")

            st.write(device["device_id"])

        with col2:

            st.markdown("**Komunikasi Terakhir**")

            st.write(
                local_timestamp.strftime(
                    "%d-%m-%Y %H:%M:%S"
                )
            )

            st.markdown("**Sumber Status**")

            st.write("MQTT Status")


# ==========================================
# INFORMASI KOMUNIKASI
# ==========================================

st.divider()

st.subheader("📡 Informasi Komunikasi")

with st.container(border=True):

    st.markdown("**Protokol Komunikasi**")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**IoT Communication**")

        st.write("MQTT")

        st.markdown("**MQTT Broker**")

        st.write("Eclipse Mosquitto")

    with col2:

        st.markdown("**Data Format**")

        st.write("JSON")

        st.markdown("**QoS**")

        st.write("1")


# ==========================================
# TOPIC MQTT
# ==========================================

st.subheader("📨 MQTT Topic")

with st.container(border=True):

    st.markdown("**Topic Status Perangkat**")

    st.code(
        "aquaponics/device-01/status",
        language="text"
    )

    st.caption(
        "Topic digunakan untuk menerima informasi "
        "status konektivitas perangkat ESP32."
    )


# ==========================================
# INFORMASI STATUS
# ==========================================

st.divider()

st.subheader("ℹ️ Informasi Sistem")

with st.container(border=True):

    st.markdown("**Mekanisme Pemantauan Perangkat**")

    st.write(
        "Backend menerima informasi status perangkat "
        "melalui MQTT Subscriber."
    )

    st.write(
        "MQTT Last Will and Testament (LWT) digunakan "
        "untuk mendeteksi perangkat yang terputus "
        "secara tidak normal."
    )

    st.write(
        "Dashboard memperoleh informasi perangkat "
        "melalui REST API FastAPI."
    )

    st.info(
        "Endpoint integrasi: GET /api/v1/devices"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Aqua Smart Monitoring System | Device Status | Version 1.0"
)
