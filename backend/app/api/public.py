from fastapi import APIRouter, Query, Response, Depends
from fastapi.responses import PlainTextResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import Optional
from sqlalchemy import desc
from ..database import get_db
from ..models.source import Source, SourceStatus
from ..utils.parser import parse_m3u, parse_txt, parse_json
from ..services.source_service import get_source
from ..utils.mirror import public_source_url, upstream_source_url

router = APIRouter()


@router.get("/sources")
async def get_public_sources(
    format: Optional[str] = Query(None, regex="^(m3u|txt|json)$"),
    db: Session = Depends(get_db)
):
    """获取所有公开直播源（支持格式转换）"""
    sources = db.query(Source).filter(
        Source.is_public == True,
        Source.review_status == "approved",
        Source.status == SourceStatus.ACTIVE
    ).order_by(desc(Source.created_at)).all()
    
    if format == "m3u":
        # 转换为 M3U 格式
        m3u_content = "#EXTM3U\n"
        for source in sources:
            m3u_content += f"#EXTINF:-1,{source.title}\n"
            m3u_content += f"{public_source_url(source.source_url)}\n"
        return PlainTextResponse(content=m3u_content, media_type="application/vnd.apple.mpegurl")
    
    elif format == "txt":
        # 转换为 TXT 格式
        txt_content = ""
        for source in sources:
            txt_content += f"{source.title},{public_source_url(source.source_url)}\n"
        return PlainTextResponse(content=txt_content, media_type="text/plain")
    
    elif format == "json":
        # 转换为 JSON 格式
        json_data = {
            "sites": [
                {
                    "key": public_source_url(source.source_url),
                    "name": source.title,
                    "type": source.source_type
                }
                for source in sources
            ]
        }
        return JSONResponse(content=json_data)
    
    else:
        # 返回 JSON 列表
        return [
            {
                "id": source.id,
                "title": source.title,
                "description": source.description,
                "url": public_source_url(source.source_url),
                "type": source.source_type,
                "category": source.category,
                "speed_score": float(source.speed_score) if source.speed_score else 0,
                "license": source.license,
                "homepage": source.homepage,
                "channel_count": source.channel_count,
                "last_response_ms": source.last_response_ms,
                "last_check_at": source.last_check_at.isoformat() if source.last_check_at else None,
                "last_error": source.last_error,
                "upstream_url": upstream_source_url(source.source_url)
            }
            for source in sources
        ]


@router.get("/official")
async def get_official_sources(
    format: Optional[str] = Query(None, regex="^(m3u|txt|json)$"),
    db: Session = Depends(get_db)
):
    """获取官方推荐源（按速度排序，过滤不可用）"""
    sources = db.query(Source).filter(
        Source.is_official == True,
        Source.is_public == True,
        Source.review_status == "approved",
        Source.status == SourceStatus.ACTIVE
    ).order_by(desc(Source.speed_score)).all()
    
    if format == "m3u":
        m3u_content = "#EXTM3U\n"
        for source in sources:
            m3u_content += f"#EXTINF:-1,{source.title}\n"
            m3u_content += f"{public_source_url(source.source_url)}\n"
        return PlainTextResponse(content=m3u_content, media_type="application/vnd.apple.mpegurl")
    
    elif format == "txt":
        txt_content = ""
        for source in sources:
            txt_content += f"{source.title},{public_source_url(source.source_url)}\n"
        return PlainTextResponse(content=txt_content, media_type="text/plain")
    
    elif format == "json":
        json_data = {
            "sites": [
                {
                    "key": public_source_url(source.source_url),
                    "name": source.title,
                    "type": source.source_type,
                    "speed_score": float(source.speed_score) if source.speed_score else 0
                }
                for source in sources
            ]
        }
        return JSONResponse(content=json_data)
    
    else:
        return [
            {
                "id": source.id,
                "title": source.title,
                "description": source.description,
                "url": public_source_url(source.source_url),
                "type": source.source_type,
                "category": source.category,
                "speed_score": float(source.speed_score) if source.speed_score else 0,
                "license": source.license,
                "homepage": source.homepage,
                "channel_count": source.channel_count,
                "last_response_ms": source.last_response_ms,
                "last_check_at": source.last_check_at.isoformat() if source.last_check_at else None,
                "last_error": source.last_error,
                "upstream_url": upstream_source_url(source.source_url)
            }
            for source in sources
        ]


@router.get("/sources/{source_id}/m3u")
async def get_source_m3u(source_id: int, db: Session = Depends(get_db)):
    """获取指定源的 M3U 格式"""
    source = get_source(db, source_id)
    if not source or not source.is_public or source.review_status != "approved":
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    
    if source.source_type in ['m3u', 'm3u8']:
        # 直接返回原始内容
        return PlainTextResponse(content=public_source_url(source.source_url), media_type="application/vnd.apple.mpegurl")
    else:
        # 转换为 M3U 格式
        m3u_content = f"#EXTM3U\n#EXTINF:-1,{source.title}\n{public_source_url(source.source_url)}\n"
        return PlainTextResponse(content=m3u_content, media_type="application/vnd.apple.mpegurl")


@router.get("/sources/{source_id}/txt")
async def get_source_txt(source_id: int, db: Session = Depends(get_db)):
    """获取指定源的 TXT 格式"""
    source = get_source(db, source_id)
    if not source or not source.is_public or source.review_status != "approved":
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    
    if source.source_type == 'txt':
        return PlainTextResponse(content=public_source_url(source.source_url), media_type="text/plain")
    else:
        txt_content = f"{source.title},{public_source_url(source.source_url)}\n"
        return PlainTextResponse(content=txt_content, media_type="text/plain")


@router.get("/sources/{source_id}/json")
async def get_source_json(source_id: int, db: Session = Depends(get_db)):
    """获取指定源的 JSON 格式"""
    from fastapi.responses import JSONResponse
    source = get_source(db, source_id)
    if not source or not source.is_public or source.review_status != "approved":
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="直播源不存在")
    
    json_data = {
        "key": public_source_url(source.source_url),
        "name": source.title,
        "type": source.source_type,
        "description": source.description
    }
    return JSONResponse(content=json_data)

