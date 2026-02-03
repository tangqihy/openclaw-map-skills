# 高德地图路径规划技能

已集成高德地图 API，支持自然语言路径查询和高级行程规划。

## 功能

### 1. 基本路径查询
查询两个地点之间的驾车距离和时间。

```bash
python skills/amap/amap_route.py <起点> <终点> [城市] [策略]
```

**示例：**
```bash
# 光启园到公园海德
python skills/amap/amap_route.py 光启园 公园海德 上海

# 人民广场到陆家嘴，不走高速
python skills/amap/amap_route.py 人民广场 陆家嘴 上海 13
```

**策略说明：**
- 0: 速度优先（默认）
- 1: 费用优先（不走收费）
- 4: 躲避拥堵
- 10: 综合推荐（躲避拥堵+时间优先）
- 13: 不走高速
- 14: 避免收费
- 19: 高速优先

### 2. 多途经点规划
规划经过多个地点的路线。

```bash
python skills/amap/amap_planning.py plan <地点1> <地点2> [地点3...]
```

**示例：**
```bash
# 人民广场 → 陆家嘴 → 外滩
python skills/amap/amap_planning.py plan 人民广场 陆家嘴 外滩
```

### 3. 策略对比
对比不同策略的路线效果。

```bash
python skills/amap/amap_planning.py compare <起点> <终点>
```

**示例：**
```bash
# 对比从人民广场到虹桥机场的各策略
python skills/amap/amap_planning.py compare 人民广场 虹桥机场
```

## API 配置

**需要配置高德地图 API Key**

1. 在 [高德开放平台](https://lbs.amap.com/) 注册并申请 Web 服务 API Key
2. 设置环境变量：

```bash
export AMAP_API_KEY=your_api_key_here
```

或者在项目中创建 `.env` 文件（参考 `.env.example`）：

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key
```

## 使用场景

- 自然语言查询距离和时间
- 行程规划（多个目的地）
- 对比不同出行策略
- 获取路线详情（主要道路、红绿灯等）
