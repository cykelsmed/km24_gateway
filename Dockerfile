FROM python:3.11-slim

WORKDIR /app

# Install curl for health checks
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Copy and install dependencies
COPY gateway_requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY km24_gateway_improved.py app.py

# Create non-root user for security
RUN useradd -m -u 1000 gateway && chown -R gateway:gateway /app
USER gateway

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV PORT=5001

EXPOSE 5001

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:5001/health || exit 1

# Start with gunicorn for production
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5001", "--timeout", "30", \
     "--access-logfile", "-", "--error-logfile", "-", \
     "app:app"]
