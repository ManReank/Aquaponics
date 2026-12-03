
import streamlit as st
import pandas as pd
import math

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from utils.api import api_get, utc_to_wib


# ==========================================
# KONFIGURASI
# ==========================================

st.set_page_config(
    page_title="Riwayat Data | Aqua Smart",
    page_icon="📋",
    layout="wide"
)


# ==========================================
# CUSTOM STYLE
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

history_data, history_error = api_get(
    "/api/v1/telemetry/history",
    params={"limit": 500}
)

if isinstance(history_data, list):

    df = pd.DataFrame(history_data)

else:

    df = pd.DataFrame()


# ==========================================
# NORMALISASI DATA
# ==========================================

required_columns = [
    "id",
    "device_id",
    "timestamp",
    "water_temp",
    "water_pH",
    "water_level"
]

for column in required_columns:
    if column not in df.columns:
        df[column] = None


if not df.empty:

    # Konversi UTC menjadi WIB
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        utc=True,
        errors="coerce"
    ).dt.tz_convert("Asia/Jakarta")

    # Konversi nilai sensor menjadi numerik
    numeric_columns = [
        "water_temp",
        "water_pH",
        "water_level"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.dropna(subset=["timestamp"])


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

    if history_error:
        st.warning(history_error)
    else:
        st.success(
            "Data berhasil diambil dari REST API."
        )

with col2:

    st.info("Sumber Data: FastAPI REST API")


# ==========================================
# FILTER RIWAYAT
# ==========================================

st.subheader("🔎 Filter Riwayat Data")

filter1, filter2, filter3 = st.columns([2, 2, 2])

today_wib = datetime.now(
    ZoneInfo("Asia/Jakarta")
).date()

default_start = today_wib - timedelta(days=7)

with filter1:

    keyword = st.text_input(
        "Pencarian",
        placeholder="Cari waktu, sensor ID..."
    )

with filter2:

    date_range = st.date_input(
        "Periode Pengukuran",
        value=(default_start, today_wib)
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
# PROSES FILTER
# ==========================================

filtered_df = df.copy()

if (
    not filtered_df.empty
    and isinstance(date_range, (tuple, list))
    and len(date_range) == 2
):

    start_date, end_date = date_range

    if start_date and end_date:

        filtered_df = filtered_df[
            (
                filtered_df["timestamp"].dt.date
                >= start_date
            )
            &
            (
                filtered_df["timestamp"].dt.date
                <= end_date
            )
        ]


if keyword and not filtered_df.empty:

    keyword_lower = keyword.lower()

    filtered_df = filtered_df[
        filtered_df.apply(
            lambda row: (
                keyword_lower in str(row["device_id"]).lower()
                or keyword_lower in str(row["timestamp"]).lower()
            ),
            axis=1
        )
    ]


if parameter != "Semua Parameter":

    parameter_columns = {
        "Suhu Air": "water_temp",
        "Ketinggian Air": "water_level",
        "pH Air": "water_pH"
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

avg_temp = (
    filtered_df["water_temp"].mean()
    if total_data else None
)

avg_ph = (
    filtered_df["water_pH"].mean()
    if total_data else None
)

avg_level = (
    filtered_df["water_level"].mean()
    if total_data else None
)


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Data",
        total_data
    )

with col2:
    st.metric(
        "Rata-rata Suhu",
        f"{avg_temp:.2f} °C"
        if pd.notna(avg_temp)
        else "-"
    )

with col3:
    st.metric(
        "Rata-rata pH",
        f"{avg_ph:.2f}"
        if pd.notna(avg_ph)
        else "-"
    )

with col4:
    st.metric(
        "Rata-rata Ketinggian",
        f"{avg_level:.2f} cm"
        if pd.notna(avg_level)
        else "-"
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
                f"{latest['water_temp']:.1f} °C"
                if pd.notna(latest["water_temp"])
                else "-"
            )

    with col2:

        with st.container(border=True):

            st.caption("💧 KETINGGIAN AIR")

            st.metric(
                "Pembacaan Terbaru",
                f"{latest['water_level']:.1f} cm"
                if pd.notna(latest["water_level"])
                else "-"
            )

    with col3:

        with st.container(border=True):

            st.caption("🧪 pH AIR")

            st.metric(
                "Pembacaan Terbaru",
                f"{latest['water_pH']:.2f}"
                if pd.notna(latest["water_pH"])
                else "-"
            )

else:

    st.info(
        "Tidak ada data pada periode yang dipilih."
    )


# ==========================================
# TABEL RIWAYAT
# ==========================================

st.divider()

st.subheader("📋 Tabel Riwayat Pengukuran")

st.caption(
    "Daftar rekaman pembacaan sensor berdasarkan periode yang dipilih."
)

items_per_page = 10

total_pages = max(
    1,
    math.ceil(len(filtered_df) / items_per_page)
)

if "history_page" not in st.session_state:
    st.session_state.history_page = 1

if st.session_state.history_page > total_pages:
    st.session_state.history_page = total_pages

if st.session_state.history_page < 1:
    st.session_state.history_page = 1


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

        "Waktu (WIB)": page_df["timestamp"].dt.strftime(
            "%d-%m-%Y %H:%M:%S"
        ),

        "Sensor Node": page_df["device_id"],

        "Suhu Air (°C)": page_df["water_temp"],

        "Ketinggian Air (cm)": page_df["water_level"],

        "pH Air": page_df["water_pH"]

    })

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "Belum ada rekaman pengukuran untuk ditampilkan."
    )


# ==========================================
# EKSPOR CSV
# ==========================================

st.divider()

st.subheader("📥 Ekspor Data")

if not filtered_df.empty:

    export_df = filtered_df.copy()

    export_df["timestamp"] = (
        export_df["timestamp"].dt.strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    )

    export_df = export_df[
        [
            "id",
            "device_id",
            "timestamp",
            "water_temp",
            "water_pH",
            "water_level"
        ]
    ]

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

    st.warning(
        "Tidak ada data untuk diekspor."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Aqua Smart Monitoring System | Riwayat Data | Version 1.0"
)
