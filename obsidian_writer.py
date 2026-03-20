"""
Obsidian写入模块
"""
import os
import re
from datetime import datetime
from pathlib import Path


class ObsidianWriter:
    def __init__(self, vault_path):
        self.vault_path = Path(vault_path)
        if not self.vault_path.exists():
            raise ValueError(f"Obsidian vault不存在: {vault_path}")

    def sanitize_filename(self, title):
        """清理文件名，移除非法字符"""
        # 移除或替换非法字符
        title = re.sub(r'[<>:"/\\|?*]', '', title)
        title = title.strip()
        # 限制长度
        if len(title) > 50:
            title = title[:50]
        return title or "Untitled"

    def get_note_path(self, title, folder):
        """获取笔记路径"""
        folder_path = self.vault_path / folder
        folder_path.mkdir(parents=True, exist_ok=True)

        filename = f"{self.sanitize_filename(title)}.md"
        return folder_path / filename

    def generate_frontmatter(self, metadata):
        """生成YAML frontmatter"""
        if not metadata:
            return ""

        lines = ["---"]
        for key, value in metadata.items():
            if isinstance(value, list):
                lines.append(f"{key}: [{', '.join(v for v in value)}]")
            elif isinstance(value, dict):
                lines.append(f"{key}:")
                for k, v in value.items():
                    lines.append(f"  {k}: {v}")
            else:
                lines.append(f"{key}: {value}")
        lines.append("---")
        return "\n".join(lines)

    def write_note(self, title, content, tags=None, folder="知识采集", metadata=None):
        """写入笔记到Obsidian"""
        if metadata is None:
            metadata = {}
        if tags is None:
            tags = []

        # 添加采集时间
        metadata['created'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        metadata['采集来源'] = metadata.get('来源', '未知')

        # 生成frontmatter
        frontmatter = self.generate_frontmatter(metadata)

        # 添加tags
        if tags:
            tags_line = "\n".join([f"#${tag}" for tag in tags])
            content = f"{content}\n\n{tags_line}"

        # 完整内容
        full_content = f"# {title}\n\n{frontmatter}\n\n{content}"

        # 写入文件
        note_path = self.get_note_path(title, folder)
        with open(note_path, 'w', encoding='utf-8') as f:
            f.write(full_content)

        print(f"已写入: {note_path}")
        return note_path

    def append_to_daily(self, content, date=None):
        """追加到每日笔记"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        note_path = self.vault_path / f"{date}.md"
        with open(note_path, 'a', encoding='utf-8') as f:
            f.write(f"\n{content}\n")

        return note_path
