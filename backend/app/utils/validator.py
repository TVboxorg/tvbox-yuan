import re
import json
from typing import Optional
from .parser import parse_m3u, parse_txt, parse_json, is_valid_url


def validate_m3u(content: str) -> tuple[bool, Optional[str]]:
    """验证 M3U 格式"""
    if not content.strip():
        return False, "内容为空"
    
    # 检查是否包含 M3U 标识
    if not content.strip().startswith('#EXTM3U'):
        # 允许没有 #EXTM3U 头的格式
        pass
    
    # 尝试解析
    try:
        channels = parse_m3u(content)
        if not channels:
            return False, "未找到有效的频道"
        
        # 验证至少有一个有效的 URL
        valid_urls = [ch for ch in channels if ch.get('url') and is_valid_url(ch['url'])]
        if not valid_urls:
            return False, "未找到有效的 URL"
        
        return True, None
    except Exception as e:
        return False, f"解析错误: {str(e)}"


def validate_txt(content: str) -> tuple[bool, Optional[str]]:
    """验证 TXT 格式"""
    if not content.strip():
        return False, "内容为空"
    
    try:
        channels = parse_txt(content)
        if not channels:
            return False, "未找到有效的频道"
        
        valid_urls = [ch for ch in channels if ch.get('url') and is_valid_url(ch['url'])]
        if not valid_urls:
            return False, "未找到有效的 URL"
        
        return True, None
    except Exception as e:
        return False, f"解析错误: {str(e)}"


def validate_json(content: str) -> tuple[bool, Optional[str]]:
    """验证 JSON 格式"""
    if not content.strip():
        return False, "内容为空"
    
    try:
        data = json.loads(content)
        channels = parse_json(content)
        if not channels:
            return False, "未找到有效的频道数据"
        
        valid_urls = [ch for ch in channels if ch.get('url') and is_valid_url(ch['url'])]
        if not valid_urls:
            return False, "未找到有效的 URL"
        
        return True, None
    except json.JSONDecodeError as e:
        return False, f"JSON 格式错误: {str(e)}"
    except Exception as e:
        return False, f"解析错误: {str(e)}"


def validate_source_content(content: str, source_type: str) -> tuple[bool, Optional[str]]:
    """根据类型验证直播源内容"""
    if source_type in ['m3u', 'm3u8']:
        return validate_m3u(content)
    elif source_type == 'txt':
        return validate_txt(content)
    elif source_type == 'json':
        return validate_json(content)
    else:
        return False, f"不支持的类型: {source_type}"


def validate_source_url(url: str) -> tuple[bool, Optional[str]]:
    """验证直播源 URL"""
    if not url or not url.strip():
        return False, "URL 为空"
    
    if not is_valid_url(url):
        return False, "URL 格式无效"
    
    # 检查是否是支持的协议
    allowed_schemes = ['http', 'https', 'rtmp', 'rtsp']
    parsed = urlparse(url)
    if parsed.scheme not in allowed_schemes:
        return False, f"不支持的协议: {parsed.scheme}"
    
    return True, None

