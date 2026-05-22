# -*- coding: utf-8 -*-
"""
配置模块 - 负责从 Nacos 配置中心加载配置

加载优先级：Nacos 配置中心 > 代码默认值
"""

import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 从 Nacos 加载配置
from nacos_client import fetch_config_from_nacos
_nacos_config = fetch_config_from_nacos()

if _nacos_config:
    logger.info("使用 Nacos 配置中心的配置")
else:
    logger.info("Nacos 配置为空，使用代码默认值")


def _get(key: str, default: str = "") -> str:
    """获取配置值，优先 Nacos，其次代码默认值"""
    return _nacos_config.get(key, default)


# SearXNG 配置
SEARXNG_HOST = _get("SEARXNG_HOST", "localhost")
SEARXNG_PORT = int(_get("SEARXNG_PORT", "8080"))
SEARXNG_BASE_PATH = _get("SEARXNG_BASE_PATH", "/search")
SEARXNG_API_BASE = f"http://{SEARXNG_HOST}:{SEARXNG_PORT}{SEARXNG_BASE_PATH}"

# API 服务配置
API_HOST = _get("API_HOST", "127.0.0.1")
API_PORT = int(_get("API_PORT", "3000"))

# 爬虫配置
DEFAULT_SEARCH_LIMIT = int(_get("DEFAULT_SEARCH_LIMIT", "10"))
CONTENT_FILTER_THRESHOLD = float(_get("CONTENT_FILTER_THRESHOLD", "0.6"))
WORD_COUNT_THRESHOLD = int(_get("WORD_COUNT_THRESHOLD", "10"))

# 爬取域名黑名单（逗号分隔，匹配域名后缀）
BLOCKED_DOMAINS = [
    d.strip() for d in _get(
        "BLOCKED_DOMAINS",
        "1688.com,taobao.com,tmall.com,jd.com,douyin.com"
    ).split(",") if d.strip()
]

# 导出配置信息函数
def get_config_info():
    """返回当前配置信息的字典

    Returns:
        dict: 包含所有配置参数的字典
    """
    return {
        "searxng": {
            "host": SEARXNG_HOST,
            "port": SEARXNG_PORT,
            "base_path": SEARXNG_BASE_PATH,
            "api_base": SEARXNG_API_BASE
        },
        "api": {
            "host": API_HOST,
            "port": API_PORT
        },
        "crawler": {
            "default_search_limit": DEFAULT_SEARCH_LIMIT,
            "content_filter_threshold": CONTENT_FILTER_THRESHOLD,
            "word_count_threshold": WORD_COUNT_THRESHOLD,
            "blocked_domains": BLOCKED_DOMAINS
        }
    }
