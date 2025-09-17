# ⚙️ 配置指南

## 📖 概述

本文档详细介绍了系统的各种配置选项，包括环境变量、配置文件、安全设置和性能优化。

## 📁 配置文件结构

```
auto-trader/
├── config.py              # 主配置文件
├── .env                   # 环境变量文件
├── flask_api.py           # Flask 应用配置
├── libs/logger.py         # 日志配置
└── requirements.txt       # 依赖配置
```

## 🔧 核心配置文件

### config.py

```python
"""
QMT配置文件
"""

# QMT安装路径 - 根据实际情况修改
QMT_PATH = "C:\\gj_trader\\userdata_mini"

# 资金账号 - 替换为你的实际账号
QMT_ACCOUNT_ID = "6000000001"

# 账户类型 - 不要修改
QMT_ACCOUNT_TYPE = "STOCK"

# 交易配置
TRADE_CONFIG = {
    "max_order_volume": 1000000,    # 单笔最大委托数量
    "max_order_amount": 5000000,   # 单笔最大委托金额
    "min_order_volume": 100,        # 单笔最小委托数量
    "default_price_type": 11,      # 默认价格类型 (11=限价)
}

# 风险控制
RISK_CONFIG = {
    "max_total_position": 10000000,  # 最大总持仓金额
    "max_single_position": 5000000, # 单个证券最大持仓金额
    "max_daily_loss": 100000,       # 最大日亏损限额
    "position_limit": 0.3,         # 单个证券持仓比例限制
}

# API 配置
API_CONFIG = {
    "request_timeout": 30,          # API 请求超时时间（秒）
    "max_retry_count": 3,           # 最大重试次数
    "retry_interval": 1,            # 重试间隔（秒）
}
```

## 🌍 环境变量配置

### .env 文件示例

```env
# ============================================================================
# 系统配置
# ============================================================================
SECRET_KEY=your-very-secure-secret-key-change-in-production
FLASK_ENV=development
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# ============================================================================
# 数据库配置
# ============================================================================
DB_URL=sqlite:///trading.db
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20

# ============================================================================
# 日志配置
# ============================================================================
LOG_LEVEL=INFO
LOG_FILE=logs/trading.log
LOG_MAX_SIZE=10485760  # 10MB
LOG_BACKUP_COUNT=5
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s

# ============================================================================
# 安全配置
# ============================================================================
JWT_SECRET_KEY=your-jwt-secret-key
JWT_EXPIRE_HOURS=24
JWT_ALGORITHM=HS256

# ============================================================================
# 迅投 QMT 配置
# ============================================================================
QMT_PATH=C:\gj_trader\userdata_mini
QMT_ACCOUNT_ID=6000000001
QMT_ACCOUNT_TYPE=STOCK

# ============================================================================
# 交易配置
# ============================================================================
MAX_ORDER_VOLUME=1000000
MAX_ORDER_AMOUNT=5000000
MIN_ORDER_VOLUME=100
DEFAULT_PRICE_TYPE=11

# ============================================================================
# 风险控制
# ============================================================================
MAX_TOTAL_POSITION=10000000
MAX_SINGLE_POSITION=5000000
MAX_DAILY_LOSS=100000
POSITION_LIMIT=0.3

# ============================================================================
# API 限制
# ============================================================================
RATE_LIMIT=100/hour
REQUEST_TIMEOUT=30
MAX_RETRY_COUNT=3
RETRY_INTERVAL=1
```

## 🔐 安全配置

### 1. 密钥管理

```python
# 生成安全的密钥
import secrets

# 生成 Flask Secret Key
flask_secret_key = secrets.token_hex(32)
print(f"Flask Secret Key: {flask_secret_key}")

# 生成 JWT Secret Key
jwt_secret_key = secrets.token_urlsafe(32)
print(f"JWT Secret Key: {jwt_secret_key}")
```

### 2. 用户权限配置

```python
# 用户角色权限配置
USER_ROLES = {
    "admin": {
        "permissions": [
            "read_account",
            "read_positions",
            "place_orders",
            "cancel_orders",
            "manage_users",
            "system_config"
        ]
    },
    "trader": {
        "permissions": [
            "read_account",
            "read_positions",
            "place_orders",
            "cancel_orders"
        ]
    },
    "viewer": {
        "permissions": [
            "read_account",
            "read_positions"
        ]
    }
}
```

### 3. IP 白名单配置

```python
# IP 白名单配置
IP_WHITELIST = [
    "127.0.0.1",        # 本地
    "192.168.1.0/24",   # 内网
    "10.0.0.0/8"        # 企业内网
]

# 检查 IP 白名单
def is_ip_allowed(ip_address):
    import ipaddress

    for allowed_ip in IP_WHITELIST:
        try:
            network = ipaddress.ip_network(allowed_ip, strict=False)
            if ipaddress.ip_address(ip_address) in network:
                return True
        except ValueError:
            if ip_address == allowed_ip:
                return True
    return False
```

## 📊 日志配置

### 1. 日志级别配置

