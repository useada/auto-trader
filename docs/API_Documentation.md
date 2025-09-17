# Auto Trader API 文档

## 概述

这是一个基于 Flask 的自动化交易系统 API，提供交易操作接口，支持用户认证、订单管理、持仓查询等功能。

### 基本信息

- **基础URL**: `http://localhost:5000`
- **认证方式**: JWT Token
- **响应格式**: JSON

---

## 认证

### 1. 用户登录

**POST** `/api/auth/login`

登录获取访问令牌

**请求体**:
```json
{
  "username": "string",
  "password": "string"
}
```

**默认用户**:
- 管理员: `admin` / `admin123`
- 交易员: `trader` / `trader123`

**响应**:
```json
{
  "success": true,
  "token": "JWT_TOKEN",
  "user": {
    "username": "string",
    "role": "string"
  }
}
```

**错误响应**:
- `400`: 用户名和密码必填
- `401`: 凭证无效

---

### 2. 验证令牌

**GET** `/api/auth/verify`

验证当前令牌有效性

**请求头**:
```
Authorization: Bearer JWT_TOKEN
```

**响应**:
```json
{
  "success": true,
  "user": {
    "username": "string",
    "role": "string"
  }
}
```

---

## 交易操作

### 3. 下单

**POST** `/api/trade/place_order`

提交买入或卖出订单

**请求头**:
```
Authorization: Bearer JWT_TOKEN
```

**请求体**:
```json
{
  "stock_code": "string",        // 股票代码
  "volume": "integer",           // 数量
  "price": "float",             // 价格
  "order_type": "string",       // "buy" 或 "sell"
  "price_type": "integer",      // 价格类型 (可选，默认FIX_PRICE)
  "strategy_name": "string",    // 策略名称 (可选)
  "order_remark": "string"      // 订单备注 (可选)
}
```

**响应**:
```json
{
  "success": true,
  "data": {
    // 交易系统返回的订单信息
  }
}
```

**错误响应**:
- `400`: 必填字段缺失或无效参数
- `503`: 交易连接未建立
- `500`: 内部服务器错误

---

### 4. 撤单

**POST** `/api/trade/cancel_order/<order_id>`

撤销指定订单

**请求头**:
```
Authorization: Bearer JWT_TOKEN
```

**路径参数**:
- `order_id`: 订单ID

**响应**:
```json
{
  "success": true,
  "data": {
    "cancel_result": "boolean"
  }
}
```

---

### 5. 查询订单

**GET** `/api/trade/orders`

获取订单列表

**请求头**:
```
Authorization: Bearer JWT_TOKEN
```

**查询参数**:
- `cancelable_only`: `true/false` (可选，是否只返回可撤销订单)

**响应**:
```json
{
  "success": true,
  "data": [
    {
      // 订单对象数组
    }
  ]
}
```

---

### 6. 查询成交记录

**GET** `/api/trade/trades`

获取成交记录

**请求头**:
```
Authorization: Bearer JWT_TOKEN
```

**响应**:
```json
{
  "success": true,
  "data": [
    {
      // 成交记录对象数组
    }
  ]
}
```

---

### 7. 查询持仓

**GET** `/api/trade/positions`

获取当前持仓信息

**请求头**:
```
Authorization: Bearer JWT_TOKEN
```

**响应**:
```json
{
  "success": true,
  "data": [
    {
      // 持仓对象数组
    }
  ]
}
```

---

### 8. 查询账户信息

**GET** `/api/trade/account`

获取账户资金信息

**请求头**:
```
Authorization: Bearer JWT_TOKEN
```

**响应**:
```json
{
  "success": true,
  "data": {
    "account_id": "string",
    "account_type": "integer",
    "account_type_name": "string",
    "cash": "float",
    "frozen_cash": "float",
    "market_value": "float",
    "total_asset": "float"
  }
}
```

---

## 系统接口

### 9. 健康检查

**GET** `/api/utils/health`

检查系统健康状态

**响应**:
```json
{
  "service": "healthy",
  "trader_connected": "boolean",
  "trader_registered": "boolean",
  "account_ready": "boolean"
}
```

或在交易器错误时:
```json
{
  "service": "healthy",
  "trader_error": "string"
}
```

---

## 错误码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 认证失败 |
| 403 | 权限不足 |
| 404 | 接口不存在 |
| 500 | 服务器内部错误 |
| 503 | 交易服务不可用 |

---

## 使用示例

### 1. 获取访问令牌

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### 2. 查询账户信息

```bash
curl -X GET http://localhost:5000/api/trade/account \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 3. 下买单

```bash
curl -X POST http://localhost:5000/api/trade/place_order \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "stock_code": "000001.SZ",
    "volume": 100,
    "price": 10.50,
    "order_type": "buy",
    "strategy_name": "manual_trade"
  }'
```

### 4. 查询当前持仓

```bash
curl -X GET http://localhost:5000/api/trade/positions \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## 注意事项

1. **认证**: 所有交易相关接口都需要 JWT 认证
2. **令牌有效期**: 24小时
3. **交易状态**: 进行交易操作前，确保交易器已连接并就绪
4. **价格类型**: 使用 xtconstant 中定义的价格类型常量
5. **错误处理**: 所有接口都有完整的错误处理机制

---

## 安全建议

1. 在生产环境中更改默认的 `SECRET_KEY`
2. 使用 HTTPS 协议
3. 定期更换用户密码
4. 限制 API 访问权限
5. 监控异常请求