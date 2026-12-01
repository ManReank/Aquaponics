
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, date
import math


# ==========================================
# KONFIGURASI
# ==========================================

st.set_page_config(
    page_title="Riwayat Data | Aqua Smart",
    page_icon="📋",
    layout="wide"
)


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
# DUMMY DATA SEMENTARA
# ==========================================

def get_history_data():

    records = []

    now = datetime.now()

    for i in range(50):

        waktu = now - timedelta(minutes=5 * i)

        suhu = round(
            27.5 + (0.4 * math.sin(i * 0.7)),
            1
        )

        ketinggian = round(
            25 + (0.8 * math.sin(i * 0.5)),
            1
        )

        ph = round(
            6.8 + (0.15 * math.sin(i * 0.4)),
            2
        )

        records.append({
            "id": i + 1,
            "device_id": "ESP32-AQ01",
            "timestamp": waktu,
            "suhu_air": suhu,
            "ketinggian_air": ketinggian,
            "ph_air": ph,
            "status": "Simulasi"
        })

    return pd.DataFrame(records)


# ==========================================
# AMBIL DATA
# ==========================================

df = get_history_data()


# ==========================================
# HEADER
# ==========================================

header1, header2 = st.columns([4, 1])

with header1:

    st.title("📋 Riwayat Data Telemetri")

    st.caption(
        "Log historis pembacaan sensor pada sistem aquaponik."
    )

with header2:

    st.write("")

    if st.button(
        "🔄 Segarkan Log",
        use_container_width=True
    ):
        st.rerun()


st.divider()


# ==========================================
# STATUS SISTEM
# ==========================================

col1, col2 = st.columns([2, 1])

with col1:

    st.warning(
        "MODE DEMO: Data yang ditampilkan masih berupa dummy "
        "dan belum diambil dari database atau FastAPI."
    )

with col2:

    st.info("Sumber Data: Simulasi Lokal")


# ==========================================
# FILTER RIWAYAT
# ==========================================

st.subheader("🔎 Filter Riwayat Data")

filter1, filter2, filter3 = st.columns([2, 2, 2])

with filter1:

    keyword = st.text_input(
        "Pencarian",
        placeholder="Cari waktu, sensor ID..."
    )

with filter2:

    date_range = st.date_input(
        "Periode Pengukuran",
        value=(
            (datetime.now() - timedelta(days=7)).date(),
            date.today()
        )
    )

with filter3:

    parameter = st.selectbox(
        "Parameter Sensor",
        [
            "Semua Parameter",
            "Suhu Air",
            "Ketinggian Air",
            "pH Air"
        ]
    )


# ==========================================
# FILTER STATUS
# ==========================================

status_filter = st.radio(
    "Kategori Data",
    [
        "Semua Data",
        "Data Dummy"
    ],
    horizontal=True
)


# ==========================================
# PROSES FILTER
# ==========================================

filtered_df = df.copy()

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

    start_date, end_date = date_range

    if start_date and end_date:

        filtered_df = filtered_df[
            (filtered_df["timestamp"].dt.date >= start_date) &
            (filtered_df["timestamp"].dt.date <= end_date)
        ]

if keyword:

    keyword = keyword.lower()

    filtered_df = filtered_df[
        filtered_df.apply(
            lambda row: (
                keyword in str(row["device_id"]).lower()
                or keyword in str(row["timestamp"]).lower()
                or keyword in str(row["status"]).lower()
            ),
            axis=1
        )
    ]

if parameter != "Semua Parameter":

    parameter_columns = {
        "Suhu Air": "suhu_air",
        "Ketinggian Air": "ketinggian_air",
        "pH Air": "ph_air"
    }

    selected_column = parameter_columns[parameter]

    filtered_df = filtered_df[
        filtered_df[selected_column].notna()
    ]


# ==========================================
# RINGKASAN DATA
# ==========================================

st.divider()

st.subheader("📊 Ringkasan Riwayat")

