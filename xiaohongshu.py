"""
小红书采集模块
通过Cookie或网页爬取小红书内容
"""
import requests
from datetime import datetime
from bs4 import BeautifulSoup
import re


class XiaohongshuCollector:
    def __init__(self, config):
        self.config = config
        self.cookie = config.get('cookie', '')
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
        }
        if self.cookie:
            self.headers['Cookie'] = self.cookie

    def collect_url(self, url):
        """采集指定URL的小红书内容"""
        print(f"正在采集: {url}")

        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()

            return self.parse_html(response.text, url)

        except requests.RequestException as e:
            print(f"采集失败: {e}")
            return []

    def parse_html(self, html, url):
        """解析小红书HTML内容"""
        items = []
        soup = BeautifulSoup(html, 'html.parser')

        title = ""
        content = ""

        # 方法1: 从meta标签获取
        og_title = soup.find('meta', property='og:title')
        og_desc = soup.find('meta', property='og:description')
        og_image = soup.find('meta', property='og:image')

        if og_title:
            title = og_title.get('content', '')
        if og_desc:
            content = og_desc.get('content', '')

        # 方法2: 从window.__INITIAL_STATE__或window.__SSR_DATA获取JSON数据
        scripts = soup.find_all('script')
        json_data = {}
        for script in scripts:
            if script.string:
                text = script.string
                # 尝试找到window.__INITIAL_STATE__或类似的数据
                if '__INITIAL_STATE__' in text:
                    import json
                    try:
                        # 提取JSON部分
                        match = re.search(r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\});', text, re.DOTALL)
                        if match:
                            json_data = json.loads(match.group(1))
                    except:
                        pass
                elif 'noteDetail' in text or 'note' in text.lower():
                    try:
                        # 提取所有JSON对象
                        matches = re.findall(r'\{[^{}]*"note"[^{}]*\}', text)
                        for m in matches:
                            try:
                                data = json.loads(m)
                                if 'title' in data and not title:
                                    title = data['title']
                                if 'desc' in data and not content:
                                    content = data['desc']
                            except:
                                pass
                    except:
                        pass

        # 方法3: 尝试从页面结构获取
        if not content:
            # 查找笔记内容区域
            note_content = soup.find('div', {'id': 'detail-desc'})
            if note_content:
                content = note_content.get_text(strip=True)

            # 查找标题
            if not title:
                title_elem = soup.find('h1')
                if title_elem:
                    title = title_elem.get_text(strip=True)

        # 方法4: 获取页面标题作为备选
        if not title:
            page_title = soup.find('title')
            if page_title:
                title = page_title.get_text(strip=True).split('|')[0].strip()

        # 提取笔记ID
        note_id_match = re.search(r'/explore/([a-zA-Z0-9]+)', url)
        note_id = note_id_match.group(1) if note_id_match else ""

        # 提取作者信息
        author = ""
        author_elem = soup.find('span', class_=re.compile(r'user|name'))
        if author_elem:
            author = author_elem.get_text(strip=True)

        if title or content:
            item = {
                'title': title[:100] if title else f"小红书笔记 {note_id}",
                'content': content[:2000] if content else "无内容",
                'tags': ['小红书', '采集'],
                'metadata': {
                    '来源': '小红书',
                    '笔记ID': note_id,
                    '作者': author,
                    'URL': url,
                    '采集时间': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            }
            items.append(item)
            print(f"采集成功: {item['title'][:50]}...")
        else:
            print("未能解析到内容，尝试API方式...")

        return items

    def collect(self):
        """采集小红书内容"""
        items = []

        # 如果有配置特定URL，采集该URL
        url = self.config.get('url', '')
        if url:
            items.extend(self.collect_url(url))
        else:
            print("请在config.yaml中配置要采集的小红书URL")

        return items
