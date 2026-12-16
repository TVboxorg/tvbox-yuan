import html
import re
from typing import Any


def sanitize_string(text: str, max_length: int = None) -> str:
    """清理字符串，防止 XSS"""
    if not text:
        return ""
    
    # 转义 HTML 特殊字符
    text = html.escape(text)
    
    # 限制长度
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text.strip()


def sanitize_url(url: str) -> str:
    """清理 URL"""
    if not url:
        return ""
    
    # 移除危险字符
    url = re.sub(r'[<>"\']', '', url)
    
    return url.strip()


def sanitize_tags(tags: list) -> list:
    """清理标签列表"""
    if not tags:
        return []
    
    sanitized = []
    for tag in tags:
        if isinstance(tag, str):
            tag = sanitize_string(tag, max_length=20)
            if tag:
                sanitized.append(tag)
    
    return sanitized[:10]  # 最多10个标签

