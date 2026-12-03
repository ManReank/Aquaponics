
import streamlit as st
from datetime import datetime, timezone

from utils.api import api_get, utc_to_wib, format_wib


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
# AMBIL DATA REST API
# ==========================================

devices, devices_error = api_get(
    "/api/v1/devices"
)

if not isinstance(devices, list):
    devices = []


# ==========================================
# HITUNG STATUS PERANGKAT
# ==========================================

def is_device_online(last_seen):
    """
    Perangkat online jika last_seen kurang dari 5 menit.
    """

    last_seen_dt = utc_to_wib(last_seen)

    if last_seen_dt is None:
        return False

    now_wib = datetime.now(
        last_seen_dt.tzinfo
    )

    age_seconds = (
        now_wib - last_seen_dt
    ).total_seconds()

    return 0 <= age_seconds < 300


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
# STATUS KONEKSI API
# ==========================================

if devices_error:

    st.warning(
        f"Tidak dapat mengambil data perangkat: {devices_error}"
    )

else:

    st.success(
        "Data perangkat berhasil diambil dari REST API."
    )


# ==========================================
# RINGKASAN PERANGKAT
# ==========================================

st.subheader("📊 Ringkasan Perangkat")

total_devices = len(devices)

online_devices = sum(
    1 for device in devices
    if is_device_online(device.get("last_seen"))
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

if not devices:

    st.info(
        "Belum ada informasi perangkat dari backend."
    )

else:

    for device in devices:

        device_id = device.get(
            "device_id",
            "Unknown Device"
        )

        last_seen = device.get("last_seen")

        online = is_device_online(last_seen)

        last_telemetry = device.get(
            "last_telemetry"
        )

        if not isinstance(last_telemetry, dict):
            last_telemetry = {}

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.markdown(
                    f"### 🔌 {device_id}"
                )

                st.caption(
                    "Node perangkat ESP32 | Sistem Aquaponik"
                )

            with col2:

                if online:
                    st.success("● Online")
                else:
                    st.error("● Offline")

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Status Perangkat**")

                st.write(
                    "ONLINE" if online else "OFFLINE"
                )

                st.markdown("**Device ID**")

                st.write(device_id)

            with col2:

                st.markdown("**Komunikasi Terakhir**")

                st.write(
                    format_wib(last_seen)
                )

                st.markdown("**Sumber Status**")

                st.write("REST API | /api/v1/devices")

            # Data sensor terakhir yang tersedia
            st.divider()

            st.markdown("**📊 Telemetri Terakhir**")

            temp = last_telemetry.get("water_temp")
            ph = last_telemetry.get("water_pH")
            level = last_telemetry.get("water_level")

            metric1, metric2, metric3 = st.columns(3)

            with metric1:

                st.metric(
                    "🌡️ Suhu Air",
                    f"{temp:.2f} °C"
                    if isinstance(temp, (int, float))
                    else "-"
                )

            with metric2:

                st.metric(
                    "🧪 pH Air",
                    f"{ph:.2f}"
                    if isinstance(ph, (int, float))
                    else "-"
                )

            with metric3:

                st.metric(
                    "💧 Ketinggian Air",
                    f"{level:.2f} cm"
                    if isinstance(level, (int, float))
                    else "-"
                )


# ==========================================
# INFORMASI SISTEM
# ==========================================

st.divider()

st.subheader("ℹ️ Informasi Sistem")

with st.container(border=True):

    st.markdown("**Mekanisme Pemantauan Perangkat**")

    st.write(
        "Informasi perangkat diperoleh melalui REST API FastAPI."
    )

    st.write(
        "Status perangkat dihitung berdasarkan waktu komunikasi terakhir."
    )

    st.write(
        "Perangkat dianggap ONLINE jika last_seen kurang dari 5 menit."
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
