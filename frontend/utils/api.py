import streamlit as st
import requests
import os
from datetime import datetime
from zoneinfo import ZoneInfo


# ==========================================
# API CONFIGURATION
# ==========================================

# 1. Coba baca dari Environment Variable (untuk Docker)
API_URL = os.getenv("API_URL", "")

# 2. Kalau kosong, coba baca dari Streamlit secrets (untuk lokal)
if not API_URL:
    try:
        API_URL = st.secrets.get("API_URL", "")
    except Exception:
        API_URL = ""

# Bersihkan trailing slash
if API_URL:
    API_URL = API_URL.rstrip("/")


# ==========================================
# REST API GET
# ==========================================

def api_get(endpoint, params=None):
    """
    Mengambil data dari backend FastAPI.

    Return:
        (data, error)
    """

    if not API_URL:
        return None, "API_URL belum dikonfigurasi (env atau secrets.toml)."

    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            params=params,
            timeout=10
        )

        if response.status_code == 404:
            return None, "Data belum tersedia (404)."

        response.raise_for_status()

        try:
            return response.json(), None

        except ValueError:
            return None, "Respons backend bukan JSON yang valid."

    except requests.exceptions.Timeout:
        return None, "Koneksi ke backend timeout."

    except requests.exceptions.ConnectionError:
        return None, "Backend tidak dapat dihubungi."

    except requests.exceptions.HTTPError as e:
        return None, f"HTTP error: {e}"

    except requests.exceptions.RequestException as e:
        return None, f"Terjadi kesalahan koneksi: {e}"

    except Exception as e:
        return None, f"Terjadi kesalahan tidak terduga: {e}"


# ==========================================
# UTC TO WIB
# ==========================================

def utc_to_wib(timestamp):
    """
    Mengubah ISO 8601 UTC menjadi datetime WIB.
    """

    if not timestamp:
        return None

    try:
        dt = datetime.fromisoformat(
            str(timestamp).replace("Z", "+00:00")
        )

        if dt.tzinfo is None:
            return None

        return dt.astimezone(
            ZoneInfo("Asia/Jakarta")
        )

    except (ValueError, TypeError, OverflowError):
        return None


# ==========================================
# FORMAT TIMESTAMP WIB
# ==========================================

def format_wib(
    timestamp,
    fmt="%d-%m-%Y %H:%M:%S"
):
    dt = utc_to_wib(timestamp)

    if dt is None:
        return "-"

    return dt.strftime(fmt)
