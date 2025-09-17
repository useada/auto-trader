# 自动交易系统 API 文档

## 📖 概述

这是一个基于 Flask 的自动交易系统 API 服务，提供了完整的证券交易功能，包括认证、下单、撤单、查询持仓和账户信息等操作。系统内部使用迅投 (xtquant/QMT) 进行实际的交易操作。

## ✨ 主要特性

- 🔐 **JWT 认证系统** - 安全的用户认证和授权
- 📊 **完整交易接口** - 买入、卖出、撤单、查询等操作
- 🛡️ **权限管理** - 管理员和交易员角色分离
- 📈 **实时数据** - 账户信息、持仓、订单和成交记录
- 🚨 **错误处理** - 完善的错误处理和日志记录
- 🔧 **易于部署** - 简单的安装和配置流程

## 🏗️ 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Client App    │    │   Flask API     │    │   xtquant/QMT   │
│                 │◄──►│                 │◄──►│   Trading API   │
│  (Web/Mobile)   │    │  (flask_api.py) │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 文档结构

```
docs/
├── README.md              # 本文档
├── installation.md        # 安装指南
├── api-reference.md      # API 接口文档
├── usage-examples.md      # 使用示例
├── configuration.md       # 配置指南
└── troubleshooting.md    # 故障排除
```

## 🚀 快速开始

1. **阅读安装指南**: [Installation Guide](installation.md)
2. **配置系统**: [Configuration Guide](configuration.md)
3. **查看 API 文档**: [API Reference](api-reference.md)
4. **参考使用示例**: [Usage Examples](usage-examples.md)
5. **遇到问题**: [Troubleshooting](troubleshooting.md)

## 📞 技术支持

如需技术支持或遇到问题，请：

1. 查阅本文档和相关指南
2. 检查系统日志输出
3. 确认配置文件设置
4. 联系开发团队

---

*⚠️ **免责声明**: 本程序仅供学习交流使用，在实盘使用本程序造成的投资上(不仅限于)的任何损失与程序作者无任何关系。*