# Dockerfile
FROM python:3.10-slim

# System deps (for building some wheels; git is handy too)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

# Upgrade pip
RUN python -m pip install --upgrade pip

# --- GPU: install PyTorch CUDA 12.1 wheel FIRST ---
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cu121 \
    "torch==2.5.1+cu121"

# Core deps (you can trim this if you use pyproject only)
RUN pip install --no-cache-dir \
    fastapi uvicorn "sqlalchemy>=2" redis "pydantic>=2" "pydantic-settings>=2" transformers

# App deps via requirements.txt if present
RUN if [ -f requirements.txt ]; then pip install --no-cache-dir -r requirements.txt; fi

# Logging dir
ENV LOG_DIR=/codebase LOG_FILE=fastapi_app.log
RUN mkdir -p /codebase

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
