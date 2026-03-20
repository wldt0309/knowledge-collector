"""
知识图谱构建器
从Obsidian笔记构建知识图谱
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kg_extractor import EntityExtractor, KGProcessor
from kg_storage import KGStorage
from obsidian_reader import list_notes, read_note, search_notes


class KnowledgeGraphBuilder:
    """知识图谱构建器"""

    def __init__(self, api_key: str):
        self.extractor = EntityExtractor(api_key)
        self.processor = KGProcessor(self.extractor)
        self.storage = KGStorage()

    def build_from_note(self, note_path: str) -> dict:
        """从单个笔记构建"""
        print(f"处理笔记: {note_path}")

        # 读取笔记
        note = read_note(note_path)
        if isinstance(note, dict):
            content = note['content']
            title = note['title']
        else:
            return {"error": note}

        # 抽取实体和关系
        entities, relations = self.extractor.extract(content)

        print(f"  抽取到 {len(entities)} 个实体, {len(relations)} 条关系")

        # 存储
        self.storage.add_knowledge(entities, relations, source=title)

        return {
            "title": title,
            "entities": entities,
            "relations": relations
        }

    def build_from_folder(self, folder: str, limit: int = 10) -> dict:
        """从文件夹批量构建"""
        print(f"从文件夹构建: {folder}")

        notes = list_notes(folder, limit=limit)
        results = []

        for note in notes:
            try:
                result = self.build_from_note(note['path'])
                results.append(result)
            except Exception as e:
                print(f"  处理失败: {note['name']} - {e}")

        # 保存
        self.storage.save()

        return {
            "processed": len(results),
            "results": results,
            "stats": self.storage.get_stats()
        }

    def build_from_search(self, keyword: str, limit: int = 5) -> dict:
        """从搜索结果构建"""
        print(f"从搜索构建: {keyword}")

        results = search_notes(keyword)
        processed = []

        for r in results[:limit]:
            try:
                result = self.build_from_note(r['path'])
                processed.append(result)
            except Exception as e:
                print(f"  处理失败: {r['name']} - {e}")

        self.storage.save()

        return {
            "keyword": keyword,
            "processed": len(processed),
            "stats": self.storage.get_stats()
        }

    def build_all(self, limit: int = 20) -> dict:
        """构建所有笔记的知识图谱"""
        print("构建全部知识图谱...")

        # 获取所有笔记
        folders = ["知识采集", ""]  # 可以添加更多文件夹

        all_results = []
        for folder in folders:
            try:
                notes = list_notes(folder if folder else None, limit=limit)
                for note in notes:
                    try:
                        result = self.build_from_note(note['path'])
                        all_results.append(result)
                    except Exception as e:
                        print(f"  处理失败: {note['name']}")
            except:
                pass

        self.storage.save()

        return {
            "total": len(all_results),
            "stats": self.storage.get_stats()
        }

    def query(self, keyword: str) -> dict:
        """查询知识图谱"""
        # 搜索实体
        entities = self.storage.search(keyword)

        # 获取关系
        relations = self.storage.get_relations(keyword)

        return {
            "keyword": keyword,
            "entities": entities,
            "relations": relations,
            "stats": self.storage.get_stats()
        }


def main():
    import argparse

    API_KEY = "sk-mxeazmrzuedrvuhjavjcfvccmmdtrxqicdegbgljvznnsqpm"

    parser = argparse.ArgumentParser(description='知识图谱构建器')
    parser.add_argument('--note', '-n', help='从单个笔记构建')
    parser.add_argument('--folder', '-f', help='从文件夹构建')
    parser.add_argument('--search', '-s', help='从搜索结果构建')
    parser.add_argument('--all', '-a', action='store_true', help='构建全部')
    parser.add_argument('--query', '-q', help='查询')
    parser.add_argument('--limit', '-l', type=int, default=10, help='处理数量限制')

    args = parser.parse_args()

    builder = KnowledgeGraphBuilder(API_KEY)

    if args.note:
        result = builder.build_from_note(args.note)
        print(f"\n结果: {result}")

    elif args.folder:
        result = builder.build_from_folder(args.folder, args.limit)
        print(f"\n完成! 处理了 {result['processed']} 篇笔记")
        print(f"统计: {result['stats']}")

    elif args.search:
        result = builder.build_from_search(args.search, args.limit)
        print(f"\n完成! 处理了 {result['processed']} 篇笔记")
        print(f"统计: {result['stats']}")

    elif args.all:
        result = builder.build_all(args.limit)
        print(f"\n完成! 总共处理 {result['total']} 篇笔记")
        print(f"统计: {result['stats']}")

    elif args.query:
        result = builder.query(args.query)
        print(f"\n查询结果: {args.query}")
        print(f"找到 {len(result['entities'])} 个实体")
        for e in result['entities'][:5]:
            print(f"  - {e['name']} ({e['type']})")

    else:
        # 显示统计
        stats = builder.storage.get_stats()
        print(f"当前知识图谱统计:")
        print(f"  实体数量: {stats['entity_count']}")
        print(f"  关系数量: {stats['relation_count']}")
        print(f"  实体类型: {stats['entity_types']}")
        print(f"  关系类型: {stats['relation_types']}")


if __name__ == "__main__":
    main()
