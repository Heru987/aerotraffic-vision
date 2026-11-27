FROM python:3.11-slim

WORKDIR /app

# Dependensi sistem untuk OpenCV & konversi video H264
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

ENTRYPOINT ["streamlit", "run", "app_dashboard.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
