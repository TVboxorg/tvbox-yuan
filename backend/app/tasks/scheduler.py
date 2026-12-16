import asyncio
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from ..database import SessionLocal
from ..models.source import Source, SourceStatus
from ..services.monitor_service import check_source
from ..models.monitor_log import CheckType
from ..config import settings

scheduler = BackgroundScheduler()


def auto_monitor_sources():
    """每日全量健康检查（同步包装，避免在无事件循环时 AsyncIOScheduler 不触发）。"""
    db = SessionLocal()
    try:
        sources = db.query(Source).filter(
            Source.is_public == True,
            Source.review_status == "approved",
        ).all()
        for source in sources:
            try:
                asyncio.run(check_source(db, source, CheckType.AUTO))
            except Exception as e:
                print(f"监测直播源 {source.id} 失败: {e}")
    finally:
        db.close()


def start_scheduler():
    scheduler.add_job(auto_monitor_sources,
                      trigger=IntervalTrigger(hours=settings.MONITOR_INTERVAL_HOURS),
                      id="auto_monitor", replace_existing=True)
    scheduler.start()
    print("定时任务已启动（每日健康检查）")


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
