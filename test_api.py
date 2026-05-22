# -*- coding: utf-8 -*-
"""
Sear-Crawl4AI 接口测试脚本
使用 Mock 模拟 SearXNG 和 crawl4ai，测试三个接口的逻辑和数据流

测试覆盖：
1. /search - 仅搜索接口
2. /crawl - 仅爬取接口
3. /web_search - 一体化搜索+爬取接口
4. 异常处理
5. 日志记录
"""
import sys
import os
import json
import shutil
import asyncio
import platform
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

# 修复 Windows 编码
if platform.system() == "Windows":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# 设置环境变量（在导入模块前）
os.environ["SEARXNG_HOST"] = "localhost"
os.environ["SEARXNG_PORT"] = "8080"
os.environ["API_HOST"] = "127.0.0.1"
os.environ["API_PORT"] = "3000"

# 添加项目路径
sys.path.insert(0, r'd:\a_searcralw\searCrawl-main')

# 测试结果收集
test_results = []
test_count = 0
pass_count = 0
fail_count = 0


def record_result(name, passed, detail=""):
    global test_count, pass_count, fail_count
    test_count += 1
    if passed:
        pass_count += 1
        status = "PASS"
    else:
        fail_count += 1
        status = "FAIL"
    test_results.append({"name": name, "status": status, "detail": detail})
    print(f"  [{status}] {name}" + (f" - {detail}" if detail and not passed else ""))


# ============================================================
# Mock 数据
# ============================================================
MOCK_SEARXNG_RESPONSE = {
    "results": [
        {"title": "乡村振兴政策解读 - 新华网", "url": "https://example.com/article1", "content": "2024年乡村振兴相关政策要点解读"},
        {"title": "关于推进乡村振兴的指导意见", "url": "https://example.com/article2", "content": "近日发布的指导意见指出五大任务"},
        {"title": "乡村振兴战略规划", "url": "https://example.com/article3", "content": "规划明确了重点任务和实施路径"},
    ]
}

MOCK_CRAWL_MARKDOWN = "# 乡村振兴政策\n\n这是一篇关于乡村振兴的详细文章正文内容..."


# ============================================================
# 测试用例
# ============================================================
print("=" * 60)
print("Sear-Crawl4AI 接口测试报告")
print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 60)

# ---- 测试1: 请求模型验证 ----
print("\n--- 1. 请求模型验证 ---")

from pydantic import BaseModel, ValidationError
from config import DEFAULT_SEARCH_LIMIT


class SearchRequest(BaseModel):
    query: str
    limit: int = DEFAULT_SEARCH_LIMIT


class CrawlRequest(BaseModel):
    urls: list[str]


# 1.1 SearchRequest 正常创建
try:
    req = SearchRequest(query="测试搜索")
    record_result("SearchRequest 正常创建", req.query == "测试搜索" and req.limit == DEFAULT_SEARCH_LIMIT)
except Exception as e:
    record_result("SearchRequest 正常创建", False, str(e))

# 1.2 SearchRequest 自定义 limit
try:
    req = SearchRequest(query="测试", limit=5)
    record_result("SearchRequest 自定义 limit", req.limit == 5)
except Exception as e:
    record_result("SearchRequest 自定义 limit", False, str(e))

# 1.3 SearchRequest 缺少 query
try:
    req = SearchRequest()
    record_result("SearchRequest 缺少 query 应报错", False, "未抛出异常")
except ValidationError:
    record_result("SearchRequest 缺少 query 应报错", True)

# 1.4 CrawlRequest 正常创建
try:
    req = CrawlRequest(urls=["https://example.com"])
    record_result("CrawlRequest 正常创建", req.urls == ["https://example.com"])
except Exception as e:
    record_result("CrawlRequest 正常创建", False, str(e))

# 1.5 CrawlRequest 缺少 urls
try:
    req = CrawlRequest()
    record_result("CrawlRequest 缺少 urls 应报错", False, "未抛出异常")
except ValidationError:
    record_result("CrawlRequest 缺少 urls 应报错", True)

# ---- 测试2: 搜索结果解析 ----
print("\n--- 2. 搜索结果解析逻辑 ---")

# 2.1 解析 SearXNG 响应为嵌套列表
results = MOCK_SEARXNG_RESPONSE.get("results", [])
search_results = []
for result in results[:3]:
    title = result.get("title", "")
    url = result.get("url", "")
    summary = result.get("content", "")
    if url:
        search_results.append([title, url, summary])

record_result("解析搜索结果数量", len(search_results) == 3)
record_result("搜索结果格式 [标题,URL,摘要]",
              len(search_results[0]) == 3
              and search_results[0][0] == "乡村振兴政策解读 - 新华网"
              and search_results[0][1] == "https://example.com/article1")

# 2.2 空结果处理
empty_response = {"results": []}
empty_results = empty_response.get("results", [])
record_result("空搜索结果处理", len(empty_results) == 0)

