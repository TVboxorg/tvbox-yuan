import asyncio
import subprocess
import httpx
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from urllib.parse import urlparse
from decimal import Decimal
from ..models.source import Source
from ..models.speed_test import SpeedTest
from ..utils.parser import extract_urls_from_content


async def ping_host(host: str, count: int = 3) -> Optional[int]:
    """Ping 主机获取延迟"""
    try:
        # 使用 ping 命令
        result = subprocess.run(
            ['ping', '-c', str(count), host],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            # 解析输出获取平均延迟
            lines = result.stdout.split('\n')
            for line in lines:
                if 'avg' in line.lower() or '平均' in line:
                    # 提取延迟值（毫秒）
                    import re
                    match = re.search(r'(\d+\.?\d*)\s*ms', line)
                    if match:
                        return int(float(match.group(1)))
        return None
    except:
        return None


async def test_http_response_time(url: str, timeout: int = 10) -> Optional[int]:
    """测试 HTTP 响应时间"""
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            start_time = datetime.now()
            await client.head(url, follow_redirects=True)
            end_time = datetime.now()
            return int((end_time - start_time).total_seconds() * 1000)
    except:
        return None


def calculate_speed_score(ping_latency: Optional[int], http_response_time: Optional[int]) -> Decimal:
    """计算综合速度评分"""
    score = Decimal('0.0')
    
    if ping_latency is not None:
        # Ping 延迟评分（越低越好，满分 50）
        if ping_latency < 50:
            score += Decimal('50')
        elif ping_latency < 100:
            score += Decimal('40')
        elif ping_latency < 200:
            score += Decimal('30')
        elif ping_latency < 500:
            score += Decimal('20')
        else:
            score += Decimal('10')
    
    if http_response_time is not None:
        # HTTP 响应时间评分（越低越好，满分 50）
        if http_response_time < 500:
            score += Decimal('50')
        elif http_response_time < 1000:
            score += Decimal('40')
        elif http_response_time < 2000:
            score += Decimal('30')
        elif http_response_time < 5000:
            score += Decimal('20')
        else:
            score += Decimal('10')
    
    return score


async def test_source_speed(db: Session, source: Source) -> SpeedTest:
    """测试直播源速度"""
    ping_latency = None
    http_response_time = None
    
    try:
        # 提取 URL
        if source.source_url.startswith(('http://', 'https://')):
            test_url = source.source_url
        else:
            urls = extract_urls_from_content(source.source_url, source.source_type.value)
            if not urls:
                raise ValueError("未找到有效的 URL")
            test_url = urls[0]
        
        # 解析域名
        parsed = urlparse(test_url)
        host = parsed.hostname
        
        # Ping 测试
        if host:
            ping_latency = await ping_host(host)
        
        # HTTP 响应时间测试
        http_response_time = await test_http_response_time(test_url)
        
        # 计算综合评分
        total_score = calculate_speed_score(ping_latency, http_response_time)
        
        # 创建速度测试记录
        speed_test = SpeedTest(
            source_id=source.id,
            ping_latency=ping_latency,
            http_response_time=http_response_time,
            total_score=total_score
        )
        
        # 更新直播源的速度评分
        source.speed_score = total_score
        
        db.add(speed_test)
        db.commit()
        db.refresh(speed_test)
        
        return speed_test
    except Exception as e:
        # 创建失败的测试记录
        speed_test = SpeedTest(
            source_id=source.id,
            ping_latency=ping_latency,
            http_response_time=http_response_time,
            total_score=Decimal('0.0')
        )
        db.add(speed_test)
        db.commit()
        return speed_test

