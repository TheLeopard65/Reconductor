FROM python:3.11-slim

WORKDIR /app

# Install system dependencies and recon tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates wget unzip git && rm -rf /var/lib/apt/lists/*

# Install Go (required for Amass, Subfinder, Assetfinder, dnsx)
ENV GO_VERSION=1.21.0
RUN wget -q https://go.dev/dl/go${GO_VERSION}.linux-amd64.tar.gz && \
    tar -C /usr/local -xzf go${GO_VERSION}.linux-amd64.tar.gz && \
    rm go${GO_VERSION}.linux-amd64.tar.gz
ENV PATH=$PATH:/usr/local/go/bin

# Install Amass
RUN go install -v github.com/owasp-amass/amass/v4/...@master

# Install Subfinder
RUN go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest

# Install Assetfinder
RUN go install -v github.com/tomnomnom/assetfinder@latest

# Install dnsx
RUN go install -v github.com/projectdiscovery/dnsx/cmd/dnsx@latest

# Install dnscan (Python tool)
RUN git clone https://github.com/rbsec/dnscan.git /opt/dnscan && \
    pip install -r /opt/dnscan/requirements.txt
ENV PATH=$PATH:/opt/dnscan

# Copy Go binaries to /usr/local/bin
RUN cp /root/go/bin/* /usr/local/bin/ 2>/dev/null || true

# Copy application files
COPY requirements.txt .
COPY wordlist.txt .
COPY reconductor.py .
COPY modules/ ./modules/

# Create non‑root user
RUN useradd -m -u 1000 -s /bin/bash reconductor
RUN chown -R reconductor:reconductor /app

USER reconductor

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

ENV DEFAULT_WORDLIST=/app/wordlist.txt

ENTRYPOINT ["python", "/app/reconductor.py"]