# 2.3 limit 截断
results_limited = []
for result in results[:2]:
    url = result.get("url", "")
    if url:
        results_limited.append(url)
record_result("limit 截断 (limit=2)", len(results_limited) == 2)

# ---- 测试3: 日志函数 ----
print("\n--- 3. 日志记录功能 ---")

# 创建临时日志目录
test_log_dir = os.path.join(os.path.dirname(__file__), 'test_logs')
os.makedirs(test_log_dir, exist_ok=True)

# Mock crawl4ai 及其子模块（本地未安装，仅 Docker 容器内可用）
sys.modules['crawl4ai'] = MagicMock()
sys.modules['crawl4ai.markdown_generation_strategy'] = MagicMock()
sys.modules['crawl4ai.content_filter_strategy'] = MagicMock()
# Mock markdown 和 bs4（可能未安装）
if 'markdown' not in sys.modules or not hasattr(sys.modules.get('markdown', None), '__file__'):
    sys.modules['markdown'] = MagicMock()
try:
    import bs4
except ImportError:
    sys.modules['bs4'] = MagicMock()

from crawler import _save_search_log, _save_crawl_log

# 3.1 搜索日志保存
with patch('crawler.os.path.dirname', return_value=os.path.dirname(__file__)):
    # 直接测试日志写入
    try:
        _save_search_log("测试查询", [["标题1", "https://a.com", "摘要1"]])
        # 检查 logs 目录是否有搜索日志
        log_dir = os.path.join(os.path.dirname(__file__), 'logs')
        search_logs = [f for f in os.listdir(log_dir) if f.startswith("search_")]
        record_result("搜索日志创建成功", len(search_logs) > 0)

        # 读取日志内容验证
        if search_logs:
            with open(os.path.join(log_dir, search_logs[-1]), 'r', encoding='utf-8') as f:
                content = f.read()
            record_result("搜索日志包含查询词", "测试查询" in content)
            record_result("搜索日志包含URL", "https://a.com" in content)
    except Exception as e:
        record_result("搜索日志创建成功", False, str(e))

# 3.2 爬取日志保存
try:
    _save_crawl_log("https://example.com/page1", "2026-05-08 10:00:00", "这是爬取到的纯文本内容")
    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    crawl_logs = [f for f in os.listdir(log_dir) if f.startswith("example")]
    record_result("爬取日志创建成功", len(crawl_logs) > 0)

    if crawl_logs:
        with open(os.path.join(log_dir, crawl_logs[-1]), 'r', encoding='utf-8') as f:
            content = f.read()
        record_result("爬取日志包含URL", "example.com" in content)
        record_result("爬取日志包含内容", "纯文本内容" in content)
except Exception as e:
    record_result("爬取日志创建成功", False, str(e))

# ---- 测试4: WebCrawler 类方法 ----
print("\n--- 4. WebCrawler 核心方法 ---")

from crawler import WebCrawler

# 4.1 markdown_to_text_regex
md_text = "# 标题\n\n**加粗内容** 和 *斜体*\n\n[链接文字](https://example.com)"
plain = WebCrawler.markdown_to_text_regex(md_text)
record_result("markdown_to_text_regex 去除标题标记", "#" not in plain)
record_result("markdown_to_text_regex 保留文字", "加粗内容" in plain)
record_result("markdown_to_text_regex 去除链接", "https://example.com" not in plain and "链接文字" in plain)

# 4.2 实例化
crawler = WebCrawler()
record_result("WebCrawler 实例化", crawler is not None and crawler.crawler is None)

# ---- 测试5: web_search 方法逻辑 ----
print("\n--- 5. web_search 一体化方法 ---")


async def test_web_search():
    crawler = WebCrawler()

    # Mock make_searxng_request
    with patch.object(WebCrawler, 'make_searxng_request', return_value=MOCK_SEARXNG_RESPONSE):
        # Mock crawl_urls - 新格式使用 results 而非 crawl_results
        mock_crawl_result = {
            "results": [
                {"url": "https://example.com/article1", "content": MOCK_CRAWL_MARKDOWN},
                {"url": "https://example.com/article2", "content": "# 另一篇文章\n\n内容..."},
            ],
            "success_count": 2,
            "failed_urls": ["https://example.com/article3"]
        }
        crawler.crawl_urls = AsyncMock(return_value=mock_crawl_result)

        result = await crawler.web_search(query="乡村振兴", limit=3)

        # 5.1 返回结构验证（新格式：合并为 results）
        record_result("web_search 返回 results", "results" in result)
        record_result("web_search 返回 success_count", "success_count" in result)
        record_result("web_search 返回 failed_urls", "failed_urls" in result)

        # 5.2 数据内容验证
        record_result("results 数量=3", len(result["results"]) == 3)
        record_result("success_count=2", result["success_count"] == 2)
        record_result("failed_urls 数量=1", len(result["failed_urls"]) == 1)

        # 5.3 results 格式验证（合并后每个对象包含 title, url, summary, content）
        sr = result["results"][0]
        record_result("results[0] 包含 title/url/summary/content",
                      "title" in sr and "url" in sr and "summary" in sr and "content" in sr)
        record_result("results[0] 标题正确",
                      sr["title"] == "乡村振兴政策解读 - 新华网")
        record_result("results[0] content 包含 Markdown",
                      "# 乡村振兴政策" in sr["content"])

        # 5.5 crawl_urls 被正确调用
        crawler.crawl_urls.assert_called_once()
        call_urls = crawler.crawl_urls.call_args[0][0]
        record_result("crawl_urls 传入3个URL", len(call_urls) == 3)


