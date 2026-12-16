import re
import json
from typing import List, Dict, Optional
from urllib.parse import urlparse


def parse_m3u(content: str) -> List[Dict[str, str]]:
    """解析 M3U/M3U8 格式"""
    lines = content.strip().split('\n')
    channels = []
    current_channel = {}
    
    for line in lines:
        line = line.strip()
        if line.startswith('#EXTINF:'):
            # 解析频道信息
            info_match = re.match(r'#EXTINF:(-?\d+)(?:\s+(.+))?', line)
            if info_match:
                duration = info_match.group(1)
                title = info_match.group(2) if info_match.group(2) else "Unknown"
                current_channel = {
                    'title': title,
                    'duration': duration,
                    'url': None
                }
        elif line and not line.startswith('#'):
            # URL 行
            if current_channel:
                current_channel['url'] = line
                channels.append(current_channel)
                current_channel = {}
    
    return channels


def parse_txt(content: str) -> List[Dict[str, str]]:
    """解析 TXT 格式（每行一个链接）"""
    lines = content.strip().split('\n')
    channels = []
    
    for line in lines:
        line = line.strip()
        if line and not line.startswith('#'):
            # 尝试解析格式：频道名,URL 或直接 URL
            if ',' in line:
                parts = line.split(',', 1)
                title = parts[0].strip()
                url = parts[1].strip()
            else:
                title = "Channel"
                url = line
            
            channels.append({
                'title': title,
                'url': url
            })
    
    return channels


def parse_json(content: str) -> List[Dict[str, str]]:
    """解析 JSON 格式"""
    try:
        data = json.loads(content)
        channels = []
        
        # 支持多种 JSON 格式
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    channels.append({
                        'title': item.get('name') or item.get('title') or 'Channel',
                        'url': item.get('url') or item.get('address') or ''
                    })
        elif isinstance(data, dict):
            # TVBox 格式
            if 'sites' in data:
                for site in data.get('sites', []):
                    if 'key' in site and 'name' in site:
                        channels.append({
                            'title': site.get('name'),
                            'url': site.get('key')
                        })
            elif 'lives' in data:
                for live in data.get('lives', []):
                    channels.append({
                        'title': live.get('name') or 'Channel',
                        'url': live.get('url') or ''
                    })
        
        return channels
    except json.JSONDecodeError:
        return []


def extract_urls_from_content(content: str, source_type: str) -> List[str]:
    """从内容中提取所有 URL"""
    urls = []
    
    if source_type in ['m3u', 'm3u8']:
        channels = parse_m3u(content)
        urls = [ch['url'] for ch in channels if ch.get('url')]
    elif source_type == 'txt':
        channels = parse_txt(content)
        urls = [ch['url'] for ch in channels if ch.get('url')]
    elif source_type == 'json':
        channels = parse_json(content)
        urls = [ch['url'] for ch in channels if ch.get('url')]
    
    return urls


def is_valid_url(url: str) -> bool:
    """验证 URL 是否有效"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

