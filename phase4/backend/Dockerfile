# T010: Multi-stage build for FastAPI backend (Python 3.11 Alpine)

# Stage 1: Builder - compile dependencies
FROM python:3.11-alpine AS builder

RUN apk add --no-cache postgresql-dev gcc musl-dev

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime - minimal production image
FROM python:3.11-alpine AS runtime

RUN apk add --no-cache libpq

# Create non-root user first
RUN adduser -D -u 1000 appuser

# Copy installed packages from builder to appuser's home (--chown avoids extra layer)
COPY --from=builder --chown=appuser:appuser /root/.local /home/appuser/.local
ENV PATH=/home/appuser/.local/bin:$PATH

WORKDIR /app

# Copy application code
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini .

USER appuser

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
