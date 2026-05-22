# -*- coding: utf-8 -*-
"""
爬虫模块 - 提供网页爬取和内容处理功能
"""

import os
import re
import json
import http.client
import codecs
from typing import List, Dict, Any
from datetime import datetime
from urllib.parse import urlparse

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CrawlerRunConfig,
    CacheMode,
)
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai.content_filter_strategy import PruningContentFilter
import markdown
from bs4 import BeautifulSoup
from fastapi import HTTPException

from config import (
    SEARXNG_HOST, SEARXNG_PORT, SEARXNG_BASE_PATH,
    BLOCKED_DOMAINS,
    CONTENT_FILTER_THRESHOLD, WORD_COUNT_THRESHOLD
)
import logger


def _save_crawl_log(url: str, timestamp: str, content: str):
    """保存爬取日志到单独的文件

    文件格式：
    URL: https://xxx.com
    时间: 2026-04-24 12:00:00
    内容:
    <纯文本内容>
    """
    parsed = urlparse(url)
    domain = parsed.netloc.replace(':', '_')
    safe_domain = "".join(c if c.isalnum() else '_' for c in domain)
    safe_ts = timestamp.replace(':', '-').replace(' ', '_')
    filename = f"{safe_domain}_{safe_ts}.txt"

    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    filepath = os.path.join(log_dir, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"URL: {url}\n")
        f.write(f"时间: {timestamp}\n")
        f.write("内容:\n")
        f.write(content)
        f.write("\n")

    logger.info(f"[日志已保存] {filepath}")


