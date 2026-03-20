"""
飞书采集模块
支持从飞书Webhook或API采集消息
"""
import requests
from datetime import datetime


class FeishuCollector:
    def __init__(self, config):
        self.config = config
        self.webhook_url = config.get('webhook_url', '')
        self.api_key = config.get('api_key', '')

    def collect(self):
        """采集飞书消息"""
        items = []

        # 方式1: 通过Webhook接收（需要先配置飞书Webhook）
        if self.webhook_url:
            items.extend(self.collect_from_webhook())

        # 方式2: 通过飞书API采集
        if self.api_key:
            items.extend(self.collect_from_api())

        return items

    def collect_from_webhook(self):
        """从Webhook采集（被动接收）"""
        # Webhook是用于接收消息的，需要配置飞书开放平台
        # 这里返回已存储的消息列表
        return []

    def collect_from_api(self):
        """通过飞书API采集"""
        # 飞书API需要企业认证
        # 示例：获取群消息
        items = []

        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

        # 这里需要根据实际的飞书API endpoint调整
        # 示例：获取最近的消息
        try:
            # response = requests.get(
            #     'https://open.feishu.cn/open-apis/im/v1/messages',
            #     headers=headers,
            #     params={'container_id_type': 'chat'}
            # )
            # data = response.json()
            # for msg in data.get('data', {}).get('items', []):
            #     items.append({
            #         'title': msg.get('body', {}).get('content', '飞书消息')[:50],
            #         'content': msg.get('body', {}).get('content', ''),
            #         'tags': ['飞书', '采集'],
            #         'metadata': {
            #             '来源': '飞书',
            #             '消息ID': msg.get('message_id', ''),
            #             '时间': msg.get('create_time', '')
            #         }
            #     })
            pass
        except Exception as e:
            print(f"飞书API采集失败: {e}")

        return items

    def process_message(self, message):
        """处理单条飞书消息"""
        content = message.get('body', {}).get('content', '')
        # 解析消息内容
        return {
            'title': content[:50] if content else '飞书消息',
            'content': content,
            'tags': ['飞书'],
            'metadata': {
                '来源': '飞书',
                '消息ID': message.get('message_id', ''),
                '时间': datetime.now().isoformat()
            }
        }
