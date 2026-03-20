"""
LLM实体关系抽取模块
使用SiliconFlow API从文本中抽取实体和关系
"""
import json
import requests
from typing import List, Dict, Tuple


class EntityExtractor:
    """实体和关系抽取器"""

    def __init__(self, api_key: str, base_url: str = "https://api.siliconflow.cn/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.model = "deepseek-ai/DeepSeek-V3"

    def extract(self, text: str) -> Tuple[List[Dict], List[Dict]]:
        """
        从文本中抽取实体和关系
        返回: (entities, relations)
        """
        prompt = f"""请从以下文本中抽取知识图谱的实体和关系。

要求：
1. 实体用JSON格式表示，包含：name(名称), type(类型), attributes(属性字典)
2. 关系用JSON格式表示，包含：source(源实体), target(目标实体), type(关系类型)
3. 只抽取最核心的实体和关系，最多5个实体，3条关系

文本：
{text[:1000]}

请返回以下JSON格式（直接返回JSON，不要其他内容）：
{{
  "entities": [
    {{"name": "实体名", "type": "类型", "attributes": {{"属性名": "属性值"}}}}
  ],
  "relations": [
    {{"source": "源实体", "target": "目标实体", "type": "关系类型"}}
  ]
}}"""

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 2000,
                    "temperature": 0.3
                },
                timeout=60
            )

            result = response.json()
            content = result['choices'][0]['message']['content']

            # 解析JSON
            # 尝试提取JSON部分
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = content[json_start:json_end]
                data = json.loads(json_str)
                entities = data.get('entities', [])
                relations = data.get('relations', [])
                return entities, relations

        except Exception as e:
            print(f"抽取失败: {e}")

        return [], []


class KGProcessor:
    """知识图谱处理器"""

    def __init__(self, extractor: EntityExtractor):
        self.extractor = extractor

    def process_text(self, text: str, source: str = "unknown") -> Dict:
        """处理文本，构建知识图谱数据"""
        entities, relations = self.extractor.extract(text)

        return {
            "source": source,
            "entities": entities,
            "relations": relations,
            "stats": {
                "entity_count": len(entities),
                "relation_count": len(relations)
            }
        }

    def process_note(self, note_path: str) -> Dict:
        """处理Obsidian笔记"""
        from obsidian_reader import read_note

        note = read_note(note_path)
        if isinstance(note, dict):
            return self.process_text(note['content'], note['title'])

        return {"error": str(note)}


# 测试
if __name__ == "__main__":
    API_KEY = "sk-mxeazmrzuedrvuhjavjcfvccmmdtrxqicdegbgljvznnsqpm"

    extractor = EntityExtractor(API_KEY)

    # 测试文本
    test_text = """
    人工智能是计算机科学的一个分支，致力于开发能够执行通常需要人类智能的任务的系统。
    机器学习是人工智能的一个子领域，专注于开发能够从数据中学习的算法。
    深度学习是机器学习的一个分支，使用多层神经网络进行特征学习。
    ChatGPT是由OpenAI开发的大型语言模型，基于GPT架构。
    """

    entities, relations = extractor.extract(test_text)

    print("实体:")
    for e in entities:
        print(f"  - {e['name']} ({e['type']})")

    print("\n关系:")
    for r in relations:
        print(f"  - {r['source']} --[{r['type']}]--> {r['target']}")
