FROM python:3.12-slim

# Paksa locale UTF-8 agar pip tidak gagal decode respons index
ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    PYTHONIOENCODING=utf-8 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

# Gunakan PyPI resmi + no-cache untuk menghindari mirror yang korup
RUN pip install --no-cache-dir --index-url https://pypi.org/simple/ -r requirements.txt

COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