```python
import logging

# 日志级别映射
LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}

# 设置日志级别
log_level = LOG_LEVELS.get(os.getenv("LOG_LEVEL", "INFO"), logging.INFO)
```

### 2. 日志格式配置

```python
# 日志格式配置
LOG_FORMATS = {
    "simple": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "detailed": "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s",
    "json": '{"time": "%(asctime)s", "name": "%(name)s", "level": "%(levelname)s", "message": "%(message)s"}'
}

# 选择日志格式
log_format = LOG_FORMATS.get(os.getenv("LOG_FORMAT", "simple"), LOG_FORMATS["simple"])
```

### 3. 日志文件配置

```python
# 日志文件配置
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": log_format
        },
        "json": {
            "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
            "fmt": "%(asctime)s %(name)s %(levelname)s %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": log_level,
            "formatter": "standard",
            "stream": "ext://sys.stdout"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": log_level,
            "formatter": "standard",
            "filename": "logs/trading.log",
            "maxBytes": int(os.getenv("LOG_MAX_SIZE", 10485760)),
            "backupCount": int(os.getenv("LOG_BACKUP_COUNT", 5))
        },
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "level": logging.ERROR,
            "formatter": "standard",
            "filename": "logs/error.log",
            "maxBytes": int(os.getenv("LOG_MAX_SIZE", 10485760)),
            "backupCount": int(os.getenv("LOG_BACKUP_COUNT", 5))
        }
    },
    "loggers": {
        "": {
            "handlers": ["console", "file", "error_file"],
            "level": log_level,
            "propagate": True
        }
    }
}
```

## 🚀 性能配置

### 1. Flask 配置优化

```python
# Flask 性能配置
class FlaskConfig:
    # 基础配置
    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    # 性能配置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB 最大请求大小
    PROPAGATE_EXCEPTIONS = True
    PRESERVE_CONTEXT_ON_EXCEPTION = False

    # 会话配置
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # 响应头配置
    SEND_FILE_MAX_AGE_DEFAULT = 3600  # 静态文件缓存时间

    # 数据库配置（如果使用）
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,
        "max_overflow": 20,
        "pool_timeout": 30,
        "pool_recycle": 3600
    }
```

### 2. 连接池配置

```python
# 连接池配置
CONNECTION_POOL_CONFIG = {
    "max_connections": 100,
    "min_connections": 10,
    "connection_timeout": 30,
    "connection_recycle": 3600,
    "pool_timeout": 30,
    "max_overflow": 20
}
```

### 3. 缓存配置

```python
# 缓存配置
CACHE_CONFIG = {
    "CACHE_TYPE": "RedisCache",
    "CACHE_REDIS_URL": "redis://localhost:6379/0",
    "CACHE_DEFAULT_TIMEOUT": 300,  # 5分钟
    "CACHE_KEY_PREFIX": "trading_api:"
}
```

## 🛡️ 风险控制配置

### 1. 交易限制配置

```python
# 交易限制配置
TRADING_LIMITS = {
    # 单笔交易限制
    "single_order": {
        "max_volume": 1000000,      # 最大数量
        "max_amount": 5000000,     # 最大金额
        "min_volume": 100,         # 最小数量
        "min_amount": 1000         # 最小金额
    },

    # 每日交易限制
    "daily_limits": {
        "max_orders": 1000,        # 最大订单数
        "max_volume": 10000000,     # 最大交易数量
        "max_amount": 50000000,    # 最大交易金额
        "max_loss": 1000000        # 最大亏损
    },

    # 持仓限制
    "position_limits": {
        "max_total_value": 100000000,  # 最大总持仓
        "max_single_value": 50000000,   # 单个证券最大持仓
        "max_concentration": 0.3        # 单个证券持仓比例
    }
}
```

### 2. 时间控制配置

```python
# 交易时间控制
TRADING_HOURS = {
    "stock": {
        "morning": {
            "start": "09:30:00",
            "end": "11:30:00"
        },
        "afternoon": {
            "start": "13:00:00",
            "end": "15:00:00"
        }
    },
    "futures": {
        "day": {
            "start": "09:00:00",
            "end": "15:00:00"
        },
        "night": {
            "start": "21:00:00",
            "end": "23:59:59"
        }
    }
}

# 检查是否在交易时间内
def is_trading_time(market_type="stock"):
    """检查是否在交易时间内"""
    now = datetime.now().time()

    if market_type not in TRADING_HOURS:
        return False

    hours = TRADING_HOURS[market_type]

    # 检查上午时段
    morning = hours.get("morning")
    if morning:
        start_time = datetime.strptime(morning["start"], "%H:%M:%S").time()
        end_time = datetime.strptime(morning["end"], "%H:%M:%S").time()
        if start_time <= now <= end_time:
            return True

    # 检查下午时段
    afternoon = hours.get("afternoon")
    if afternoon:
        start_time = datetime.strptime(afternoon["start"], "%H:%M:%S").time()
        end_time = datetime.strptime(afternoon["end"], "%H:%M:%S").time()
        if start_time <= now <= end_time:
            return True

    return False
```

## 📱 环境配置

### 1. 开发环境配置

