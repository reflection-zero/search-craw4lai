# -*- coding: utf-8 -*-
"""
Sear-Crawl4AI - 一个基于SearXNG和Crawl4AI的开源搜索和爬取工具

Sear-Crawl4AI is an open-source alternative to Tavily, providing search and crawling
capabilities using SearXNG as the search engine and Crawl4AI for web crawling.

"""

import sys
import platform
import os

# 修复 Windows 下 Rich/crawl4ai 的 GBK 编码崩溃问题
if platform.system() == "Windows":
    import ctypes

    ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    ctypes.windll.kernel32.SetConsoleCP(65001)
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import subprocess
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from bs4 import BeautifulSoup

# 导入自定义模块
from config import API_HOST, API_PORT, DEFAULT_SEARCH_LIMIT
from crawler import WebCrawler
import logger
import searxng_client

# 初始化FastAPI应用
app = FastAPI(
    title="Sear-Crawl4AI API",
    description="一个基于SearXNG和Crawl4AI的开源搜索和爬取工具，可作为Tavily的开源替代品",
    version="1.0.0"
)

# 全局爬虫实例
crawler = None


# 请求模型定义
class SearchRequest(BaseModel):
    """搜索请求模型

    Attributes:
        query: 搜索查询字符串
        limit: 返回结果数量限制，默认为10
    """
    query: str
    limit: int = DEFAULT_SEARCH_LIMIT


class CrawlRequest(BaseModel):
    """
    爬取请求模型

    Attributes:
        urls: 要爬取的URL列表
    """
    urls: list[str]


@app.on_event("startup")
async def startup_event():
    """
    应用程序启动事件处理函数

    在FastAPI应用启动时执行，负责初始化爬虫和安装必要的浏览器
    """
    global crawler

    # 日志文件路径（通过环境变量 LOG_FILE 指定，默认为 logs/app.log）
    log_file = os.getenv("LOG_FILE", "")

    # 配置日志级别（支持同时输出到控制台和文件）
    logger.setup_logger("INFO", log_file=log_file if log_file else None)
    logger.info("Sear-Crawl4AI 服务启动中...")

    # 检查并安装浏览器
    logger.info("检查 Playwright 浏览器...")
    try:
        # 尝试安装浏览器
        subprocess.run([sys.executable, "-m", "playwright",
                        "install", "chromium"], check=True)
        logger.info("Playwright 浏览器安装成功或已存在")
    except subprocess.CalledProcessError as e:
        logger.error(f"浏览器安装失败: {e}")
        raise

    # 初始化爬虫
    crawler = WebCrawler()
    await crawler.initialize()
    logger.info("爬虫初始化完成")

    # 输出配置信息
    logger.info(f"API服务运行在: http://{API_HOST}:{API_PORT}")
    logger.info("Sear-Crawl4AI 服务启动完成")


@app.on_event("shutdown")
async def shutdown_event():
    """
    应用程序关闭事件处理函数

    在FastAPI应用关闭时执行，负责释放爬虫资源
    """
    global crawler
    if crawler:
        await crawler.close()
        logger.info("爬虫资源已释放")
    logger.info("Sear-Crawl4AI 服务已关闭")


@app.post("/crawl")
async def crawl(request: CrawlRequest):
    """
    爬取多个URL并处理内容的API端点函数

    Args:
        request: 包含URLs的爬取请求

    Returns:
        Dict: 包含每个URL的爬取内容、成功数量和失败URL的字典
    """
    global crawler
    return await crawler.crawl_urls(request.urls)


@app.post("/web_search")
async def web_search(request: SearchRequest):
    """
    一体化搜索+爬取API端点

    输入关键词，自动完成搜索+爬取全流程：
    1. 调用SearXNG搜索获取结果列表
    2. 自动爬取搜索到的URL
    3. 返回搜索结果和爬取内容

    Args:
        request: 搜索请求对象，包含查询字符串和配置参数

    Returns:
        Dict: 包含 search_results、crawl_results、success_count、failed_urls
    """
    global crawler
    return await crawler.web_search(
        query=request.query,
        limit=request.limit
    )


@app.post("/search")
async def search(request: SearchRequest):
    """
    搜索API端点

    接收搜索请求，调用SearXNG搜索引擎获取结果，返回搜索结果列表

    Args:
        request: 搜索请求对象，包含查询字符串和配置参数

    Returns:
        Dict: 包含 search_results（[[标题,URL,摘要],...]）

    Raises:
        HTTPException: 当搜索过程中发生错误时抛出异常
    """
    try:
        logger.info(f"开始搜索: {request.query}")

        # 调用SearXNG搜索引擎
        response = WebCrawler.make_searxng_request(
            query=request.query,
            limit=request.limit
        )

        # 检查搜索结果
        results = response.get("results", [])
        if not results:
            logger.warning("未找到搜索结果")
            raise HTTPException(status_code=404, detail="未找到搜索结果")

        # 构建 results 列表：[{title, url, summary}, ...]
        search_results = []
        for result in results[:request.limit]:
            title = result.get("title", "")
            url = result.get("url", "")
            summary = result.get("content", "")
            if url:
                search_results.append({"title": title, "url": url, "summary": summary})

        if not search_results:
            logger.warning("未找到有效的URL")
            raise HTTPException(status_code=404, detail="未找到有效的URL")

        logger.info(f"搜索到 {len(search_results)} 条结果")

        # 保存搜索日志（兼容日志格式）
        from crawler import _save_search_log
        _save_search_log(request.query, [[r["title"], r["url"], r["summary"]] for r in search_results])

        return {"results": search_results}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"搜索过程发生异常: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    # 程序入口点
    logger.info("通过命令行启动Sear-Crawl4AI服务")
    import uvicorn

    uvicorn.run(app, host=API_HOST, port=API_PORT)
