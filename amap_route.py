#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高德地图路径规划工具
支持自然语言查询两个地点之间的距离、驾车时间
"""

import json
import sys
import os
import re
from urllib.parse import quote, urlencode
from urllib.request import urlopen, Request

# 高德 API Key (通过环境变量 AMAP_API_KEY 配置)
AMAP_API_KEY = os.getenv('AMAP_API_KEY')
if not AMAP_API_KEY:
    raise ValueError("请设置环境变量 AMAP_API_KEY")
API_BASE = 'https://restapi.amap.com/v3'


def geocode(address, city='上海'):
    """
    地理编码：将地址转换为经纬度
    """
    url = f"{API_BASE}/geocode/geo"
    params = {
        'address': address,
        'city': city,
        'key': AMAP_API_KEY,
        'output': 'json'
    }
    url = f"{url}?{urlencode(params)}"

    try:
        req = Request(url)
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))

        if data['status'] == '1' and data['count'] != '0':
            location = data['geocodes'][0]['location']
            return location, data['geocodes'][0].get('formatted_address', address)
        else:
            return None, None
    except Exception as e:
        print(f"地理编码失败: {e}", file=sys.stderr)
        return None, None


def driving_route(origin, destination, strategy=0, extensions='base'):
    """
    驾车路径规划
    """
    url = f"{API_BASE}/direction/driving"
    params = {
        'origin': origin,
        'destination': destination,
        'strategy': strategy,
        'extensions': extensions,
        'key': AMAP_API_KEY,
        'output': 'json'
    }
    url = f"{url}?{urlencode(params)}"

    try:
        req = Request(url)
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))

        if data['status'] == '1' and data['count'] != '0':
            return data['route']['paths'][0]
        else:
            return None
    except Exception as e:
        print(f"路径规划失败: {e}", file=sys.stderr)
        return None


def format_duration(seconds):
    """格式化时间"""
    minutes = int(seconds) // 60
    hours = minutes // 60
    mins = minutes % 60
    if hours > 0:
        return f"{hours}小时{mins}分钟"
    else:
        return f"{mins}分钟"


def format_distance(meters):
    """格式化距离"""
    meters = float(meters)
    km = meters / 1000
    if km >= 1:
        return f"{km:.1f}公里"
    else:
        return f"{int(meters)}米"


def parse_natural_query(query):
    """
    解析自然语言查询
    支持：
    - "A到B要多久"
    - "从A到B距离多远"
    - "A到B"
    """
    patterns = [
        r'(?:从|)(.+?)(?:到|至)(.+?)(?:要多久|距离|多远|时间|)$',
        r'(.+?)(?:到|至)(.+?)(?:要多久|距离|多远|时间|)$',
        r'(.+?)(?:到|至)(.+?)$',
    ]

    for pattern in patterns:
        match = re.match(pattern, query.strip())
        if match:
            return match.group(1).strip(), match.group(2).strip()

    return None, None


def route_planning(origin, destination, city='上海', strategy=0):
    """
    路径规划主函数
    """
    # 地理编码
    origin_coord, origin_full = geocode(origin, city)
    if not origin_coord:
        return f"❌ 找不到起点：{origin}"

    dest_coord, dest_full = geocode(destination, city)
    if not dest_coord:
        return f"❌ 找不到终点：{destination}"

    # 路径规划
    route = driving_route(origin_coord, dest_coord, strategy, 'all')
    if not route:
        return f"❌ 无法规划从 {origin} 到 {destination} 的路线"

    # 格式化输出
    distance = format_distance(route['distance'])
    duration = format_duration(route['duration'])
    tolls = route.get('tolls', 0)
    lights = route.get('traffic_lights', 0)

    output = []
    output.append(f"📍 {origin_full} → {dest_full}")
    output.append(f"🚗 距离：{distance}")
    output.append(f"⏱️  预计时间：{duration}")

    if lights:
        output.append(f"🚦 红绿灯：{lights}个")

    if tolls and float(tolls) > 0:
        output.append(f"💰 过路费：{tolls}元")

    # 主要道路
    if 'steps' in route:
        roads = set()
        for step in route['steps']:
            if 'road' in step and step['road']:
                roads.add(step['road'])
        if roads:
            main_roads = list(roads)[:3]
            if len(roads) > 3:
                main_roads.append("...")
            output.append(f"🛣️  主要道路：{', '.join(main_roads)}")

    return '\n'.join(output)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("用法:")
        print("  python amap_route.py <起点> <终点> [城市] [策略]")
        print("")
        print("示例:")
        print("  python amap_route.py 光启园 公园海德 上海")
        print("  python amap_route.py 虹桥机场 浦东机场 上海 10")
        sys.exit(1)

    origin = sys.argv[1]
    destination = sys.argv[2]
    city = sys.argv[3] if len(sys.argv) > 3 else '上海'
    strategy = int(sys.argv[4]) if len(sys.argv) > 4 else 0

    result = route_planning(origin, destination, city, strategy)
    print(result)
