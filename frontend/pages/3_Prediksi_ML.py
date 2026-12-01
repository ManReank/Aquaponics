
import streamlit as st
import requests
import pandas as pd
import math

API_URL = "http://127.0.0.1:8000"


# ==========================================
# CUSTOM STYLE - AQUA SMART (LIGHT THEME)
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

def get_latest_data():

    try:
        response = requests.get(
            f"{API_URL}/sensor/latest",
            timeout=5
        )

        if response.status_code == 200:

            result = response.json()

            required = ["suhu_air", "ph_air"]

            if isinstance(result, dict) and all(
                key in result for key in required
            ):
                return result, True

        return None, True

    except requests.exceptions.RequestException:
        return None, False


data, backend_online = get_latest_data()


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

        st.warning("● Belum Terintegrasi")

with col3:

    with st.container(border=True):

        st.caption("HORIZON PREDIKSI")

        st.markdown("**1 Jam ke Depan**")


st.info(
    "Tampilan prediksi telah disiapkan. "
    "Model Machine Learning belum diintegrasikan."
)


# ==========================================
# PARAMETER PREDIKSI
# ==========================================

st.divider()

st.subheader("📊 Parameter Prediksi")

st.caption(
    "Parameter awal diperoleh dari data sensor terbaru "
    "atau dapat diubah secara manual untuk simulasi."
)


if data:

    default_suhu = float(data["suhu_air"])
    default_ph = float(data["ph_air"])

    st.success("Parameter awal diperoleh dari FastAPI.")

else:

    default_suhu = 28.5
    default_ph = 6.8

    st.warning(
        "Data sensor belum tersedia. "
        "Menggunakan nilai awal sebagai contoh."
    )


col1, col2 = st.columns(2)

with col1:

    suhu = st.number_input(
        "🌡️ Suhu Air (°C)",
        min_value=0.0,
        max_value=100.0,
        value=default_suhu,
        step=0.1
    )

with col2:

    ph = st.number_input(
        "🧪 pH Air",
        min_value=0.0,
        max_value=14.0,
        value=default_ph,
        step=0.1
    )


# ==========================================
# SIMULASI PREDIKSI SEMENTARA
# ==========================================

st.divider()

st.subheader("🔮 Hasil Estimasi 1 Jam")

st.caption(
    "Estimasi kondisi suhu dan pH air untuk satu jam mendatang."
)

st.warning(
    "DATA SIMULASI: Hasil berikut bukan prediksi "
    "dari model Machine Learning."
)


# Nilai ilustrasi, bukan hasil model ML

prediksi_suhu = round(
    suhu + 0.15 * math.sin(1),
    2
)

prediksi_ph = round(
    ph + 0.02 * math.sin(1),
    2
)


# ==========================================
# RINGKASAN HASIL
# ==========================================

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "🌡️ Estimasi Suhu Air",
        f"{prediksi_suhu:.2f} °C",
        f"{prediksi_suhu - suhu:+.2f} °C"
    )

with col2:

    st.metric(
        "🧪 Estimasi pH Air",
        f"{prediksi_ph:.2f}",
        f"{prediksi_ph - ph:+.2f}"
    )


# ==========================================
# GRAFIK PREDIKSI SUHU
# ==========================================

st.divider()

st.subheader("📈 Grafik Prediksi")

with st.container(border=True):

    st.markdown("**🌡️ Suhu Air**")

    st.caption(
        "Perbandingan nilai suhu saat ini dan estimasi satu jam."
    )

    suhu_df = pd.DataFrame({
        "Suhu Aktual": [suhu, None],
        "Estimasi Suhu": [suhu, prediksi_suhu]
    }, index=["Sekarang", "+1 Jam"])

    st.line_chart(
        suhu_df,
        color=["#2697C5", "#15966C"],
        height=300
    )


# ==========================================
# GRAFIK PREDIKSI pH
# ==========================================

with st.container(border=True):

    st.markdown("**🧪 Tingkat Keasaman Air (pH)**")

    st.caption(
        "Perbandingan nilai pH saat ini dan estimasi satu jam."
    )

    ph_df = pd.DataFrame({
        "pH Aktual": [ph, None],
        "Estimasi pH": [ph, prediksi_ph]
    }, index=["Sekarang", "+1 Jam"])

    st.line_chart(
        ph_df,
        color=["#2697C5", "#15966C"],
        height=300
    )


# ==========================================
# TABEL ESTIMASI
# ==========================================

st.divider()

st.subheader("📋 Detail Estimasi Prediksi")

prediction_table = pd.DataFrame({
    "Parameter": [
        "Suhu Air",
        "pH Air"
    ],
    "Nilai Saat Ini": [
        f"{suhu:.2f} °C",
        f"{ph:.2f}"
    ],
    "Estimasi +1 Jam": [
        f"{prediksi_suhu:.2f} °C",
        f"{prediksi_ph:.2f}"
    ]
})

st.dataframe(
    prediction_table,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# INFORMASI MODEL
# ==========================================

st.divider()

st.subheader("⚙️ Informasi Model Machine Learning")

with st.container(border=True):

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Informasi Model**")

        st.write("Nama Sistem: Aqua Smart ML")

        st.write("Algoritma: Random Forest Regression")

        st.write("Pendekatan: Multi-output")

        st.write("Target: Suhu Air dan pH Air")

        st.write("Horizon Prediksi: 1 Jam")

    with col2:

        st.markdown("**Status Integrasi**")

        st.write("Backend: FastAPI")

        st.write("Model ML: Belum Terintegrasi")

        st.write("Sumber Grafik: Simulasi")

        st.write("Status Prediksi: Ilustrasi")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Aqua Smart Monitoring System | Machine Learning | Version 1.0"
)
