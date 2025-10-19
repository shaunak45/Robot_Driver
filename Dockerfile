FROM mcr.microsoft.com/playwright/python:v1.55.0-jammy

WORKDIR /app

RUN apt-get update && \
    apt-get install -y xvfb && \
    rm -rf /var/lib/apt/lists/*

COPY . .

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["sh", "-c", "xvfb-run -a uvicorn app:app --host 0.0.0.0 --port 8000"]
