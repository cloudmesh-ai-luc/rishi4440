FROM python:3.12.11-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --uid 10001 investigator \
    && install -d -o investigator /data
COPY investigator ./investigator
USER investigator
CMD ["uvicorn", "investigator.api:app", "--host", "0.0.0.0", "--port", "8000"]
