#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高德地图高级行程规划
支持多目的地规划、时间估算、多策略对比
"""

import json
import sys
import os
from urllib.parse import quote, urlencode
from urllib.request import urlopen, Request

# 高德 API Key (通过环境变量 AMAP_API_KEY 配置)
AMAP_API_KEY = os.getenv('AMAP_API_KEY')
if not AMAP_API_KEY:
    raise ValueError("请设置环境变量 AMAP_API_KEY")
API_BASE = 'https://restapi.amap.com/v3'


def geocode(address, city='上海'):
    """地理编码"""
    url = f"{API_BASE}/geocode/geo"
    params = {'address': address, 'city': city, 'key': AMAP_API_KEY, 'output': 'json'}
    url = f"{url}?{urlencode(params)}"

    try:
        req = Request(url)
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))

        if data['status'] == '1' and data['count'] != '0':
            loc = data['geocodes'][0]['location']
            name = data['geocodes'][0].get('formatted_address', address)
            return loc, name
        return None, None
    except Exception:
        return None, None


def driving_route(origin, destination, strategy=0, extensions='base'):
    """驾车路径规划"""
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
        return None
    except Exception:
        return None


def format_duration(seconds):
    """格式化时间"""
    minutes = int(seconds) // 60
    hours = minutes // 60
    mins = minutes % 60
    if hours > 0:
        return f"{hours}小时{mins}分钟"
    return f"{mins}分钟"


def format_distance(meters):
    """格式化距离"""
    meters = float(meters)
    km = meters / 1000
    if km >= 1:
        return f"{km:.1f}公里"
    return f"{int(meters)}米"


def multi_waypoint_planning(waypoints, city='上海', strategy=0):
    """
    多途经点路径规划
    waypoints: 地点列表 [起点, 途经点1, 途经点2, ..., 终点]
    """
    if len(waypoints) < 2:
        return "❌ 至少需要两个地点"

    # 解析所有地点
    locations = []
    for i, addr in enumerate(waypoints):
        coord, name = geocode(addr, city)
        if not coord:
            return f"❌ 找不到第{i+1}个地点：{addr}"
        locations.append({'address': addr, 'name': name, 'coord': coord})

    # 构建 waypoints 参数
    if len(waypoints) > 2:
        wp_coords = ';'.join([loc['coord'] for loc in locations[1:-1]])
    else:
        wp_coords = ''

    # 调用路径规划
    url = f"{API_BASE}/direction/driving"
    params = {
        'origin': locations[0]['coord'],
        'destination': locations[-1]['coord'],
        'key': AMAP_API_KEY,
        'extensions': 'all',
        'output': 'json'
    }
    if wp_coords:
        params['waypoints'] = wp_coords
    params['strategy'] = strategy

    url = f"{url}?{urlencode(params)}"

    try:
        req = Request(url)
        with urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))

        if data['status'] != '1' or data['count'] == '0':
            return "❌ 路径规划失败"

        route = data['route']['paths'][0]

        output = []
        output.append("🗺️ 多目的地行程规划")
        output.append("")

        # 总览
        total_dist = format_distance(route['distance'])
        total_time = format_duration(route['duration'])
        output.append(f"📍 行程：{locations[0]['name']}")
        for i in range(1, len(locations)-1):
            output.append(f"   → {locations[i]['name']}")
        output.append(f"   → {locations[-1]['name']}")
        output.append("")
        output.append(f"📊 总计：{total_dist}，预计 {total_time}")

        if route.get('traffic_lights'):
            output.append(f"🚦 红绿灯：{route['traffic_lights']}个")

        output.append("")

        # 简化版：只显示主要道路
        if 'steps' in route:
            roads = set()
            for step in route['steps']:
                if step.get('road'):
                    roads.add(step['road'])
            if roads:
                main_roads = list(roads)[:5]
                if len(roads) > 5:
                    main_roads.append("...")
                output.append("")
                output.append(f"🛣️ 主要道路：{', '.join(main_roads)}")

        return '\n'.join(output)

    except Exception as e:
        return f"❌ 规划失败：{e}"


def compare_strategies(origin, destination, city='上海'):
    """
    对比不同策略的路线
    """
    strategies = {
        0: "速度优先",
        4: "躲避拥堵",
        10: "综合推荐",
        13: "不走高速",
        14: "避免收费",
        19: "高速优先"
    }

    # 解析地点
    origin_coord, origin_name = geocode(origin, city)
    dest_coord, dest_name = geocode(destination, city)

    if not origin_coord or not dest_coord:
        return "❌ 地点解析失败"

    output = []
    output.append(f"🔍 路线策略对比：{origin_name} → {dest_name}")
    output.append("")

    results = []
    for strategy_id, strategy_name in strategies.items():
        route = driving_route(origin_coord, dest_coord, strategy_id, 'base')
        if route:
            results.append({
                'id': strategy_id,
                'name': strategy_name,
                'distance': format_distance(route['distance']),
                'time': format_duration(route['duration'])
            })

    if not results:
        return "❌ 无法获取路线"

    # 按时间排序
    results.sort(key=lambda x: x['time'])

    for i, r in enumerate(results, 1):
        marker = "⭐" if i == 1 else "  "
        output.append(f"{marker} {r['name']}")
        output.append(f"   距离：{r['distance']} | 时间：{r['time']}")

    return '\n'.join(output)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("用法:")
        print("  多途经点规划：python amap_planning.py plan <地点1> <地点2> [地点3...]")
        print("  策略对比：python amap_planning.py compare <起点> <终点>")
        print("")
        print("示例:")
        print("  python amap_planning.py plan 人民广场 陆家嘴 外滩")
        print("  python amap_planning.py compare 人民广场 虹桥机场")
        sys.exit(1)

    mode = sys.argv[1]

    if mode == 'plan':
        waypoints = sys.argv[2:]
        result = multi_waypoint_planning(waypoints, '上海', 0)
    elif mode == 'compare':
        if len(sys.argv) < 4:
            print("❌ 需要起点和终点")
            sys.exit(1)
        result = compare_strategies(sys.argv[2], sys.argv[3], '上海')
    else:
        print("❌ 未知模式，使用 'plan' 或 'compare'")
        sys.exit(1)

    print(result)
