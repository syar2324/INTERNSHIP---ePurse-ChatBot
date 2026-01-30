# ePurse Offline Banking Bot - Docker Image
# Includes Ollama + Python + All Dependencies

FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama
RUN curl -fsSL https://ollama.ai/install.sh | sh

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements_full.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements_full.txt

# Copy application files
COPY . .

# Download Ollama model (llama3)
RUN ollama serve & \
    sleep 10 && \
    ollama pull llama3 && \
    pkill ollama

# Expose ports
EXPOSE 8000 11434

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
    CMD curl -f http://localhost:8000/health || exit 1

# Start script
COPY docker-entrypoint.sh /
RUN chmod +x /docker-entrypoint.sh

ENTRYPOINT ["/docker-entrypoint.sh"]
