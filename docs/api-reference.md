# 📚 API 接口文档

## 📖 概述

本文档详细描述了自动交易系统的所有 API 接口，包括请求格式、响应格式和错误处理。

## 🌐 基础信息

- **Base URL**: `http://localhost:5000`
- **Content-Type**: `application/json`
- **认证方式**: JWT Bearer Token
- **字符编码**: UTF-8

## 🔐 认证接口

### POST /api/auth/login

**描述**: 用户登录，获取 JWT 访问令牌

**请求参数**:
```json
{
    "username": "string",
    "password": "string"
}
```

**响应示例**:
```json
{
    "success": true,
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "username": "admin",
        "role": "admin"
    }
}
```

**错误响应**:
```json
{
    "error": "Username and password required"
}
```

**状态码**:
- `200`: 登录成功
- `400`: 参数错误
- `401`: 认证失败

---

### GET /api/auth/verify

**描述**: 验证 Token 有效性

**请求头**:
```
Authorization: Bearer <token>
```

**响应示例**:
```json
{
    "success": true,
    "user": {
        "username": "admin",
        "role": "admin"
    }
}
```

---

## 📊 交易接口

### POST /api/orders

**描述**: 下单（买入/卖出）

**请求头**:
```
Authorization: Bearer <token>
```

**请求参数**:
```json
{
    "stock_code": "000001.SZ",
    "volume": 100,
    "price": 10.50,
    "order_type": "buy",
    "price_type": 11,
    "strategy_name": "策略名称",
    "order_remark": "订单备注"
}
```

**参数说明**:
- `stock_code`: 股票代码（必填）
- `volume`: 交易数量（股数，不是手数）
- `price`: 交易价格
- `order_type`: `buy`（买入）或 `sell`（卖出）
- `price_type`: 价格类型（11=限价，5=市价）
- `strategy_name`: 策略名称（可选）
- `order_remark`: 订单备注（可选）

**响应示例**:
```json
{
    "success": true,
    "data": {
        "order_id": 123456,
        "account_id": "6000000001",
        "stock_code": "000001.SZ",
        "order_type": 0,
        "stock_volume": 100,
        "price": 10.50,
        "strategy_name": "策略名称"
    }
}
```

---

### POST /api/orders/{order_id}/cancel

**描述**: 撤销订单

**请求头**:
```
Authorization: Bearer <token>
```

**路径参数**:
- `order_id`: 订单ID

**响应示例**:
```json
{
    "success": true,
    "data": {
        "cancel_result": 0
    }
}
```

---

### GET /api/orders

**描述**: 查询订单列表

**请求头**:
```
Authorization: Bearer <token>
```

**查询参数**:
- `cancelable_only`: `true` 仅查询可撤销订单

**响应示例**:
```json
{
    "success": true,
    "data": [
        {
            "order_id": 123456,
            "account_id": "6000000001",
            "stock_code": "000001.SZ",
            "order_type": 0,
            "order_status": 2,
            "order_volume": 100,
            "traded_volume": 0,
            "price": 10.50,
            "order_time": 1642694400
        }
    ]
}
```

**订单状态说明**:
- `0`: 已报
- `1`: 已报待确认
- `2`: 已报成功
- `3`: 已撤单
- `4`: 部成已撤
- `5`: 部成
- `6`: 已成
- `7`: 废单
- `8`: 未知
- `9`: 待撤
- `10`: 待报
- `11`: 已确认待报
- `12`: 已报待撤
- `13`: 已成待撤
- `14`: 部成待撤
- `15`: 已废单

---

### GET /api/trades

**描述**: 查询成交记录

**请求头**:
```
Authorization: Bearer <token>
```

**响应示例**:
```json
{
    "success": true,
    "data": [
        {
            "traded_id": "123456789",
            "order_id": 123456,
            "account_id": "6000000001",
            "stock_code": "000001.SZ",
            "traded_volume": 100,
            "traded_price": 10.50,
            "traded_amount": 1050.00,
            "traded_time": 1642694400,
            "direction": 0
        }
    ]
}
```

