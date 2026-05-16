# WordMemory

一个基于微信小程序 + FastAPI 的英语单词记忆辅助工具。

## 项目简介

WordMemory 是一个帮助用户高效记忆英语单词的开源项目。前端采用微信小程序，为用户提供便捷的移动端学习体验；后端基于 FastAPI 构建，提供高性能的 API 服务与数据管理。

## 功能特性

- **微信一键登录**：基于微信开放平台的授权登录，无需注册密码
- **JWT 双 Token 认证**：Access Token + Refresh Token 机制，安全且支持无感刷新
- **用户管理**：自动创建用户档案，记录登录时间与学习进度
- **Mock 开发模式**：后端内置微信登录 Mock，无需真实微信小程序凭证即可本地开发调试
- **RESTful API**：清晰、规范的 API 设计，易于扩展与维护

## 技术栈

### 前端

- [微信小程序](https://developers.weixin.qq.com/miniprogram/dev/framework/)

### 后端

| 技术 | 说明 |
|------|------|
| [FastAPI](https://fastapi.tiangolo.com/) | 现代、高性能 Python Web 框架 |
| [SQLAlchemy](https://www.sqlalchemy.org/) | ORM 数据库工具 |
| [Alembic](https://alembic.sqlalchemy.org/) | 数据库迁移管理 |
| [Pydantic](https://docs.pydantic.dev/) | 数据校验与设置管理 |
| [python-jose](https://github.com/mpdavis/python-jose) | JWT 令牌生成与校验 |
| [passlib](https://passlib.readthedocs.io/) | 密码哈希工具 |
| [httpx](https://www.python-httpx.org/) | 异步 HTTP 客户端 |
| [pytest](https://docs.pytest.org/) | 单元测试框架 |

### 数据库

- SQLite（开发环境，默认）
- PostgreSQL / MySQL（生产环境，通过配置 `DATABASE_URL` 切换）

## 项目结构

```
.
├── backend/          # FastAPI 后端服务
│   ├── app/          # 应用代码
│   │   ├── api/      # 路由层
│   │   ├── core/     # 核心配置与安全
│   │   ├── db/       # 数据库引擎与连接
│   │   ├── models/   # ORM 数据模型
│   │   ├── schemas/  # Pydantic 数据校验模型
│   │   ├── services/ # 业务服务层
│   │   └── tests/    # 单元测试
│   └── requirements.txt
├── miniprogram/      # 微信小程序前端（开发中）
└── docker-compose.yml
```

## 本地开发指南

### 环境要求

- Python 3.10+
- Node.js 18+（前端开发）
- 微信开发者工具

### 后端开发

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（可选，默认配置即可启动）
cp .env.example .env

# 启动服务
uvicorn app.main:app --reload
```

服务启动后访问：
- API 文档：http://127.0.0.1:8000/docs
- ReDoc：http://127.0.0.1:8000/redoc
- 健康检查：http://127.0.0.1:8000/health

### 运行测试

```bash
cd backend
pytest -v
```

### 微信小程序开发

```bash
# 使用微信开发者工具打开 miniprogram/ 目录
# 详见 miniprogram/README.md
```

## 部署指南

### Docker Compose 一键部署

```bash
# 复制并修改环境变量
cp .env.example .env
# 编辑 .env，设置生产环境配置

# 启动服务
docker compose up -d

# 查看日志
docker compose logs -f backend
```

### 手动部署

1. 克隆代码
2. 安装 Python 依赖：`pip install -r backend/requirements.txt`
3. 配置环境变量（参考 `.env.example`）
4. 执行数据库迁移（如有需要）
5. 使用 Gunicorn + Uvicorn 启动：
   ```bash
   gunicorn app.main:app -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
   ```

### 生产环境注意事项

- **务必修改 `SECRET_KEY`**：使用随机生成的强密钥
- **关闭 Mock 模式**：设置 `WX_MOCK_MODE=false` 并配置真实的 `WX_APPID` 和 `WX_SECRET`
- **使用 PostgreSQL/MySQL**：替换默认的 SQLite 数据库
- **启用 HTTPS**：微信小程序要求服务端使用 HTTPS
- **配置反向代理**：建议使用 Nginx 或 Caddy 作为反向代理

## 贡献指南

欢迎提交 Issue 和 Pull Request！请阅读 [CONTRIBUTING.md](./CONTRIBUTING.md) 了解详情。

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
