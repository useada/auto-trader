# 🔧 故障排除指南

## 📖 概述

本文档提供了系统使用过程中常见问题的诊断和解决方案。如果遇到问题，请首先查阅本文档。

## 🚨 常见错误及解决方案

### 1. 连接问题

#### ❌ 错误：ModuleNotFoundError: No module named 'xtquant'

**问题描述**：
```
Traceback (most recent call last):
  File "flask_api.py", line 10, in <module>
    from libs.trader import Trader
  File "libs\trader.py", line 15, in <module>
    from xtquant.xttrader import XtQuantTrader
ModuleNotFoundError: No module named 'xtquant'
```

**解决方案**：
```bash
# 1. 确认 QMT 已正确安装
# 检查 QMT 安装目录是否存在
dir "C:\gj_trader\userdata_mini"

# 2. 重新安装 xtquant 包
pip uninstall xtquant
pip install xtquant==1.0.0

# 3. 确保 QMT 环境变量已设置
set PYTHONPATH=%PYTHONPATH%;C:\gj_trader\userdata_mini

# 4. 重启系统后再次尝试
```

#### ❌ 错误：Connection refused to QMT terminal

**问题描述**：
```
无法连接到交易终端
Error: Trading connection not established
```

**解决方案**：
```bash
# 1. 确保 QMT 交易终端已启动
# 检查 QMT 进程是否运行
tasklist | findstr xt

# 2. 检查 QMT 配置
# 确认 config.py 中的路径配置正确
QMT_PATH = "C:\\gj_trader\\userdata_mini"

# 3. 检查账户配置
QMT_ACCOUNT_ID = "你的实际账户ID"
QMT_ACCOUNT_TYPE = "STOCK"

# 4. 重启 QMT 交易终端
```

### 2. 认证问题

#### ❌ 错误：Token is required

**问题描述**：
```json
{
    "error": "Token is required"
}
```

**解决方案**：
```bash
# 1. 首先获取 Token
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# 2. 在请求头中添加 Token
curl -X GET http://localhost:5000/api/account \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

#### ❌ 错误：Invalid or expired token

**问题描述**：
```json
{
    "error": "Invalid or expired token"
}
```

**解决方案**：
```bash
# 1. 重新登录获取新 Token
# Token 有效期为24小时，过期需要重新获取

# 2. 检查 Token 格式
# 确保使用 "Bearer " 前缀
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# 3. 检查 SECRET_KEY 配置
# 确保 .env 文件中的 SECRET_KEY 已正确设置
```

### 3. 交易问题

#### ❌ 错误：Trader not connected or ready

**问题描述**：
```json
{
    "error": "Trader not connected or ready"
}
```

**解决方案**：
```python
# 1. 检查连接状态
from libs.trader import Trader
trader = Trader.get_instance()
print(f"Connected: {trader.connected}")
print(f"Registered: {trader.registed}")

# 2. 手动启动交易器
if not trader.is_ready():
    trader.start()

    # 等待连接建立
    import time
    while not trader.is_ready():
        print("等待交易器连接...")
        time.sleep(1)

# 3. 检查 QMT 终端状态
# 确保 QMT 终端已登录且网络连接正常
```

#### ❌ 错误：Insufficient funds

**问题描述**：
```json
{
    "error": "资金不足"
}
```

**解决方案**：
```python
# 1. 查询账户资金
def check_account_balance():
    response = requests.get(
        "http://localhost:5000/api/account",
        headers={"Authorization": "Bearer YOUR_TOKEN"}
    )
    account = response.json()
    print(f"可用资金: {account['data']['cash']}")
    print(f"总资产: {account['data']['total_asset']}")

# 2. 调整下单金额
# 确保下单金额不超过可用资金
```

#### ❌ 错误：Order volume exceeds limit

**问题描述**：
```json
{
    "error": "委托数量超过限制"
}
```

**解决方案**：
```python
# 1. 检查股票交易单位
# A股最小交易单位为100股
min_volume = 100

# 2. 检查单笔最大限制
max_volume = 1000000  # 100万股

