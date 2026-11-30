FROM python:3.12-slim

WORKDIR /app

# Install system dependencies needed for building Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip to avoid warnings
RUN pip install --upgrade pip

# Copy application files
COPY .container/app.py        /app/app.py
COPY .container/supervisor.py /app/supervisor.py
COPY .container/aklt_gap.py   /app/aklt_gap.py
COPY .container/format.py     /app/format.py
COPY .container/phi-mod-mean.xml /app/phi-mod-mean.xml
COPY .container/README.md     /app/README.md

# Create the sovereign user and directories
RUN groupadd -r -g 10001 sovereign \
 && useradd  -r -u 10001 -g sovereign -d /app -s /usr/sbin/nologin sovereign \
 && mkdir -p /var/lib/sovereign \
 && chown -R sovereign:sovereign /app /var/lib/sovereign

USER sovereign

# Environment variables (PORT updated to 6680)
ENV HOST=0.0.0.0 \
    PORT=6680 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    STATE_DIR=/var/lib/sovereign

# Expose the WebSocket port
EXPOSE 6680

# The entrypoint uses supervisor.py to launch app.py
ENTRYPOINT ["python3", "/app/supervisor.py", "python3", "/app/app.py"]