---

### GET /api/positions

**描述**: 查询持仓信息

**请求头**:
```
Authorization: Bearer <token>
```

**响应示例**:
```json
{
    "success": true,
    "data": [
        {
            "stock_code": "000001.SZ",
            "volume": 1000,
            "available_volume": 800,
            "buy_volume": 1000,
            "sell_volume": 200,
            "market_value": 10500.00,
            "open_price": 10.00,
            "last_price": 10.50,
            "profit": 500.00,
            "profit_rate": 4.76
        }
    ]
}
```

**持仓字段说明**:
- `volume`: 总持仓数量
- `available_volume`: 可用数量
- `buy_volume`: 买入数量
- `sell_volume`: 卖出数量
- `market_value`: 市值
- `open_price`: 开仓价
- `last_price`: 最新价
- `profit`: 盈亏金额
- `profit_rate`: 盈亏比例

---

### GET /api/account

**描述**: 查询账户信息

**请求头**:
```
Authorization: Bearer <token>
```

**响应示例**:
```json
{
    "success": true,
    "data": {
        "account_id": "6000000001",
        "account_type": 2,
        "account_type_name": "股票",
        "cash": 50000.00,
        "frozen_cash": 1000.00,
        "market_value": 50000.00,
        "total_asset": 100000.00
    }
}
```

**账户字段说明**:
- `cash`: 可用资金
- `frozen_cash`: 冻结资金
- `market_value`: 持仓市值
- `total_asset`: 总资产

---

## 🔍 系统接口

### GET /api/health

**描述**: 系统健康检查

**响应示例**:
```json
{
    "service": "healthy",
    "trader_connected": true,
    "trader_registered": true,
    "account_ready": true
}
```

**状态说明**:
- `service`: 服务状态
- `trader_connected`: 交易连接状态
- `trader_registered`: 交易注册状态
- `account_ready`: 账户准备状态

---

## 🚨 错误处理

### 标准错误响应格式

```json
{
    "error": "错误描述信息"
}
```

### 常见错误码

| 状态码 | 错误类型 | 描述 |
|--------|----------|------|
| 400 | Bad Request | 请求参数错误 |
| 401 | Unauthorized | 未授权访问 |
| 403 | Forbidden | 权限不足 |
| 404 | Not Found | 接口不存在 |
| 500 | Internal Server Error | 服务器内部错误 |
| 503 | Service Unavailable | 服务不可用 |

### 具体错误场景

**Token 相关错误**:
- `Token is required`: 缺少访问令牌
- `Invalid or expired token`: 令牌无效或过期
- `Admin access required`: 需要管理员权限

**交易相关错误**:
- `Trader not connected or ready`: 交易系统未就绪
- `Trading connection not established`: 交易连接未建立
- `stock_code is required`: 缺少股票代码
- `order_type must be "buy" or "sell"`: 订单类型错误

---

## 🔄 认证流程

### 1. 获取 Token
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### 2. 使用 Token 访问受保护接口
```bash
curl -X GET http://localhost:5000/api/account \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 3. Token 刷新
Token 有效期为 24 小时，过期后需要重新登录获取新的 Token。

---

## 📝 注意事项

1. **Token 管理**: 请妥善保管 Token，避免泄露
2. **并发控制**: 避免频繁请求，注意接口调用频率
3. **数据同步**: 交易数据可能有延迟，以券商数据为准
4. **风险控制**: 实盘交易请谨慎，建议先在模拟环境测试
5. **系统维护**: 服务可能定期维护，请关注系统通知

---

## 🔗 相关链接

- [安装指南](installation.md)
- [使用示例](usage-examples.md)
- [配置指南](configuration.md)
- [故障排除](troubleshooting.md)