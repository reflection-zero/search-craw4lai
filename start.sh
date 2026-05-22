#!/bin/bash
# Sear-Crawl4AI 启动脚本

# 1. 创建 Docker 网络
docker network create sear-network 2>/dev/null || true

# 2. 将已有的 SearXNG 容器接入网络
docker network connect sear-network searxng-searxng-1 2>/dev/null || true

# 3. 清理旧容器（如果存在）
docker stop sear-crawl4ai 2>/dev/null; docker rm sear-crawl4ai 2>/dev/null

# 4. 启动 Sear-Crawl4AI（配置从 Nacos 拉取，无需挂载本地配置文件）
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
docker run -d \
  --name sear-crawl4ai \
  --network sear-network \
  -p 9000:3000 \
  -v ${SCRIPT_DIR}/logs:/app/logs \
  --restart unless-stopped \
  sear-crawl4ai:latest