total_data = len(filtered_df)

avg_suhu = (
    filtered_df["suhu_air"].mean()
    if total_data else 0
)

avg_ph = (
    filtered_df["ph_air"].mean()
    if total_data else 0
)

avg_air = (
    filtered_df["ketinggian_air"].mean()
    if total_data else 0
)

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Total Data",
        f"{total_data}"
    )

with col2:

    st.metric(
        "Rata-rata Suhu",
        f"{avg_suhu:.2f} °C"
    )

with col3:

    st.metric(
        "Rata-rata pH",
        f"{avg_ph:.2f}"
    )

with col4:

    st.metric(
        "Rata-rata Ketinggian",
        f"{avg_air:.2f} cm"
    )


# ==========================================
# INFORMASI SENSOR TERBARU
# ==========================================

st.divider()

st.subheader("📡 Pembacaan Sensor Terbaru")

if not filtered_df.empty:

    latest = filtered_df.sort_values(
        "timestamp",
        ascending=False
    ).iloc[0]

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(border=True):

            st.caption("🌡️ SUHU AIR")

            st.metric(
                "Pembacaan Terbaru",
                f"{latest['suhu_air']:.1f} °C"
            )

    with col2:

        with st.container(border=True):

            st.caption("💧 KETINGGIAN AIR")

            st.metric(
                "Pembacaan Terbaru",
                f"{latest['ketinggian_air']:.1f} cm"
            )

    with col3:

        with st.container(border=True):

            st.caption("🧪 pH AIR")

            st.metric(
                "Pembacaan Terbaru",
                f"{latest['ph_air']:.2f}"
            )

else:

    st.info("Tidak ada data pada periode yang dipilih.")


# ==========================================
# TABEL RIWAYAT
# ==========================================

st.divider()

st.subheader("📋 Tabel Riwayat Pengukuran")

st.caption(
    "Daftar rekaman pembacaan sensor berdasarkan periode yang dipilih."
)


# Pagination sederhana

items_per_page = 10

total_pages = max(
    1,
    math.ceil(len(filtered_df) / items_per_page)
)

if "history_page" not in st.session_state:
    st.session_state.history_page = 1

if st.session_state.history_page > total_pages:
    st.session_state.history_page = total_pages


col1, col2 = st.columns([3, 1])

with col1:

    st.write(
        f"Menampilkan {len(filtered_df)} rekaman pengukuran."
    )

with col2:

    page = st.selectbox(
        "Halaman",
        options=list(range(1, total_pages + 1)),
        index=st.session_state.history_page - 1
    )

    st.session_state.history_page = page


start_index = (page - 1) * items_per_page
end_index = start_index + items_per_page

page_df = filtered_df.sort_values(
    "timestamp",
    ascending=False
).iloc[start_index:end_index]


if not page_df.empty:

    display_df = pd.DataFrame({

        "Waktu": page_df["timestamp"].dt.strftime(
            "%d-%m-%Y %H:%M:%S"
        ),

        "Sensor Node": page_df["device_id"],

        "Suhu Air (°C)": page_df["suhu_air"],

        "Ketinggian Air (cm)": page_df["ketinggian_air"],

        "pH Air": page_df["ph_air"],

        "Status": page_df["status"]

    })

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("Belum ada rekaman pengukuran untuk ditampilkan.")


# ==========================================
# EKSPOR CSV
# ==========================================

st.divider()

st.subheader("📥 Ekspor Data")

if not filtered_df.empty:

    export_df = filtered_df.drop(
        columns=["status"],
        errors="ignore"
    ).copy()

    export_df["timestamp"] = (
        export_df["timestamp"].dt.strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    )

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="⬇️ Ekspor CSV Lengkap",
        data=csv_data,
        file_name="riwayat_data_aquaponik.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    st.warning("Tidak ada data untuk diekspor.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Aqua Smart Monitoring System | Riwayat Data | Version 1.0"
)
