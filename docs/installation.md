# 📦 安装指南

## 🎯 系统要求

- **操作系统**: Windows 10/11
- **Python**: 3.8 或更高版本
- **迅投 QMT**: 已安装并配置
- **内存**: 最少 4GB RAM
- **存储**: 最少 1GB 可用空间

## 🛠️ 环境准备

### 1. 安装 Python

```bash
# 检查 Python 版本
python --version

# 如果未安装，请从官网下载: https://www.python.org/downloads/
```

### 2. 安装迅投 QMT

1. 下载并安装迅投 QMT 交易终端
2. 确保安装路径正确（默认：`C:\gj_trader\userdata_mini`）
3. 配置交易账户和权限

### 3. 克隆项目

```bash
git clone <your-repo-url>
cd auto-trader
```

## 📦 安装依赖

### 方法一：使用 requirements.txt

```bash
# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 方法二：手动安装

```bash
pip install Flask==2.3.3
pip install PyJWT==2.8.0
pip install xtquant==1.0.0
pip install terminaltables3==0.5.0
pip install python-dotenv==1.0.0
```

## ⚙️ 环境配置

### 1. 创建环境变量文件

在项目根目录创建 `.env` 文件：

```env
# Flask 配置
SECRET_KEY=your-very-secure-secret-key-here
FLASK_ENV=development
FLASK_DEBUG=True

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=logs/trading.log

# 迅投 QMT 配置
QMT_PATH=C:\gj_trader\userdata_mini
QMT_ACCOUNT_ID=你的账户ID
QMT_ACCOUNT_TYPE=STOCK
```

### 2. 修改配置文件

编辑 `config.py` 文件：

```python
# QMT安装路径 - 根据实际情况修改
QMT_PATH = "C:\\gj_trader\\userdata_mini"

# 资金账号 - 替换为你的实际账号
QMT_ACCOUNT_ID = "你的账户ID"

# 账户类型 - 不要修改
QMT_ACCOUNT_TYPE = "STOCK"
```

### 3. 创建日志目录

```bash
mkdir logs
```

## 🔧 验证安装

### 1. 测试 Python 依赖

```bash
python -c "import flask, jwt, xtquant; print('所有依赖安装成功')"
```

### 2. 测试配置文件

```bash
python -c "import config; print('配置文件加载成功')"
```

### 3. 启动服务测试

```bash
python xt_trade_hub.py
```

如果看到类似以下输出，说明安装成功：

```
Waiting for trader to connect...
Trader is ready. Starting Flask server...
 * Running on http://0.0.0.0:5000
Press CTRL+C to quit
```

## 🌐 访问服务

启动成功后，可以通过以下地址访问服务：

- **API 服务**: `http://localhost:5000`
- **健康检查**: `http://localhost:5000/api/health`

## 🚨 常见问题

### 问题1：ModuleNotFoundError: No module named 'xtquant'

**解决方案**:
```bash
# 确保 QMT 已正确安装
# 重新安装 xtquant
pip install xtquant==1.0.0
```

### 问题2：Connection refused to QMT terminal

**解决方案**:
1. 确保迅投 QMT 交易终端已启动
2. 检查 `QMT_PATH` 配置是否正确
3. 确认交易账户权限

### 问题3：Permission denied when accessing logs

**解决方案**:
```bash
# 创建日志目录并设置权限
mkdir logs
chmod 755 logs
```

## 🎉 安装完成

安装完成后，您可以：

1. 阅读 [API 文档](api-reference.md) 了解接口详情
2. 查看 [使用示例](usage-examples.md) 学习如何使用
3. 参考 [配置指南](configuration.md) 进行高级配置

---

## 📞 技术支持

如果安装过程中遇到问题，请：

1. 检查控制台错误信息
2. 查看日志文件 `logs/trading.log`
3. 确认所有依赖已正确安装
4. 验证 QMT 配置是否正确
