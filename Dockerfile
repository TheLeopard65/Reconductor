FROM python:3.11-slim

WORKDIR /app

# Copy Important Files
COPY requirements.txt .
COPY wordlist.txt .
COPY reconductor.py .
COPY modules/ ./modules/

# Create non‑root user for usage
RUN useradd -m -u 1000 -s /bin/bash reconductor
RUN chown -R reconductor:reconductor /app

# Install the runtime dependencies
RUN apt-get update
RUN apt-get install -y --no-install-recommends ca-certificates
RUN rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt

# Create a dedicated user
USER reconductor

# Specifing the default wordlist
ENV DEFAULT_WORDLIST=/app/wordlist.txt

# Set up an Entry Point Command
ENTRYPOINT ["python", "/app/reconductor.py"]
