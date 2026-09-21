FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080 \
    HOST=0.0.0.0 \
    DATA_DIR=/data

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && pip install --no-cache-dir gunicorn

COPY . .

# /data is mounted as a Fly volume — holds .cache, library.db, state.json
RUN mkdir -p /data

EXPOSE 8080

# Single worker so the daemon top-up thread isn't duplicated.
# Threads handle concurrent web requests.
CMD ["gunicorn", "-w", "1", "--threads", "4", "--bind", "0.0.0.0:8080", "--timeout", "120", "app:app"]
