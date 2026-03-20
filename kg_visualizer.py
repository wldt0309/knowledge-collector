"""
知识图谱可视化模块
生成交互式HTML可视化
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kg_storage import KGStorage
from pyvis.network import Network
import json


class KGVisualizer:
    """知识图谱可视化器"""

    def __init__(self, vault_path: str = "D:/项目文档/百草园/三味书屋"):
        self.storage = KGStorage(vault_path)

    def generate_html(self, output_path: str = None, height: str = "800px") -> str:
        """生成交互式HTML"""
        net = Network(height=height, width="100%", bgcolor="#222222", font_color="white")
        net.barnes_hut()

        # 获取数据
        data = self.storage.export_for_visualization()

        # 添加节点
        colors = {
            "人物": "#FF6B6B",
            "地点": "#4ECDC4",
            "技术领域": "#45B7D1",
            "技术概念": "#96CEB4",
            "组织": "#FFEAA7",
            "概念": "#DDA0DD",
            "实体": "#87CEEB"
        }

        for node in data['nodes']:
            node_type = node.get('type', '实体')
            color = colors.get(node_type, '#87CEEB')

            net.add_node(
                node['id'],
                label=node['label'],
                title=f"类型: {node_type}\n来源: {node.get('source', '未知')}",
                color=color,
                size=20
            )

        # 添加边
        for edge in data['edges']:
            net.add_edge(
                edge['from'],
                edge['to'],
                title=edge['label'],
                label=edge['label']
            )

        # 生成HTML
        html = net.generate_html()

        # 添加自定义样式
        custom_style = """
        <style>
            body {
                margin: 0;
                padding: 20px;
                background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                color: white;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            h1 {
                text-align: center;
                margin-bottom: 20px;
            }
            .stats {
                text-align: center;
                margin-bottom: 20px;
                padding: 15px;
                background: rgba(255,255,255,0.1);
                border-radius: 10px;
            }
            .legend {
                position: fixed;
                top: 20px;
                right: 20px;
                background: rgba(0,0,0,0.7);
                padding: 15px;
                border-radius: 10px;
            }
            .legend-item {
                display: flex;
                align-items: center;
                margin: 5px 0;
            }
            .legend-color {
                width: 15px;
                height: 15px;
                border-radius: 50%;
                margin-right: 8px;
            }
        </style>
        """

        # 添加图例
        legend_html = '<div class="legend"><h3>图例</h3>'
        for type_name, color in colors.items():
            legend_html += f'''
            <div class="legend-item">
                <div class="legend-color" style="background:{color}"></div>
                <span>{type_name}</span>
            </div>
            '''
        legend_html += '</div>'

        # 插入样式和图例
        html = html.replace('<body>', '<body>' + custom_style + '<h1>📚 知识图谱</h1>')
        html = html.replace('</body>', legend_html + '</body>')

        # 添加统计信息
        stats = self.storage.get_stats()
        stats_html = f'''
        <div class="stats">
            <span>实体: {stats['entity_count']}</span> |
            <span>关系: {stats['relation_count']}</span> |
            <span>类型: {len(stats['entity_types'])}</span>
        </div>
        '''
        html = html.replace('<h1>📚 知识图谱</h1>', '<h1>📚 知识图谱</h1>' + stats_html)

        # 保存
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f"已保存到: {output_path}")

        return html

    def generate_mermaid(self) -> str:
        """生成Mermaid格式"""
        data = self.storage.export_for_visualization()

        lines = ["```mermaid", "graph TD"]

        # 添加节点
        for node in data['nodes']:
            node_id = node['id'].replace(' ', '_')
            label = node['label']
            lines.append(f'    {node_id}["{label}"]')

        # 添加边
        for edge in data['edges']:
            source = edge['from'].replace(' ', '_')
            target = edge['to'].replace(' ', '_')
            rel_label = edge['label']
            lines.append(f'    {source} -->|{rel_label}| {target}')

        lines.append("```")
        return '\n'.join(lines)


def main():
    import argparse

    parser = argparse.ArgumentParser(description='知识图谱可视化')
    parser.add_argument('--output', '-o', help='输出HTML文件路径')
    parser.add_argument('--mermaid', '-m', action='store_true', help='生成Mermaid格式')

    args = parser.parse_args()

    viz = KGVisualizer()

    if args.mermaid:
        print(viz.generate_mermaid())
    else:
        output = args.output or "D:/项目文档/百草园/三味书屋/知识图谱/graph.html"
        viz.generate_html(output)
        print(f"\n请在浏览器中打开: {output}")


if __name__ == "__main__":
    main()
