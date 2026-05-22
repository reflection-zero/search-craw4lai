# -*- coding: utf-8 -*-
"""
日志模块 - 提供统一的日志记录功能

This module provides unified logging functionality for the entire application.
"""

import logging
import sys
import os
from datetime import datetime
from typing import Optional

# 默认日志格式（包含时间戳）
DEFAULT_LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
DEFAULT_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# 创建日志记录器
logger = logging.getLogger("sear-crawl4ai")

# Markdown 专用文件句柄（绕过 logging 模块，避免大内容写入时阻塞）
_md_file = None
_md_file_path = None


def _open_markdown_file(log_file: str):
    global _md_file, _md_file_path
    if _md_file is None:
        _md_file_path = log_file.replace('.log', '_markdown.log')
        _dir = os.path.dirname(_md_file_path)
        if _dir and not os.path.exists(_dir):
            os.makedirs(_dir)
        _md_file = open(_md_file_path, 'a', encoding='utf-8')


def setup_logger(
    level: str = "INFO",
    log_format: Optional[str] = None,
    log_file: Optional[str] = None
) -> logging.Logger:
    """
    配置并返回应用程序日志记录器

    Args:
        level: 日志级别
        log_format: 日志格式
        log_file: 日志文件路径

    Returns:
        logging.Logger: 配置好的日志记录器
    """
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(numeric_level)
    logger.handlers.clear()

    formatter = logging.Formatter(
        fmt=log_format or DEFAULT_LOG_FORMAT,
        datefmt=DEFAULT_DATE_FORMAT
    )

    # 控制台 handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件 handler
    if log_file:
        _dir = os.path.dirname(log_file)
        if _dir and not os.path.exists(_dir):
            os.makedirs(_dir)
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        # 同时打开 markdown 专用文件
        _open_markdown_file(log_file)

    return logger


def log_markdown(url: str, timestamp: str, content: str):
    """
    将 Markdown 内容直接写入专用文件（绕过 logging 避免大内容阻塞）
    """
    global _md_file
    if _md_file:
        try:
            _md_file.write(f"[CRAWL] 时间={timestamp} | URL={url} | 长度={len(content)}\n")
            _md_file.write("=" * 60 + "\n")
            _md_file.write(content)
            _md_file.write("\n" + "=" * 60 + "\n\n")
            _md_file.flush()
        except Exception:
            pass


# 默认设置
setup_logger()


def debug(msg: str, *args, **kwargs) -> None:
    logger.debug(msg, *args, **kwargs)


def info(msg: str, *args, **kwargs) -> None:
    logger.info(msg, *args, **kwargs)


def warning(msg: str, *args, **kwargs) -> None:
    logger.warning(msg, *args, **kwargs)


def error(msg: str, *args, **kwargs) -> None:
    logger.error(msg, *args, **kwargs)


def critical(msg: str, *args, **kwargs) -> None:
    logger.critical(msg, *args, **kwargs)
