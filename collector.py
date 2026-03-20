"""
知识采集主程序
从飞书、小红书等平台采集内容并存储到Obsidian
"""
import argparse
import os
import sys
from datetime import datetime
from pathlib import Path
import yaml

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from obsidian_writer import ObsidianWriter


class KnowledgeCollector:
    def __init__(self, config_path="config.yaml"):
        self.config = self.load_config(config_path)
        self.obsidian = ObsidianWriter(self.config['obsidian']['vault_path'])

    def load_config(self, config_path):
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def collect_from_source(self, source):
        """从指定来源采集"""
        if source == "feishu":
            from feishu import FeishuCollector
            collector = FeishuCollector(self.config.get('feishu', {}))
        elif source == "xiaohongshu":
            from xiaohongshu import XiaohongshuCollector
            collector = XiaohongshuCollector(self.config.get('xiaohongshu', {}))
        else:
            raise ValueError(f"Unknown source: {source}")

        print(f"开始从 {source} 采集内容...")
        items = collector.collect()

        print(f"采集到 {len(items)} 条内容")

        # 存储到Obsidian
        folder = self.config['obsidian'].get('default_folder', '知识采集')
        for item in items:
            self.obsidian.write_note(
                title=item.get('title', 'Untitled'),
                content=item.get('content', ''),
                tags=item.get('tags', []),
                folder=folder,
                metadata=item.get('metadata', {})
            )

        print(f"已存储到Obsidian: {folder}")
        return items


def main():
    parser = argparse.ArgumentParser(description='知识采集工具')
    parser.add_argument('--source', required=True,
                        choices=['feishu', 'xiaohongshu', 'all'],
                        help='采集来源')
    parser.add_argument('--config', default='config.yaml',
                        help='配置文件路径')

    args = parser.parse_args()

    collector = KnowledgeCollector(args.config)

    if args.source == 'all':
        for source in ['feishu', 'xiaohongshu']:
            try:
                collector.collect_from_source(source)
            except Exception as e:
                print(f"采集 {source} 失败: {e}")
    else:
        collector.collect_from_source(args.source)


if __name__ == "__main__":
    main()
