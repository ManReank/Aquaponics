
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
# AMBIL DATA REST API
# ==========================================

health_data, health_error = api_get("/api/v1/health")

telemetry, telemetry_error = api_get(
    "/api/v1/telemetry/latest"
)

prediction, prediction_error = api_get(
    "/api/v1/predictions/latest"
)

backend_online = (
    isinstance(health_data, dict)
    and health_data.get("status") == "ok"
)

has_telemetry = isinstance(telemetry, dict)

prediction_available = (
    isinstance(prediction, dict)
    and prediction.get("status") == "available"
)

prediction_unavailable = (
    isinstance(prediction, dict)
    and prediction.get("status") == "unavailable"
)

prediction_values = (
    prediction.get("predictions")
    if prediction_available
    else None
)

if not isinstance(prediction_values, dict):
    prediction_values = {}


# ==========================================
# HEADER
# ==========================================

header1, header2 = st.columns([4, 1])

with header1:
    st.title("🤖 Prediksi Machine Learning")

    st.caption(
        "Analisis dan estimasi kondisi suhu serta pH air "
        "pada sistem aquaponik."
    )

with header2:
    st.write("")

    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()


st.divider()


# ==========================================
# STATUS SISTEM PREDIKSI
# ==========================================

st.subheader("🧠 Sistem Prediksi")

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.caption("STATUS BACKEND")

        if backend_online:
            st.success("● Terhubung")
        else:
            st.error("● Tidak Terhubung")

with col2:
    with st.container(border=True):
        st.caption("STATUS MODEL ML")

        if prediction_available:
            st.success("● Prediksi Tersedia")
        elif prediction_unavailable:
            st.warning("● Menunggu Data")
        else:
            st.warning("● Belum Diketahui")

with col3:
    with st.container(border=True):
        st.caption("HORIZON PREDIKSI")
        st.markdown("**60 Menit ke Depan**")


if health_error:
    st.warning(health_error)

if telemetry_error and "404" not in telemetry_error:
    st.warning(f"Informasi telemetri: {telemetry_error}")

if prediction_error and "404" not in prediction_error:
    st.warning(f"Informasi prediksi: {prediction_error}")


# ==========================================
# PARAMETER SENSOR TERBARU
# ==========================================

st.divider()

st.subheader("📊 Parameter Sensor Terbaru")

if has_telemetry:

    water_temp = telemetry.get("water_temp")
    water_ph = telemetry.get("water_pH")
    water_level = telemetry.get("water_level")

    st.success("Data sensor diperoleh dari REST API.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "🌡️ Suhu Air",
            f"{water_temp:.2f} °C"
            if isinstance(water_temp, (int, float))
            else "-"
        )

    with col2:
        st.metric(
            "🧪 pH Air",
            f"{water_ph:.2f}"
            if isinstance(water_ph, (int, float))
            else "-"
        )

    with col3:
        st.metric(
            "💧 Ketinggian Air",
            f"{water_level:.2f} cm"
            if isinstance(water_level, (int, float))
            else "-"
        )

    st.caption(
        "Waktu pembacaan: "
        + format_wib(telemetry.get("timestamp"))
    )

else:
    st.info("Data sensor terbaru belum tersedia.")


# ==========================================
# HASIL PREDIKSI
# ==========================================

st.divider()

st.subheader("🔮 Prediksi 60 Menit ke Depan")

st.caption(
    "Hasil prediksi diperoleh langsung dari endpoint "
    "/api/v1/predictions/latest."
)


if prediction_available:

    pred_temp = prediction_values.get("water_temp")
    pred_ph = prediction_values.get("water_pH")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.caption("🌡️ PREDIKSI SUHU AIR")

            st.metric(
                "Suhu Air +60 Menit",
                f"{pred_temp:.2f} °C"
                if isinstance(pred_temp, (int, float))
                else "-"
            )

    with col2:
        with st.container(border=True):
            st.caption("🧪 PREDIKSI pH AIR")

            st.metric(
                "pH Air +60 Menit",
                f"{pred_ph:.2f}"
                if isinstance(pred_ph, (int, float))
                else "-"
            )

    st.success("Prediksi tersedia dari backend.")

    st.write(
        "**Versi Model:**",
        prediction.get("model_version") or "-"
    )

    st.write(
        "**Prediksi dibuat:**",
        format_wib(prediction.get("generated_at"))
    )

    st.write(
        "**Target waktu:**",
        format_wib(prediction.get("target_at"))
    )

    st.write(
        "**Batas data input:**",
        format_wib(prediction.get("input_cutoff_at"))
    )

    # Grafik hanya ditampilkan jika kedua nilai prediksi tersedia.
    if (
        isinstance(pred_temp, (int, float))
        and isinstance(pred_ph, (int, float))
    ):
        st.divider()
        st.subheader("📈 Nilai Prediksi")

        prediction_df = pd.DataFrame({
            "Parameter": ["Suhu Air", "pH Air"],
            "Hasil Prediksi": [pred_temp, pred_ph]
        })

        st.dataframe(
            prediction_df,
            use_container_width=True,
            hide_index=True
        )

elif prediction_unavailable:

    st.info(
        "Prediksi belum tersedia. Sistem sedang menunggu "
        "30 menit data sensor kontinu untuk menghasilkan prediksi."
    )

    if prediction.get("message"):
        st.caption(prediction["message"])

else:

    st.warning(
        "Hasil prediksi belum dapat ditampilkan. "
        "Periksa koneksi backend atau ketersediaan endpoint."
    )


# ==========================================
# INFORMASI MODEL
# ==========================================

st.divider()

st.subheader("⚙️ Informasi Model Machine Learning")

with st.container(border=True):

    if isinstance(prediction, dict):

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Informasi Model**")

            st.write(
                "Versi Model:",
                prediction.get("model_version") or "-"
            )

            st.write("Target: Suhu Air dan pH Air")

            st.write(
                "Horizon Prediksi:",
                f"{prediction.get('horizon_minutes', 60)} Menit"
            )

        with col2:
            st.markdown("**Status Integrasi**")

            st.write("Backend: FastAPI")

            st.write(
                "Status Prediksi:",
                prediction.get("status", "-")
            )

            st.write(
                "Sumber Data: REST API"
            )

    else:
        st.info(
            "Informasi model belum dapat diperoleh dari backend."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Aqua Smart Monitoring System | Machine Learning | Version 1.0"
)
