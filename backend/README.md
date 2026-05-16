# WordMemory Backend

基于 FastAPI 的 WordMemory 后端服务。

## 技术栈

- **FastAPI** — 现代、高性能的 Python Web 框架
- **SQLAlchemy 2.0** — ORM 与数据库抽象层
- **Alembic** — 数据库迁移工具
- **Pydantic** — 数据校验与配置管理
- **python-jose** — JWT 令牌处理
- **pytest** — 测试框架

## 目录结构

```
app/
├── api/          # 路由层（HTTP endpoints）
│   ├── auth.py   # 认证相关接口：微信登录、Token 刷新、获取当前用户
│   └── deps.py   # 依赖注入：当前用户、可选用户
├── core/         # 核心模块
│   ├── config.py # 应用配置（Pydantic Settings）
│   └── security.py # JWT 令牌生成与校验
├── db/           # 数据库
│   └── base.py   # 引擎、Session、Base 模型
├── models/       # ORM 模型
│   └── user.py   # 用户模型
├── schemas/      # Pydantic 数据模型（请求/响应校验）
│   └── auth.py   # 认证相关 Schema
├── services/     # 业务服务层
│   └── wx_auth.py # 微信登录 code2session 服务
└── tests/        # 单元测试
    ├── conftest.py # pytest fixtures
    └── test_auth.py # 认证接口测试
```

## 快速开始

```bash
# 1. 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量（可选，使用默认配置可直接启动）
cp ../.env.example .env

# 4. 启动开发服务器
uvicorn app.main:app --reload
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/wx-login` | 微信登录（接收 code，返回 JWT） |
| POST | `/api/auth/refresh` | 刷新 Access Token |
| GET | `/api/auth/me` | 获取当前登录用户信息 |
| GET | `/health` | 服务健康检查 |

## 配置项

配置通过环境变量或 `.env` 文件读取，所有配置定义在 `app/core/config.py`：

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `PROJECT_NAME` | WordMemory API | 项目名称 |
| `VERSION` | 0.1.0 | API 版本 |
| `API_V1_STR` | /api | API 前缀 |
| `DATABASE_URL` | sqlite:///./wordmemory.db | 数据库连接地址 |
| `SECRET_KEY` | super-secret-key-change-in-production | JWT 密钥 |
| `ALGORITHM` | HS256 | JWT 算法 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 30 | Access Token 过期时间（分钟） |
| `REFRESH_TOKEN_EXPIRE_DAYS` | 7 | Refresh Token 过期时间（天） |
| `WX_APPID` | — | 微信小程序 AppID |
| `WX_SECRET` | — | 微信小程序 AppSecret |
| `WX_MOCK_MODE` | true | 微信登录 Mock 模式（开发调试） |

## 测试

```bash
pytest -v
```

测试覆盖场景：
- 首次微信登录创建用户
- 重复登录更新 `last_login_at`
- 不同 code 创建不同用户
- Token 刷新（正常/无效/错误类型）
- JWT 中间件（有效/无效/缺失 Token）

## 微信登录说明

后端支持两种微信登录模式：

1. **Mock 模式**（默认，`WX_MOCK_MODE=true`）
   - 无需真实微信凭证
   - 根据 code 生成确定性的 mock openid
   - 适用于本地开发与单元测试

2. **真实模式**（`WX_MOCK_MODE=false`）
   - 需要配置 `WX_APPID` 和 `WX_SECRET`
   - 调用微信 `jscode2session` 接口换取真实 openid

## 部署

推荐使用 Docker Compose 部署，详见项目根目录的 `docker-compose.yml` 和根目录 `README.md` 的部署章节。
