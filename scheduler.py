"""
定时任务调度器
自动采集→处理→存储到Obsidian
"""
import schedule
import time
import logging
from datetime import datetime
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collector import KnowledgeCollector
from obsidian_reader import search_notes, read_note

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('collector.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def job_collect_xiaohongshu():
    """采集小红书"""
    logger.info("=" * 50)
    logger.info("开始定时任务: 采集小红书")
    try:
        collector = KnowledgeCollector()
        collector.collect_from_source("xiaohongshu")
        logger.info("小红书采集完成")
    except Exception as e:
        logger.error(f"采集失败: {e}")


def job_collect_all():
    """采集所有来源"""
    logger.info("=" * 50)
    logger.info("开始定时任务: 采集所有来源")
    try:
        collector = KnowledgeCollector()
        sources = ['xiaohongshu']  # 可以添加更多来源
        for source in sources:
            try:
                collector.collect_from_source(source)
            except Exception as e:
                logger.error(f"采集 {source} 失败: {e}")
        logger.info("全部采集完成")
    except Exception as e:
        logger.error(f"采集任务失败: {e}")


def job_process_notes():
    """处理最近采集的笔记"""
    logger.info("=" * 50)
    logger.info("开始处理笔记")
    try:
        # 搜索最近采集的笔记
        results = search_notes("小红书")
        logger.info(f"找到 {len(results)} 篇相关笔记")

        for r in results[:3]:  # 处理最近3篇
            note = read_note(r['path'])
            if isinstance(note, dict):
                logger.info(f"处理笔记: {note['title']}")
                # 这里可以添加AI处理逻辑
                # 比如调用Copilot API进行总结
        logger.info("笔记处理完成")
    except Exception as e:
        logger.error(f"处理失败: {e}")


def job_daily_summary():
    """每日摘要"""
    logger.info("=" * 50)
    logger.info("生成每日摘要")
    try:
        # 列出今天采集的内容
        from pathlib import Path
        vault = Path("D:/项目文档/百草园/三味书屋/知识采集")
        today = datetime.now().strftime("%Y-%m-%d")

        notes_today = []
        for f in vault.glob("*.md"):
            if f.stat().st_mtime >= datetime.now().timestamp() - 86400:
                notes_today.append(f.stem)

        logger.info(f"今日采集: {len(notes_today)} 篇")
        for note in notes_today:
            logger.info(f"  - {note}")
    except Exception as e:
        logger.error(f"摘要生成失败: {e}")


def setup_schedule():
    """设置定时任务"""
    # 每小时采集一次小红书
    schedule.every(1).hours.do(job_collect_xiaohongshu)

    # 每天早上9点生成摘要
    schedule.every().day.at("09:00").do(job_daily_summary)

    # 每天下午2点处理笔记
    schedule.every().day.at("14:00").do(job_process_notes)

    logger.info("定时任务已设置:")
    logger.info("  - 每小时: 采集小红书")
    logger.info("  - 每天 09:00: 生成每日摘要")
    logger.info("  - 每天 14:00: 处理笔记")


def run_scheduler():
    """运行调度器"""
    setup_schedule()
    logger.info("调度器启动!")

    # 立即运行一次
    logger.info("立即执行一次采集...")
    job_collect_all()

    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='知识采集定时任务')
    parser.add_argument('--once', action='store_true', help='只运行一次')
    parser.add_argument('--daemon', action='store_true', help='后台运行')

    args = parser.parse_args()

    if args.once:
        # 只运行一次
        job_collect_all()
        job_daily_summary()
    else:
        # 持续运行
        run_scheduler()
