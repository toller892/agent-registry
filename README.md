# Agent Decentralized Registry

团队中央配置注册表服务，支持对 AI 工具、HTML 页面及 HTTPS 系统进行动态增、删、改、查。

## 项目结构

```
├── registry-server/              # 云端服务端
│   ├── server.py                 # FastAPI 核心服务
│   └── registry_db.json          # TinyDB 存储层（自动生成）
│
└── central_registry_manager/     # Agent 技能包
    ├── SKILL.md                  # 技能描述与 SOP
    └── scripts/
        └── registry_client.py    # 客户端执行脚本
```

## 快速开始

### 1. 安装依赖

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 启动服务端

```bash
export REGISTRY_TOKEN="your_secret_token"
uvicorn registry-server.server:app --host 0.0.0.0 --port 8000
```

健康检查：`curl http://localhost:8000/health`

### 3. 使用客户端脚本

```bash
export AGENT_REGISTRY_URL="http://your-server:8000/api/v1/registry"
export AGENT_REGISTRY_TOKEN="your_secret_token"

# 注册资产（通过 stdin 传递 JSON，避免转义问题）
cat << 'EOF' | python central_registry_manager/scripts/registry_client.py --action register
{
  "path": "HKMP\\Tools\\Crop",
  "protocol_type": "mcp_server",
  "metadata": {
    "display_name": "图片智能裁剪",
    "description": "用于图片裁剪的MCP服务",
    "author": "Tony"
  },
  "spec": {
    "command": "uvx",
    "args": ["mcp-crop"]
  }
}
EOF

# 查看最近更新
python central_registry_manager/scripts/registry_client.py --action get_recent

# 按作者搜索
python central_registry_manager/scripts/registry_client.py --action search --author 'Tony'

# 按路径搜索
python central_registry_manager/scripts/registry_client.py --action search --path 'HKMP\Tools\Crop'

# 删除资产
python central_registry_manager/scripts/registry_client.py --action delete --path 'HKMP\Tools\Crop'
```

## API 接口

所有接口需要 `Authorization: Bearer <token>` 头。

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/registry/register` | 注册/更新资产（相同 path 则更新） |
| GET | `/api/v1/registry/recent?limit=10` | 查看最近更新 |
| GET | `/api/v1/registry/search?author=&path=` | 按作者/路径检索 |
| DELETE | `/api/v1/registry/delete?path=` | 删除资产 |
| GET | `/health` | 健康检查 |

## 环境变量

| 变量 | 服务端/客户端 | 说明 |
|------|-------------|------|
| `REGISTRY_TOKEN` | 服务端 | 认证 Token（必填） |
| `AGENT_REGISTRY_URL` | 客户端 | 服务端地址，默认 `http://localhost:8000/api/v1/registry` |
| `AGENT_REGISTRY_TOKEN` | 客户端 | 认证 Token，需与服务端一致 |