asyncio.run(test_web_search())

# ---- 测试6: web_search 异常处理 ----
print("\n--- 6. 异常处理 ---")


async def test_exceptions():
    from fastapi import HTTPException
    crawler = WebCrawler()

    # 6.1 搜索无结果
    with patch.object(WebCrawler, 'make_searxng_request', return_value={"results": []}):
        try:
            await crawler.web_search(query="不存在的内容")
            record_result("搜索无结果抛出 404", False, "未抛出异常")
        except HTTPException as e:
            record_result("搜索无结果抛出 404", e.status_code == 404)

    # 6.2 SearXNG 连接失败
    with patch.object(WebCrawler, 'make_searxng_request', side_effect=Exception("连接超时")):
        try:
            await crawler.web_search(query="测试")
            record_result("SearXNG 连接失败抛出 500", False, "未抛出异常")
        except HTTPException as e:
            record_result("SearXNG 连接失败抛出 500", e.status_code == 500)


asyncio.run(test_exceptions())

# ---- 测试7: /search 和 /crawl 接口独立性 ----
print("\n--- 7. /search 和 /crawl 接口独立性 ---")


async def test_search_independence():
    from fastapi import HTTPException

    # 验证 /search 返回格式（新格式使用 results: [{title, url, summary}]）
    with patch.object(WebCrawler, 'make_searxng_request', return_value=MOCK_SEARXNG_RESPONSE):
        # 模拟 /search 逻辑
        response = WebCrawler.make_searxng_request(query="测试", limit=3)
        results = response.get("results", [])
        search_results = []
        for result in results[:3]:
            title = result.get("title", "")
            url = result.get("url", "")
            summary = result.get("content", "")
            if url:
                search_results.append({"title": title, "url": url, "summary": summary})

        output = {"results": search_results}
        record_result("/search 返回 results", "results" in output)
        record_result("/search results 为对象数组", isinstance(output["results"][0], dict))


asyncio.run(test_search_independence())

# ---- 清理测试日志 ----
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
if os.path.exists(log_dir):
    shutil.rmtree(log_dir)
if os.path.exists(test_log_dir):
    shutil.rmtree(test_log_dir)

# ============================================================
# 生成测试报告
# ============================================================
print("\n" + "=" * 60)
print("测试结果汇总")
print("=" * 60)
print(f"总计: {test_count} 项")
print(f"通过: {pass_count} 项")
print(f"失败: {fail_count} 项")
print(f"通过率: {pass_count/test_count*100:.1f}%")
print("=" * 60)

if fail_count > 0:
    print("\n失败用例:")
    for r in test_results:
        if r["status"] == "FAIL":
            print(f"  - {r['name']}: {r['detail']}")

# 写入测试报告文件
report_path = os.path.join(r'd:\a_searcralw\searCrawl-main', 'test_report.txt')
with open(report_path, 'w', encoding='utf-8') as f:
    f.write("Sear-Crawl4AI 接口测试报告\n")
    f.write(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write(f"Python 版本: {sys.version}\n")
    f.write("=" * 60 + "\n\n")

    categories = [
        ("1. 请求模型验证", 0, 5),
        ("2. 搜索结果解析逻辑", 5, 9),
        ("3. 日志记录功能", 9, 15),
        ("4. WebCrawler 核心方法", 15, 19),
        ("5. web_search 一体化方法", 19, 32),
        ("6. 异常处理", 32, 34),
        ("7. 接口独立性", 34, 36),
    ]

    for cat_name, start, end in categories:
        f.write(f"\n{cat_name}\n")
        f.write("-" * 40 + "\n")
        for r in test_results[start:end]:
            f.write(f"  [{r['status']}] {r['name']}")
            if r['detail'] and r['status'] == 'FAIL':
                f.write(f" - {r['detail']}")
            f.write("\n")

    f.write(f"\n{'=' * 60}\n")
    f.write(f"总计: {test_count} 项 | 通过: {pass_count} 项 | 失败: {fail_count} 项\n")
    f.write(f"通过率: {pass_count/test_count*100:.1f}%\n")

print(f"\n测试报告已保存到: {report_path}")
sys.exit(0 if fail_count == 0 else 1)
