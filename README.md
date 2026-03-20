# 知识采集系统

## 系统架构

```
飞书/小红书 → 采集脚本 → Obsidian → Copilot AI分析 → 知识分享
```

## 文件说明

- `collector.py` - 采集主程序
- `feishu.py` - 飞书采集模块
- `xiaohongshu.py` - 小红书采集模块
- `obsidian_writer.py` - Obsidian写入模块
- `config.yaml` - 配置文件
- `.env` - 环境变量（API Keys）

## 配置步骤

### 1. 安装依赖
```bash
pip install requests beautifulsoup4 pyyaml python-dotenv
```

### 2. 配置环境变量
复制 `.env.example` 为 `.env` 并填写配置

### 3. 运行采集
```bash
python collector.py --source feishu
python collector.py --source xiaohongshu
```
