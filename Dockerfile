FROM python:3.12-slim

# 安装 Playwright/Chromium 所需的系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libnss3 \
    libnspr4 \
    libdbus-1-3 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxcb1 \
    libxkbcommon0 \
    libx11-6 \
    libxcomposite1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libatspi2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 先装依赖（利用 Docker 缓存）
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 预装 Playwright Chromium 浏览器（打进镜像）
RUN python -m playwright install chromium && \
    python -m playwright install-deps chromium 2>/dev/null || true

# 复制项目代码
COPY config.py crawler.py logger.py main.py searxng_client.py nacos_client.py ./

# 默认环境变量（Docker 内用 0.0.0.0 监听）
ENV API_HOST=0.0.0.0
ENV API_PORT=3000
ENV LOG_FILE=/app/logs/app.log

EXPOSE 3000

# 预创建日志目录
RUN mkdir -p /app/logs

CMD ["python", "main.py"]
