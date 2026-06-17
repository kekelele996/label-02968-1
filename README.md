# NBA 数据管理系统大作业

本项目符合"高端科技/现代极简"的视觉规范，前后端分离，使用 Docker 一键部署配置。完整实现了包含 JWT 鉴权的防越权功能以及针对 NBA 球员和球队的真实 CRUD 操作。

## 题目说明

> 给我做一个NBA数据管理系统大作业，要求包含前端后端，数据库，简单一点也可以，后端使用python来写，数据库自己写，数据你自己找，也可以模拟数据，但是一定要有数据库

## 技术栈

- **后端**: Python FastAPI + SQLite + SQLAlchemy + Passlib (Bcrypt) + python-jose (JWT) + pydantic-settings
- **前端**: Vue 3 + Vite + Tailwind CSS (Glassmorphism 毛玻璃/青蓝色调) + Pinia + Vue Router
- **部署**: Docker + Docker Compose + Nginx 反向代理

## 项目结构

```
├── backend/                # 后端服务 (FastAPI)
│   ├── config.py           # 配置管理（环境变量/密钥）
│   ├── main.py             # 主应用入口（日志/中间件/异常处理）
│   ├── deps.py             # 公共依赖（鉴权依赖注入）
│   ├── routers/            # 路由模块（按业务领域拆分）
│   │   ├── auth_router.py  # 认证路由（登录/注册/防爆破）
│   │   ├── players_router.py # 球员管理路由
│   │   └── teams_router.py # 球队管理路由
│   ├── auth.py             # JWT 鉴权逻辑
│   ├── models.py           # SQLAlchemy 数据模型（含级联删除策略）
│   ├── schemas.py          # Pydantic 数据校验模型（含位置枚举校验、密码复杂度校验）
│   ├── crud.py             # 数据库 CRUD 操作（支持局部更新）
│   ├── database.py         # 数据库连接配置
│   ├── data/               # 数据库文件目录（已 .gitignore 排除 .db）
│   ├── .env.example        # 环境变量配置模板
│   ├── Dockerfile          # 后端容器配置
│   └── requirements.txt    # Python 依赖
├── frontend/               # 前端应用 (Vue 3)
│   ├── src/
│   │   ├── api/            # Axios 请求封装
│   │   ├── views/          # 页面视图组件
│   │   ├── stores/         # Pinia 状态管理
│   │   └── router/         # 路由配置
│   ├── Dockerfile          # 前端容器配置（含 Nginx 反向代理）
│   └── vite.config.js      # Vite 构建配置
├── .env.example            # Docker Compose 环境变量模板
├── docker-compose.yml      # Docker 编排配置
└── README.md
```

## 启动指南

### 方式一：Docker 一键部署（推荐）

本项目已经过完整 Docker 容器化配置，确保宿主机装有 Docker 及 Docker Compose。克隆后需先按模板创建 `.env` 环境变量配置文件。

```bash
# 1. 按模板创建环境变量文件（首次使用必做）
cp .env.example .env
# 编辑 .env，将 SECRET_KEY 替换为你的自定义密钥（可通过 python -c "import secrets; print(secrets.token_hex(32))" 生成）

# 2. 构建并启动
docker-compose up --build -d
```

启动可能需要几分钟的时间以拉取并构建前后端镜像（已配置国内镜像加速源防卡死）。

> `.env` 文件已在 `.gitignore` 中排除，确保密钥不会被提交到版本库。可参考 `backend/.env.example` 模板了解所有可配置项。

---

### 方式二：本地开发运行

若希望在本地直接以 Uvicorn 运行后端（适用于开发调试场景）：

#### 1. 安装 Python 依赖

```bash
# 建议使用虚拟环境
python -m venv venv

# Windows 激活虚拟环境
venv\Scripts\activate

# macOS/Linux 激活虚拟环境
# source venv/bin/activate

# 安装依赖
pip install -r backend/requirements.txt
```

#### 2. 配置环境变量

在 `backend/` 目录下创建 `.env` 文件：

```bash
SECRET_KEY=你的自定义密钥
```

#### 3. 启动后端服务

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 4. 启动前端服务

```bash
cd frontend
npm install
npm run dev
```

---

### 环境变量说明

| 变量名         | 说明                          | 是否必填                                   |
| -------------- | ----------------------------- | ------------------------------------------ |
| `SECRET_KEY`   | JWT 签名密钥                  | ✅ 必填（已内置默认值）                    |
| `CORS_ORIGINS` | CORS 允许的源地址（逗号分隔） | 可选，默认 `localhost:8081,localhost:5173` |

> `.env` 文件不纳入版本管理，克隆后请按 `.env.example` 模板创建。生产环境必须使用高强度随机密钥。

## 服务地址

- **前端 Web 界面**: [http://localhost:8081](http://localhost:8081)
- **后端 API 服务**: [http://localhost:8000](http://localhost:8000)
  - API 文档 (Swagger UI): [http://localhost:8000/docs](http://localhost:8000/docs)

_(注意: 生产环境中确保以上端口未被其他服务占用)_

## 测试账号

为方便直接预览系统，我们在首次启动后端时会自动进行数据库表初始化，并注入以下初始化种子数据：

- **账号**: `admin`
- **密码**: `Admin@2024!`

系统会预先注入几支经典球队（如 Lakers, Warriors）及其部分核心球员。您可以使用此管理员账号正常登录，并进行增、删、改、查等所有管理操作。

## 安全策略

- **密码复杂度校验**：注册账号时密码必须满足最少 8 位，且包含大小写字母、数字和特殊字符
- **登录防爆破**：同一用户名连续登录失败 5 次后，将被锁定 5 分钟，有效防止暴力破解
- **JWT 密钥安全**：密钥通过 `.env` 环境变量文件注入，不存在硬编码默认值；`.env` 已纳入 `.gitignore`，确保密钥不入仓
