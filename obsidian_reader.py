"""
Obsidian阅读器
从Obsidian仓库读取笔记内容
"""
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime


# 配置Obsidian仓库路径
VAULT_PATH = Path("D:/项目文档/百草园/三味书屋")


def list_notes(folder=None, limit=10):
    """列出笔记"""
    if folder:
        notes_dir = VAULT_PATH / folder
    else:
        notes_dir = VAULT_PATH

    if not notes_dir.exists():
        return f"目录不存在: {notes_dir}"

    notes = []
    for f in notes_dir.glob("*.md"):
        if f.name.startswith("."):
            continue
        stat = f.stat()
        notes.append({
            "name": f.stem,
            "path": str(f.relative_to(VAULT_PATH)),
            "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
        })

    notes.sort(key=lambda x: x["modified"], reverse=True)
    return notes[:limit]


def search_notes(keyword):
    """搜索笔记"""
    results = []
    keyword = keyword.lower()

    for f in VAULT_PATH.rglob("*.md"):
        if f.name.startswith("."):
            continue
        try:
            content = f.read_text(encoding="utf-8").lower()
            if keyword in content or keyword in f.stem.lower():
                rel_path = str(f.relative_to(VAULT_PATH))
                # 获取匹配的内容片段
                lines = content.split("\n")
                snippets = [l.strip() for l in lines if keyword in l][:3]
                results.append({
                    "name": f.stem,
                    "path": rel_path,
                    "snippets": snippets
                })
        except:
            pass

    return results[:10]


def read_note(note_path):
    """读取笔记内容"""
    # 支持带或不带.md扩展名
    if not note_path.endswith(".md"):
        note_path += ".md"

    full_path = VAULT_PATH / note_path
    if not full_path.exists():
        # 尝试搜索
        results = search_notes(note_path.replace(".md", ""))
        if results:
            full_path = VAULT_PATH / results[0]["path"]
        else:
            return f"笔记不存在: {note_path}"

    try:
        content = full_path.read_text(encoding="utf-8")
        return {
            "title": full_path.stem,
            "path": str(full_path.relative_to(VAULT_PATH)),
            "content": content,
            "word_count": len(content)
        }
    except Exception as e:
        return f"读取失败: {e}"


def read_daily_notes(days=7):
    """读取最近N天的每日笔记"""
    notes = []
    for i in range(days):
        date = datetime.now() - datetime.timedelta(days=i)
        note_name = f"{date.strftime('%Y-%m-%d')}.md"
        note_path = VAULT_PATH / note_name
        if note_path.exists():
            content = note_path.read_text(encoding="utf-8")
            notes.append({
                "date": date.strftime("%Y-%m-%d"),
                "content": content[:500]  # 限制长度
            })
    return notes


def main():
    parser = argparse.ArgumentParser(description='Obsidian阅读器')
    parser.add_argument('--list', '-l', help='列出笔记目录')
    parser.add_argument('--search', '-s', help='搜索笔记')
    parser.add_argument('--read', '-r', help='读取笔记')
    parser.add_argument('--daily', '-d', action='store_true', help='读取最近每日笔记')

    args = parser.parse_args()

    if args.list:
        notes = list_notes(args.list if args.list != "true" else None)
        print(f"📚 最近笔记:")
        for n in notes:
            print(f"  - {n['name']} ({n['modified']})")

    elif args.search:
        results = search_notes(args.search)
        print(f"🔍 搜索结果: {args.search}")
        for r in results:
            print(f"\n📄 {r['name']}")
            print(f"   路径: {r['path']}")
            if r['snippets']:
                print("   匹配内容:")
                for s in r['snippets'][:2]:
                    print(f"   > {s[:100]}")

    elif args.read:
        result = read_note(args.read)
        if isinstance(result, dict):
            print(f"# {result['title']}\n")
            print(result['content'])
            print(f"\n--- 字数: {result['word_count']} ---")
        else:
            print(result)

    elif args.daily:
        notes = read_daily_notes()
        print(f"📅 最近 {len(notes)} 天的每日笔记:\n")
        for n in notes:
            print(f"## {n['date']}")
            print(n['content'][:200])
            print("---")

    else:
        # 默认列出最近笔记
        notes = list_notes()
        print(f"📚 Obsidian仓库: {VAULT_PATH}")
        print(f"📝 最近笔记:\n")
        for n in notes:
            print(f"  - {n['name']} ({n['modified']})")


if __name__ == "__main__":
    # 解决Windows控制台编码问题
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    main()
