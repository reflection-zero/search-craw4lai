import requests
from typing import List, Dict
from config import SEARXNG_API_BASE, DEFAULT_SEARCH_LIMIT


class SearXNGClient:
    def __init__(self):
        self.base_url = SEARXNG_API_BASE
        self.default_limit = DEFAULT_SEARCH_LIMIT

    def search(self, query: str, limit: int = None, engines: List[str] = None) -> List[Dict]:
        """
        调用 SearXNG API 搜索
        :param query: 搜索关键词
        :param limit: 返回结果数量
        :param engines: 指定引擎列表，如 ['baidu_general', 'bing_general']
        :return: 结果列表 [{'title': '', 'url': '', 'content': ''}, ...]
        """
        if limit is None:
            limit = self.default_limit

        # 构建参数
        params = {
            'q': query,
            'format': 'json',
            'pageno': 1,
            'safesearch': 0,
            'categories': 'general',
        }

        # 如果指定了引擎，则传递给 SearXNG
        if engines:
            params['engines'] = ','.join(engines)

        # 【关键修复】添加 User-Agent 头，伪装成浏览器，避免 403 错误
        headers = {
            # 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
            # 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            # 'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            # 'Connection': 'keep-alive'

            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Ch-Ua': '"Chromium";v="125", "Not.A/Brand";v="24"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'

        }

        try:
            print(f"🔍 正在搜索: {query} (引擎: {params.get('engines', 'default')})...")

            # 发送请求
            resp = requests.get(
                self.base_url,
                params=params,
                headers=headers,
                timeout=15
            )

            # 检查状态码
            resp.raise_for_status()
            data = resp.json()

            # 提取前 limit 条有效结果
            results = []
            raw_results = data.get('results', [])


            for item in raw_results[:limit]:
                if item.get('url') and item.get('title'):
                    results.append({
                        'title': item['title'],
                        'url': item['url'],
                        'content': item.get('content', '')[:200],  # 片段预览
                        'engine': item.get('engine', 'unknown'),
                        'score': item.get('score', 0)
                    })

            return results

        except requests.exceptions.HTTPError as e:
            print(f"❌ [HTTP Error] 状态码: {e.response.status_code}")
            print(f"   响应内容预览: {e.response.text[:200]}...")
            return []
        except Exception as e:
            print(f"❌ [Error] {type(e).__name__}: {e}")
            return []


# ==========================================
# 👇 下面是直接运行的测试代码 👇
# ==========================================
if __name__ == "__main__":
    # 1. 初始化客户端
    client = SearXNGClient()

    # 2. 设置测试关键词
    test_query = "人工智能 最新进展"

    print("-" * 50)
    print(f"🚀 开始测试 SearXNG 集成 (目标: {test_query})")
    print("-" * 50)

    # 3. 执行搜索
    results = client.search(test_query, limit=5)
    print("url:",results)

    urls=[]
    # 4. 打印结果
    if results:
        print(f"\n✅ 成功找到 {len(results)} 条结果:\n")
        for i, r in enumerate(results, 1):
            print(f"[{i}] {r['title']}")
            print(f"    🔗 URL: {r['url']}")
            urls.append(r['url'])
            print(f"     引擎: {r['engine']}")
            print(f"    📝 摘要: {r['content']}...")
            print("-" * 50)

    else:
        print("\n⚠️ 未找到任何结果，请检查:")
        print("   1. Docker 容器是否运行？(docker ps)")
        print("   2. settings.yml 是否允许匿名访问？")
        print("   3. 防火墙或代理是否拦截了请求？")

    print("url_list:", urls)