# 3. 调整委托数量
def adjust_volume(volume):
    # 调整为100的整数倍
    adjusted = (volume // 100) * 100
    return max(adjusted, min_volume)
```

### 4. 配置问题

#### ❌ 错误：Configuration file not found

**问题描述**：
```
FileNotFoundError: [Errno 2] No such file or directory: 'config.py'
```

**解决方案**：
```bash
# 1. 检查配置文件是否存在
dir config.py

# 2. 创建配置文件
# 参考 configuration.md 创建 config.py

# 3. 检查文件权限
# 确保应用程序有读取权限
```

#### ❌ 错误：Environment variable not set

**问题描述**：
```
KeyError: 'SECRET_KEY'
```

**解决方案**：
```bash
# 1. 创建 .env 文件
echo "SECRET_KEY=your-secret-key-here" > .env

# 2. 设置环境变量
set SECRET_KEY=your-secret-key-here

# 3. 检查环境变量
echo %SECRET_KEY%
```

## 🔍 诊断工具

### 1. 系统健康检查

```python
def system_health_check():
    """系统健康检查"""
    import psutil
    import requests

    results = {}

    # 1. 检查系统资源
    results['memory'] = {
        'used': psutil.virtual_memory().percent,
        'status': 'OK' if psutil.virtual_memory().percent < 80 else 'WARNING'
    }

    results['disk'] = {
        'used': psutil.disk_usage('/').percent,
        'status': 'OK' if psutil.disk_usage('/').percent < 80 else 'WARNING'
    }

    # 2. 检查 API 服务
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        results['api'] = {
            'status': 'OK',
            'response': response.json()
        }
    except Exception as e:
        results['api'] = {
            'status': 'ERROR',
            'error': str(e)
        }

    # 3. 检查交易连接
    try:
        from libs.trader import Trader
        trader = Trader.get_instance()
        results['trader'] = {
            'status': 'OK' if trader.is_ready() else 'ERROR',
            'connected': trader.connected,
            'registered': trader.registed
        }
    except Exception as e:
        results['trader'] = {
            'status': 'ERROR',
            'error': str(e)
        }

    return results

# 使用示例
health = system_health_check()
print("系统健康检查结果:")
for component, info in health.items():
    print(f"{component}: {info['status']}")
    if info['status'] != 'OK':
        print(f"  详情: {info.get('error', 'Unknown error')}")
```

### 2. 网络连接测试

```python
def network_connectivity_test():
    """网络连接测试"""
    import socket
    import requests

    tests = {}

    # 1. 测试端口连通性
    def test_port(host, port, timeout=5):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except:
            return False

    # 2. 测试本地端口
    tests['local_port_5000'] = {
        'status': 'OK' if test_port('localhost', 5000) else 'ERROR',
        'description': 'Flask API 服务端口'
    }

    # 3. 测试 API 响应
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        tests['api_response'] = {
            'status': 'OK' if response.status_code == 200 else 'ERROR',
            'response_time': response.elapsed.total_seconds()
        }
    except Exception as e:
        tests['api_response'] = {
            'status': 'ERROR',
            'error': str(e)
        }

    return tests

# 使用示例
network_tests = network_connectivity_test()
print("网络连接测试:")
for test, result in network_tests.items():
    print(f"{test}: {result['status']}")
    if result['status'] != 'OK':
        print(f"  错误: {result.get('error', 'Unknown error')}")
```

### 3. 日志分析工具

```python
def analyze_log_file(log_file_path):
    """日志分析工具"""
    import re
    from collections import Counter

    error_patterns = [
        r'ERROR',
        r'CRITICAL',
        r'Exception',
        r'Traceback',
        r'ConnectionError',
        r'TimeoutError'
    ]

    try:
        with open(log_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        analysis = {
            'total_lines': len(lines),
            'errors': 0,
            'warnings': 0,
            'error_types': Counter(),
            'recent_errors': []
        }

        for line in lines:
            # 统计错误和警告
            if 'ERROR' in line:
                analysis['errors'] += 1
            elif 'WARNING' in line:
                analysis['warnings'] += 1

            # 匹配错误模式
            for pattern in error_patterns:
                matches = re.findall(pattern, line, re.IGNORECASE)
                if matches:
                    analysis['error_types'][pattern] += 1

            # 收集最近的错误
            if any(error in line for error in ['ERROR', 'CRITICAL']):
                analysis['recent_errors'].append(line.strip())
                if len(analysis['recent_errors']) > 10:
                    analysis['recent_errors'].pop(0)

        return analysis

    except FileNotFoundError:
        return {'error': f'日志文件不存在: {log_file_path}'}
    except Exception as e:
        return {'error': f'分析日志文件时出错: {str(e)}'}

# 使用示例
log_analysis = analyze_log_file('logs/trading.log')
print("日志分析结果:")
print(f"总行数: {log_analysis['total_lines']}")
print(f"错误数: {log_analysis['errors']}")
print(f"警告数: {log_analysis['warnings']}")
print("错误类型分布:")
for error_type, count in log_analysis['error_types'].items():
    print(f"  {error_type}: {count}")
```

## 🛠️ 维护脚本

### 1. 服务重启脚本

```python
# restart_service.py
import subprocess
import time
import requests

def restart_service():
    """重启服务脚本"""
    print("开始重启服务...")

    # 1. 停止现有服务
    print("停止现有服务...")
    try:
        # 查找并停止 Python 进程
        subprocess.run(['taskkill', '/F', '/IM', 'python.exe', '/T'], check=False)
        time.sleep(3)
    except Exception as e:
        print(f"停止服务时出错: {e}")

    # 2. 启动新服务
    print("启动新服务...")
    try:
        # 启动 Flask 服务
        process = subprocess.Popen([
            'python', 'xt_trade_hub.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        # 等待服务启动
        time.sleep(10)

        # 检查服务状态
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            print("服务重启成功!")
            print(f"服务信息: {response.json()}")
        else:
            print("服务启动失败!")

    except Exception as e:
        print(f"启动服务时出错: {e}")

if __name__ == '__main__':
    restart_service()
```

### 2. 日志清理脚本

```python
# cleanup_logs.py
import os
import glob
import time
from datetime import datetime, timedelta

def cleanup_logs(log_dir='logs', days_to_keep=7):
    """清理过期日志文件"""
    print(f"开始清理 {days_to_keep} 天前的日志文件...")

    cutoff_date = datetime.now() - timedelta(days=days_to_keep)
    cleaned_count = 0
    total_size = 0

    # 查找所有日志文件
    log_files = glob.glob(os.path.join(log_dir, '*.log*'))

    for log_file in log_files:
        try:
            # 获取文件修改时间
            file_time = datetime.fromtimestamp(os.path.getmtime(log_file))

            if file_time < cutoff_date:
                # 获取文件大小
                file_size = os.path.getsize(log_file)
                total_size += file_size

                # 删除文件
                os.remove(log_file)
                cleaned_count += 1
                print(f"已删除: {log_file} ({file_size / 1024 / 1024:.2f} MB)")

        except Exception as e:
            print(f"删除文件 {log_file} 时出错: {e}")

    print(f"清理完成! 共删除 {cleaned_count} 个文件, 释放 {total_size / 1024 / 1024:.2f} MB 空间")

if __name__ == '__main__':
    cleanup_logs()
```

### 3. 性能监控脚本

```python
# monitor_performance.py
import psutil
import time
import requests
import json
from datetime import datetime

def monitor_performance(interval=60, duration=3600):
    """性能监控脚本"""
    print(f"开始性能监控，监控时长: {duration} 秒")

    start_time = time.time()
    end_time = start_time + duration

    performance_data = []

    while time.time() < end_time:
        try:
            # 收集系统指标
            metrics = {
                'timestamp': datetime.now().isoformat(),
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_percent': psutil.disk_usage('/').percent,
                'network_sent': psutil.net_io_counters().bytes_sent,
                'network_recv': psutil.net_io_counters().bytes_recv
            }

            # 测试 API 性能
            try:
                start_time_api = time.time()
                response = requests.get('http://localhost:5000/api/health', timeout=5)
                api_response_time = time.time() - start_time_api

                metrics['api_response_time'] = api_response_time
                metrics['api_status'] = 'OK' if response.status_code == 200 else 'ERROR'
            except Exception as e:
                metrics['api_response_time'] = None
                metrics['api_status'] = f'ERROR: {str(e)}'

            performance_data.append(metrics)

            # 显示当前状态
            print(f"[{metrics['timestamp']}] CPU: {metrics['cpu_percent']}%, "
                  f"Memory: {metrics['memory_percent']}%, "
                  f"API: {metrics['api_response_time']:.3f}s")

            # 保存到文件
            with open('performance_log.json', 'w') as f:
                json.dump(performance_data, f, indent=2)

        except Exception as e:
            print(f"收集性能数据时出错: {e}")

        time.sleep(interval)

    print("性能监控完成!")

if __name__ == '__main__':
    monitor_performance()
```

## 📞 获取技术支持

如果以上解决方案都无法解决问题，请按以下步骤获取技术支持：

### 1. 收集系统信息

```python
def collect_system_info():
    """收集系统信息"""
    import platform
    import psutil
    import sys

    info = {
        'platform': platform.platform(),
        'python_version': sys.version,
        'memory': psutil.virtual_memory()._asdict(),
        'disk': psutil.disk_usage('/')._asdict(),
        'cpu_count': psutil.cpu_count(),
        'processes': len(psutil.pids())
    }

    return info

# 使用示例
system_info = collect_system_info()
print("系统信息:")
for key, value in system_info.items():
    print(f"{key}: {value}")
```

### 2. 创建问题报告

```python
def create_issue_report():
    """创建问题报告"""
    report = {
        'timestamp': datetime.now().isoformat(),
        'system_info': collect_system_info(),
        'health_check': system_health_check(),
        'recent_errors': analyze_log_file('logs/trading.log').get('recent_errors', []),
        'user_description': input('请描述您遇到的问题: ')
    }

    # 保存报告
    with open('issue_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("问题报告已保存到 issue_report.json")
    return report

# 使用示例
# report = create_issue_report()
```

### 3. 联系方式

- **邮件支持**: support@example.com
- **在线文档**: [项目文档](docs/)
- **问题追踪**: [GitHub Issues](https://github.com/your-repo/issues)
- **社区论坛**: [开发者社区](https://community.example.com)

---

## 🔗 相关链接

- [安装指南](installation.md)
- [API 文档](api-reference.md)
- [使用示例](usage-examples.md)
- [配置指南](configuration.md)
