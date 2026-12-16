import httpx
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from ..models.source import Source, SourceStatus
from ..models.monitor_log import MonitorLog, CheckType, CheckStatus

MAX_BYTES = 8 * 1024 * 1024  # 只读前 8MB 计数，避免大列表拖垮检查


async def check_source(db: Session, source: Source, check_type: CheckType = CheckType.MANUAL) -> MonitorLog:
    """GET 源地址一次：记录可达性、响应时间、频道数（#EXTINF 计数）。失败不下架，只记录健康状态。"""
    url = source.source_url.strip()
    ok, ms, channels, error = False, None, None, None
    if not url.startswith(("http://", "https://")):
        error = "非 URL 型源，跳过检查"
    else:
        try:
            start = datetime.now()
            async with httpx.AsyncClient(timeout=20, follow_redirects=True,
                                         headers={"User-Agent": "tvbox-yuan-healthcheck/1.0"}) as client:
                async with client.stream("GET", url) as resp:
                    body = b""
                    async for chunk in resp.aiter_bytes():
                        body += chunk
                        if len(body) >= MAX_BYTES:
                            break
                    ms = int((datetime.now() - start).total_seconds() * 1000)
                    if resp.status_code < 400:
                        ok = True
                        channels = body.count(b"#EXTINF")
                    else:
                        error = f"HTTP {resp.status_code}"
        except Exception as e:
            error = f"{type(e).__name__}: {e}"[:400]
    log = MonitorLog(source_id=source.id, check_type=check_type,
                     status=CheckStatus.SUCCESS if ok else CheckStatus.FAILED,
                     http_response_time=ms, error_message=error)
    source.last_check_at = datetime.now()
    source.check_count = (source.check_count or 0) + 1
    if ok:
        source.success_count = (source.success_count or 0) + 1
        source.channel_count = channels
        source.last_error = None
        if source.review_status == "approved":
            source.status = SourceStatus.ACTIVE
    else:
        source.last_error = error
    source.last_response_ms = ms
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_monitor_logs(db: Session, source_id: int, limit: int = 50) -> List[MonitorLog]:
    return db.query(MonitorLog).filter(
        MonitorLog.source_id == source_id
    ).order_by(MonitorLog.checked_at.desc()).limit(limit).all()
