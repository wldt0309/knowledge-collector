"""
知识图谱存储模块
使用NetworkX进行内存图存储，支持持久化到Obsidian
"""
import networkx as nx
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional


class KGStorage:
    """知识图谱存储"""

    def __init__(self, vault_path: str = "D:/项目文档/百草园/三味书屋"):
        self.vault_path = Path(vault_path)
        self.kg_dir = self.vault_path / "知识图谱"
        self.kg_dir.mkdir(exist_ok=True)

        # 初始化图
        self.graph = nx.MultiDiGraph()
        self.load()

    def add_entity(self, name: str, entity_type: str = "实体",
                   attributes: Dict = None, source: str = ""):
        """添加实体"""
        self.graph.add_node(
            name,
            type=entity_type,
            attributes=attributes or {},
            source=source,
            created_at=datetime.now().isoformat()
        )

    def add_relation(self, source: str, target: str,
                    relation_type: str, attributes: Dict = None):
        """添加关系"""
        self.graph.add_edge(
            source, target,
            type=relation_type,
            attributes=attributes or {},
            created_at=datetime.now().isoformat()
        )

    def add_knowledge(self, entities: List[Dict], relations: List[Dict], source: str = ""):
        """批量添加知识"""
        # 添加实体
        for entity in entities:
            self.add_entity(
                name=entity.get('name', ''),
                entity_type=entity.get('type', '实体'),
                attributes=entity.get('attributes', {}),
                source=source
            )

        # 添加关系
        for relation in relations:
            self.add_relation(
                source=relation.get('source', ''),
                target=relation.get('target', ''),
                relation_type=relation.get('type', '相关')
            )

    def get_entities(self, entity_type: str = None) -> List[Dict]:
        """获取实体列表"""
        entities = []
        for node, attrs in self.graph.nodes(data=True):
            if entity_type is None or attrs.get('type') == entity_type:
                entities.append({
                    'name': node,
                    'type': attrs.get('type', '实体'),
                    'attributes': attrs.get('attributes', {}),
                    'source': attrs.get('source', '')
                })
        return entities

    def get_relations(self, entity: str = None) -> List[Dict]:
        """获取关系列表"""
        relations = []
        for source, target, attrs in self.graph.edges(data=True):
            if entity is None or source == entity or target == entity:
                relations.append({
                    'source': source,
                    'target': target,
                    'type': attrs.get('type', '相关'),
                    'attributes': attrs.get('attributes', {})
                })
        return relations

    def get_entity_neighbors(self, entity: str) -> List[Dict]:
        """获取实体的邻居"""
        neighbors = []
        if entity in self.graph:
            for neighbor in self.graph.neighbors(entity):
                # 获取关系类型
                edge_data = self.graph[entity][neighbor]
                relations = [d.get('type', '相关') for d in edge_data.values()]
                neighbors.append({
                    'name': neighbor,
                    'type': self.graph.nodes[neighbor].get('type', '实体'),
                    'relations': relations
                })
        return neighbors

    def search(self, keyword: str) -> List[Dict]:
        """搜索实体"""
        results = []
        keyword = keyword.lower()
        for node, attrs in self.graph.nodes(data=True):
            if keyword in node.lower():
                results.append({
                    'name': node,
                    'type': attrs.get('type', '实体'),
                    'attributes': attrs.get('attributes', {}),
                    'neighbors': self.get_entity_neighbors(node)
                })
        return results

    def save(self):
        """保存到文件"""
        # 保存为JSON
        data = nx.node_link_data(self.graph)
        with open(self.kg_dir / "knowledge_graph.json", 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # 保存实体列表
        entities = self.get_entities()
        with open(self.kg_dir / "entities.json", 'w', encoding='utf-8') as f:
            json.dump(entities, f, ensure_ascii=False, indent=2)

        # 保存关系列表
        relations = self.get_relations()
        with open(self.kg_dir / "relations.json", 'w', encoding='utf-8') as f:
            json.dump(relations, f, ensure_ascii=False, indent=2)

        print(f"知识图谱已保存到: {self.kg_dir}")

    def load(self):
        """从文件加载"""
        graph_file = self.kg_dir / "knowledge_graph.json"
        if graph_file.exists():
            with open(graph_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.graph = nx.node_link_graph(data)
            print(f"知识图谱已加载: {len(self.graph.nodes)} 实体, {len(self.graph.edges)} 关系")

    def get_stats(self) -> Dict:
        """获取统计信息"""
        return {
            "entity_count": self.graph.number_of_nodes(),
            "relation_count": self.graph.number_of_edges(),
            "entity_types": self._count_by_type(),
            "relation_types": self._count_relation_types()
        }

    def _count_by_type(self) -> Dict:
        """按类型统计实体"""
        counts = {}
        for node, attrs in self.graph.nodes(data=True):
            t = attrs.get('type', '实体')
            counts[t] = counts.get(t, 0) + 1
        return counts

    def _count_relation_types(self) -> Dict:
        """按类型统计关系"""
        counts = {}
        for _, _, attrs in self.graph.edges(data=True):
            t = attrs.get('type', '相关')
            counts[t] = counts.get(t, 0) + 1
        return counts

    def export_for_visualization(self) -> Dict:
        """导出为可视化格式"""
        nodes = []
        for node, attrs in self.graph.nodes(data=True):
            nodes.append({
                'id': node,
                'label': node,
                'type': attrs.get('type', '实体'),
                'source': attrs.get('source', '')
            })

        edges = []
        for source, target, attrs in self.graph.edges(data=True):
            edges.append({
                'from': source,
                'to': target,
                'label': attrs.get('type', '相关')
            })

        return {
            'nodes': nodes,
            'edges': edges
        }


# 测试
if __name__ == "__main__":
    storage = KGStorage()

    # 添加测试数据
    storage.add_entity("人工智能", "技术领域", {"英文": "AI"})
    storage.add_entity("机器学习", "技术领域", {"英文": "ML"})
    storage.add_entity("深度学习", "技术领域", {"英文": "DL"})
    storage.add_entity("神经网络", "技术概念", {})

    storage.add_relation("机器学习", "人工智能", "属于")
    storage.add_relation("深度学习", "机器学习", "属于")
    storage.add_relation("深度学习", "神经网络", "使用")

    # 打印统计
    stats = storage.get_stats()
    print(f"\n统计: {stats}")

    # 搜索
    results = storage.search("学习")
    print(f"\n搜索'学习': {len(results)} 个结果")

    # 保存
    storage.save()
