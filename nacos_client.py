# -*- coding: utf-8 -*-
"""
Nacos 配置中心客户端模块

启动时从 Nacos 拉取配置，解析为字典供 config.py 使用。
若 Nacos 不可达则返回空字典，由 config.py 降级使用本地环境变量。
"""

import os
import logging

logger = logging.getLogger(__name__)

# Nacos 连接参数（通过环境变量或 .env 传入，这些是"引导配置"）
NACOS_SERVER_ADDR = os.getenv("NACOS_SERVER_ADDR", "your-nacos-server:8848")
NACOS_NAMESPACE = os.getenv("NACOS_NAMESPACE", "your-namespace")
NACOS_GROUP = os.getenv("NACOS_GROUP", "dev")
NACOS_DATA_ID = os.getenv("NACOS_DATA_ID", "web-search-service.properties")
NACOS_USERNAME = os.getenv("NACOS_USERNAME", "your-username")
NACOS_PASSWORD = os.getenv("NACOS_PASSWORD", "your-password")


def _parse_properties(content: str) -> dict:
    """解析 properties 格式的配置内容为字典"""
    config = {}
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' in line:
            key, value = line.split('=', 1)
            config[key.strip()] = value.strip()
    return config


def fetch_config_from_nacos() -> dict:
    """从 Nacos 拉取配置，返回配置字典。失败返回空字典。"""
    try:
        import nacos
    except ImportError:
        logger.warning("[Nacos] nacos-sdk-python 未安装，跳过 Nacos 配置加载")
        return {}

    try:
        # 取第一个可用的 server 地址
        server_addr = NACOS_SERVER_ADDR.split(",")[0].strip()

        client = nacos.NacosClient(
            server_addresses=server_addr,
            namespace=NACOS_NAMESPACE,
            username=NACOS_USERNAME,
            password=NACOS_PASSWORD
        )

        content = client.get_config(
            data_id=NACOS_DATA_ID,
            group=NACOS_GROUP
        )

        if content:
            config = _parse_properties(content)
            logger.info(f"[Nacos] 成功从 Nacos 加载配置，共 {len(config)} 项")
            return config
        else:
            logger.warning("[Nacos] 配置内容为空")
            return {}

    except Exception as e:
        logger.warning(f"[Nacos] 连接失败，将使用本地配置: {str(e)}")
        return {}
