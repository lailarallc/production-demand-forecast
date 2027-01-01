FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Non-root user for least-privilege execution
RUN mkdir -p /cache && \
    chmod 700 /cache && \
    useradd -r -u 1001 -s /bin/false appuser && \
    chown -R appuser /app /cache

USER appuser

ENV PYTHONUNBUFFERED=1

CMD ["gunicorn", "--bind", "0.0.0.0:8050", "--workers", "2", "--timeout", "120", "app.run:server"]
