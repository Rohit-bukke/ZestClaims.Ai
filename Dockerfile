# ZestClaims AI — Docker Image (Streamlit UI + FastAPI Swagger API)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Ensure data directory and executable entrypoint (normalize CRLF if built from Windows)
RUN mkdir -p /app/data \
    && sed -i 's/\r$//' /app/docker-entrypoint.sh \
    && chmod +x /app/docker-entrypoint.sh

EXPOSE 8501 8000

ENTRYPOINT ["/app/docker-entrypoint.sh"]

# Default to Streamlit UI (override command for FastAPI Swagger UI on port 8000)
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
