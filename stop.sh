#!/bin/bash
#============================================================
# Sear-Crawl4AI 停止脚本
# 使用方式: chmod +x stop.sh && ./stop.sh
#============================================================

CONTAINER_NAME="sear-crawl4ai"

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

info()  { echo -e "${BLUE}[INFO]${NC}  $1"; }
ok()    { echo -e "${GREEN}[OK]${NC}    $1"; }

echo ""
echo "============================================"
echo "  Sear-Crawl4AI 停止脚本"
echo "============================================"
echo ""

if docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    info "正在停止容器 ${CONTAINER_NAME}..."
    docker stop ${CONTAINER_NAME}
    docker rm ${CONTAINER_NAME}
    ok "容器已停止并移除"
else
    if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
        info "容器已停止，正在移除..."
        docker rm ${CONTAINER_NAME}
        ok "容器已移除"
    else
        ok "容器 ${CONTAINER_NAME} 不存在，无需操作"
    fi
fi

echo ""
echo "  如需重新启动: ./start.sh"
echo ""
