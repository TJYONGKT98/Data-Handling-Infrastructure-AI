FROM python:3.11-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
COPY model_bundle/ model_bundle/
ENV MODEL_DIR=/srv/model_bundle PORT=8080 WEB_CONCURRENCY=1
EXPOSE 8080
# WEB_CONCURRENCY = number of worker processes; keep it <= CPU cores
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --workers ${WEB_CONCURRENCY}"]
