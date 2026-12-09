FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY python/ python/
CMD ["python", "python/plaid_bq_sync.py"]