```python
# development.py
class DevelopmentConfig:
    DEBUG = True
    TESTING = False

    # 开发环境数据库
    SQLALCHEMY_DATABASE_URI = "sqlite:///dev_trading.db"

    # 开发环境日志
    LOG_LEVEL = "DEBUG"
    LOG_FILE = "logs/dev_trading.log"

    # 开发环境缓存
    CACHE_TYPE = "SimpleCache"

    # 开发环境安全设置
    SECRET_KEY = "dev-secret-key-not-for-production"
    JWT_SECRET_KEY = "dev-jwt-secret-key-not-for-production"
```

### 2. 生产环境配置

```python
# production.py
class ProductionConfig:
    DEBUG = False
    TESTING = False

    # 生产环境数据库
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    # 生产环境日志
    LOG_LEVEL = "WARNING"
    LOG_FILE = "logs/prod_trading.log"

    # 生产环境缓存
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = os.getenv("REDIS_URL")

    # 生产环境安全设置
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

    # 生产环境性能设置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    # 生产环境安全设置
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
```

### 3. 测试环境配置

```python
# testing.py
class TestingConfig:
    DEBUG = True
    TESTING = True

    # 测试环境数据库
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    # 测试环境日志
    LOG_LEVEL = "DEBUG"
    LOG_FILE = "logs/test_trading.log"

    # 测试环境缓存
    CACHE_TYPE = "SimpleCache"

    # 测试环境安全设置
    SECRET_KEY = "test-secret-key"
    JWT_SECRET_KEY = "test-jwt-secret-key"

    # 测试环境设置
    WTF_CSRF_ENABLED = False
```

## 🔍 监控配置

### 1. 健康检查配置

```python
# 健康检查配置
HEALTH_CHECK_CONFIG = {
    "check_interval": 60,  # 检查间隔（秒）
    "timeout": 10,         # 超时时间（秒）
    "checks": [
        "database",        # 数据库连接检查
        "trader",          # 交易连接检查
        "memory",          # 内存使用检查
        "disk"            # 磁盘空间检查
    ]
}
```

### 2. 指标收集配置

```python
# 指标收集配置
METRICS_CONFIG = {
    "enabled": True,
    "interval": 60,  # 收集间隔（秒）
    "metrics": [
        "api_requests",      # API 请求次数
        "api_response_time",  # API 响应时间
        "trading_volume",     # 交易量
        "system_load",        # 系统负载
        "memory_usage",       # 内存使用
        "disk_usage"         # 磁盘使用
    ]
}
```

## 🚨 配置验证

### 1. 配置文件验证

```python
def validate_config():
    """验证配置文件"""
    errors = []

    # 检查必填项
    required_configs = [
        "SECRET_KEY",
        "QMT_PATH",
        "QMT_ACCOUNT_ID"
    ]

    for config in required_configs:
        if not os.getenv(config):
            errors.append(f"Missing required config: {config}")

    # 检查路径是否存在
    qmt_path = os.getenv("QMT_PATH")
    if qmt_path and not os.path.exists(qmt_path):
        errors.append(f"QMT path does not exist: {qmt_path}")

    # 检查端口是否可用
    port = int(os.getenv("FLASK_PORT", 5000))
    if not is_port_available(port):
        errors.append(f"Port {port} is already in use")

    return errors

def is_port_available(port):
    """检查端口是否可用"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("0.0.0.0", port))
        return True
    except:
        return False
    finally:
        sock.close()
```

### 2. 运行时配置检查

```python
def runtime_config_check():
    """运行时配置检查"""
    warnings = []

    # 检查内存使用
    import psutil
    memory = psutil.virtual_memory()
    if memory.percent > 80:
        warnings.append(f"High memory usage: {memory.percent}%")

    # 检查磁盘空间
    disk = psutil.disk_usage('/')
    if disk.percent > 80:
        warnings.append(f"Low disk space: {disk.percent}% used")

    # 检查交易连接状态
    trader = Trader.get_instance()
    if not trader.is_ready():
        warnings.append("Trader is not ready")

    return warnings
```

## 📝 配置最佳实践

### 1. 安全最佳实践

```python
# 安全配置检查清单
SECURITY_CHECKLIST = {
    "secret_key_length": lambda key: len(key) >= 32,
    "jwt_key_length": lambda key: len(key) >= 32,
    "password_complexity": lambda pwd: len(pwd) >= 8,
    "tls_enabled": lambda: os.getenv("TLS_ENABLED") == "true",
    "https_only": lambda: os.getenv("FLASK_ENV") == "production"
}
```

### 2. 性能优化建议

```python
# 性能优化建议
PERFORMANCE_TIPS = [
    "启用 Gzip 压缩",
    "配置 CDN 缓存静态资源",
    "使用 Redis 缓存频繁访问的数据",
    "启用数据库连接池",
    "配置合理的超时时间",
    "监控 API 响应时间",
    "定期清理日志文件",
    "使用异步处理长时间任务"
]
```

---

## 🔗 相关链接

- [安装指南](installation.md)
- [API 文档](api-reference.md)
- [使用示例](usage-examples.md)
- [故障排除](troubleshooting.md)