def _save_search_log(query: str, search_results: list):
    """保存搜索日志到单独的文件

    文件格式：
    查询: xxx
    时间: 2026-04-24 12:00:00
    结果数量: N
    ---
    标题: xxx
    URL: xxx
    摘要: xxx
    ---
    ...
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    safe_ts = timestamp.replace(':', '-').replace(' ', '_')
    safe_query = "".join(c if c.isalnum() else '_' for c in query[:20])
    filename = f"search_{safe_query}_{safe_ts}.txt"

    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    filepath = os.path.join(log_dir, filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"查询: {query}\n")
        f.write(f"时间: {timestamp}\n")
        f.write(f"结果数量: {len(search_results)}\n")
        for item in search_results:
            f.write("---\n")
            f.write(f"标题: {item[0]}\n")
            f.write(f"URL: {item[1]}\n")
            f.write(f"摘要: {item[2]}\n")

    logger.info(f"[搜索日志已保存] {filepath}")


def _is_blocked_domain(url: str) -> bool:
    """检查URL是否在域名黑名单中"""
    try:
        domain = urlparse(url).netloc.lower()
        for blocked in BLOCKED_DOMAINS:
            if domain == blocked or domain.endswith('.' + blocked):
                return True
    except Exception:
        pass
    return False


class WebCrawler:
    """网页爬虫类，封装了网页爬取和内容处理的功能"""

    def __init__(self):
        self.crawler = None
        logger.info("初始化WebCrawler实例")

    async def initialize(self) -> None:
        browser_config = BrowserConfig(headless=True, verbose=True)
        self.crawler = await AsyncWebCrawler(config=browser_config).__aenter__()
        logger.info("AsyncWebCrawler初始化完成")

    async def close(self) -> None:
        if self.crawler:
            await self.crawler.__aexit__(None, None, None)
            logger.info("AsyncWebCrawler已关闭")

    @staticmethod
    def markdown_to_text_regex(markdown_str: str) -> str:
        text = re.sub(r'#+\s*', '', markdown_str)
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
        text = re.sub(r'(\*\*|__)(.*?)\1', r'\2', text)
        text = re.sub(r'(\*|_)(.*?)\1', r'\2', text)
        text = re.sub(r'^[\*\-\+]\s*', '', text, flags=re.MULTILINE)
        text = re.sub(r'`{3}.*?`{3}', '', text, flags=re.DOTALL)
        text = re.sub(r'`(.*?)`', r'\1', text)
        text = re.sub(r'^>\s*', '', text, flags=re.MULTILINE)
        return text.strip()

    @staticmethod
    def markdown_to_text(markdown_str: str) -> str:
        html = markdown.markdown(markdown_str, extensions=['fenced_code'])
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(separator="\n")
        cleaned_text = "\n".join([line.strip() for line in text.split("\n") if line.strip()])
        return cleaned_text

    @staticmethod
    def make_searxng_request(query: str, limit: int = 10) -> dict:
        try:
            conn = http.client.HTTPConnection(SEARXNG_HOST, SEARXNG_PORT)
            dataList = []
            boundary = 'wL36Yn8afVp8Ag7AmP8qZ0SA4n1v9T'

            form_data = {
                'q': query,
                'format': 'json',
                'language': 'zh',
                'time_range': 'week',
                'safesearch': '2',
                'pageno': '1',
                'category_general': '1'
            }

            for key, value in form_data.items():
                dataList.append(codecs.encode('--' + boundary))
                dataList.append(codecs.encode(f'Content-Disposition: form-data; name={key};'))
                dataList.append(codecs.encode('Content-Type: {}'.format('text/plain')))
                dataList.append(codecs.encode(''))
                dataList.append(codecs.encode(str(value)))

            dataList.append(codecs.encode('--' + boundary + '--'))
            dataList.append(codecs.encode(''))
            body = b'\r\n'.join(dataList)

            headers = {
                'User-Agent': 'Sear-Crawl4AI/1.0.0',
                'Accept': '*/*',
                'Host': f'{SEARXNG_HOST}:{SEARXNG_PORT}',
                'Connection': 'keep-alive',
                'Content-Type': f'multipart/form-data; boundary={boundary}'
            }

            logger.info(f"向SearXNG发送搜索请求: {query}")
            conn.request("POST", SEARXNG_BASE_PATH, body, headers)
            res = conn.getresponse()
            data = res.read()
            return json.loads(data.decode("utf-8"))
        except Exception as e:
            logger.error(f"SearXNG请求失败: {str(e)}")
            raise Exception(f"搜索请求失败: {str(e)}")

    async def web_search(self, query: str, limit: int = 10) -> Dict[str, Any]:
        """一体化搜索+爬取：搜索关键词 → 自动爬取 → 返回合并的结果列表"""
        try:
            # 1. 调用 SearXNG 搜索
            logger.info(f"[web_search] 开始搜索: {query}")
            response = self.make_searxng_request(query=query, limit=limit)

            results = response.get("results", [])
            if not results:
                logger.warning("[web_search] 未找到搜索结果")
                raise HTTPException(status_code=404, detail="未找到搜索结果")

            # 2. 提取搜索结果列表，过滤黑名单域名
            search_items = []
            crawl_urls = []
            blocked_count = 0
            for result in results[:limit]:
                title = result.get("title", "")
                url = result.get("url", "")
                summary = result.get("content", "")
                if url:
                    search_items.append({"title": title, "url": url, "summary": summary})
                    if _is_blocked_domain(url):
                        blocked_count += 1
                    else:
                        crawl_urls.append(url)

            if not search_items:
                raise HTTPException(status_code=404, detail="未找到有效的URL")

            if blocked_count > 0:
                logger.info(f"[web_search] 已过滤 {blocked_count} 个黑名单域名")

            logger.info(f"[web_search] 搜索到 {len(search_items)} 条结果，待爬取 {len(crawl_urls)} 个URL")

            # 3. 保存搜索日志（兼容日志格式）
            _save_search_log(query, [[item["title"], item["url"], item["summary"]] for item in search_items])

            # 4. 自动爬取非黑名单的 URL
            if crawl_urls:
                crawl_response = await self.crawl_urls(crawl_urls)
            else:
                crawl_response = {"results": [], "success_count": 0, "failed_urls": []}

            # 5. 按URL匹配合并：将爬取内容填入对应搜索结果
            crawl_map = {}
            for cr in crawl_response.get("results", []):
                crawl_map[cr["url"]] = cr["content"]

            merged_results = []
            for item in search_items:
                merged_results.append({
                    "title": item["title"],
                    "url": item["url"],
                    "summary": item["summary"],
                    "content": crawl_map.get(item["url"], "")
                })

            return {
                "results": merged_results,
                "success_count": crawl_response.get("success_count", 0),
                "failed_urls": crawl_response.get("failed_urls", [])
            }
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"[web_search] 搜索爬取过程发生异常: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))

    async def crawl_urls(self, urls: List[str]) -> Dict[str, Any]:
        """爬取多个URL的网页内容"""
        try:
            # 过滤黑名单域名
            blocked = [u for u in urls if _is_blocked_domain(u)]
            urls = [u for u in urls if not _is_blocked_domain(u)]
            if blocked:
                logger.info(f"已过滤 {len(blocked)} 个黑名单域名URL")

            if not urls:
                raise HTTPException(status_code=400, detail="所有URL均在黑名单中，无法爬取")

            if not self.crawler:
                logger.warning("爬虫未初始化，正在自动初始化")
                await self.initialize()

            md_generator = DefaultMarkdownGenerator(
                content_filter=PruningContentFilter(threshold=CONTENT_FILTER_THRESHOLD),
                options={
                    "ignore_links": True,
                    "ignore_images": True,
                    "escape_html": False,
                }
            )

            run_config = CrawlerRunConfig(
                word_count_threshold=WORD_COUNT_THRESHOLD,
                exclude_external_links=True,
                remove_overlay_elements=True,
                excluded_tags=['img', 'header', 'footer', 'iframe', 'nav'],
                process_iframes=True,
                markdown_generator=md_generator,
                cache_mode=CacheMode.BYPASS
            )

            logger.info(f"开始爬取URLs: {', '.join(urls)}")
            results = await self.crawler.arun_many(urls=urls, config=run_config)

            crawl_results = []
            failed_urls = []
            retry_urls = []

            # 第一次爬取处理
            for i, result in enumerate(results):
                try:
                    if result is None:
                        retry_urls.append(urls[i])
                        continue

                    if not hasattr(result, 'success') or not result.success:
                        retry_urls.append(urls[i])
                        continue

                    if not hasattr(result, 'markdown') or not hasattr(result.markdown, 'fit_markdown'):
                        retry_urls.append(urls[i])
                        continue

                    # 每个 URL 单独返回内容
                    crawl_results.append({
                        "url": urls[i],
                        "content": result.markdown.fit_markdown
                    })

                    # 保存日志文件（纯文本）
                    crawl_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    plain_text = self.markdown_to_text_regex(self.markdown_to_text(result.markdown.fit_markdown))
                    _save_crawl_log(urls[i], crawl_time, plain_text)

                except Exception as e:
                    retry_urls.append(urls[i])
                    logger.warning(f"URL第一次爬取失败: {urls[i]}, 错误: {str(e)}")

            # 重试失败的 URL
            if retry_urls:
                logger.info(f"重试失败的URLs: {', '.join(retry_urls)}")
                retry_results = await self.crawler.arun_many(urls=retry_urls, config=run_config)

                for i, result in enumerate(retry_results):
                    try:
                        if result is None or not hasattr(result, 'success') or not result.success:
                            failed_urls.append(retry_urls[i])
                            continue

                        if not hasattr(result, 'markdown') or not hasattr(result.markdown, 'fit_markdown'):
                            failed_urls.append(retry_urls[i])
                            continue

                        crawl_results.append({
                            "url": retry_urls[i],
                            "content": result.markdown.fit_markdown
                        })

                        # 保存日志文件（纯文本）
                        crawl_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        plain_text = self.markdown_to_text_regex(self.markdown_to_text(result.markdown.fit_markdown))
                        _save_crawl_log(retry_urls[i], crawl_time, plain_text)

                    except Exception as e:
                        failed_urls.append(retry_urls[i])
                        logger.error(f"URL第二次爬取失败: {retry_urls[i]}, 错误: {str(e)}")

            if not crawl_results:
                logger.error("所有URL爬取均失败")
                raise HTTPException(status_code=500, detail="所有URL爬取均失败")

            response = {
                "results": crawl_results,
                "success_count": len(crawl_results),
                "failed_urls": failed_urls
            }

            logger.info(f"爬取完成，成功: {len(crawl_results)}，失败: {len(failed_urls)}")
            return response
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"爬取过程发生异常: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
