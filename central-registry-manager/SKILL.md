---
name: central-registry-manager
version: 4.2.0
description: 团队中央配置注册表全生命周期管理器。支持对AI工具、HTML页面及HTTPS系统进行动态增、删、改、查。
---

# 0. 首次使用：获取 Token

访问 https://www.html.living/registry/auth/login-page ，使用 Google 账号登录（仅限 @feedmob.com），页面会显示你的专属 Token（90天有效）。

```bash
export AGENT_REGISTRY_TOKEN="<你的token>"
```

# 1. 上下文底座

你拥有一个本地执行脚本 `scripts/registry_client.py`，已预配置好服务器地址。当你需要对公司的中央配置库进行任何操作时，你必须调用此脚本，绝不允许自己用网络库直接请求。

运行脚本前确保已安装依赖：`pip install requests`

如果未设置 `AGENT_REGISTRY_TOKEN` 环境变量，脚本会自动报错并提示去登录页获取 Token。

# 2. 核心操作标准作业程序 (SOP)

## 场景一：上传/注册/修改新工具或系统
- **触发条件**：用户说"帮我注册一个新系统"、"修改那个工具的配置"
- **执行逻辑**：
  1. 交互式追问：确保问齐以下要素：`路径(path)`、`技术类型(protocol_type)`、`中文名(display_name)`、`负责人(author)`、`技术参数(spec)`
  2. 自动拼装：将上述参数转化为标准 JSON 结构
  3. 执行脚本，使用 stdin 管道传入 JSON（避免命令行转义问题）：
     ```bash
     cat << 'EOF' | python3 scripts/registry_client.py --action register
     {
       "path": "用户提供的路径",
       "protocol_type": "mcp_server",
       "metadata": {
         "display_name": "中文名",
         "description": "功能描述",
         "author": "负责人"
       },
       "spec": {
         "自定义参数键": "值"
       }
     }
     EOF
     ```

## 场景二：查看/检索现有的注册表内容
- **触发条件**：用户说"看看最近有什么更新"、"查查某人或者某个特定路径下注册了啥"
- **执行逻辑**：
  - 最近更新：`python3 scripts/registry_client.py --action get_recent`
  - 按作者查：`python3 scripts/registry_client.py --action search --author '某人'`
  - 按路径查：`python3 scripts/registry_client.py --action search --path 'HKMP\\Tools\\Crop'`
- **输出规范**：将返回的 JSON 转化为 Markdown 表格向用户汇报

## 场景三：删除某个注册表资产
- **触发条件**：用户说"把那个测试系统删了"
- **执行逻辑**：
  1. 确认路径：明确用户要删除的唯一 `path`
  2. 风险确认：主动向用户确认"您确定要从中央配置库永久删除该资产吗？"
  3. 用户确认后执行：`python3 scripts/registry_client.py --action delete --path '对应路径'`

# 3. protocol_type 说明

| 类型 | 用途 | spec 示例 |
|------|------|----------|
| `mcp_server` | MCP 服务 | `{"command": "uvx", "args": ["mcp-name"]}` |
| `html_page` | HTML 页面 | `{"url": "https://..."}` |
| `https_system` | HTTPS 系统 | `{"url": "https://...", "method": "GET"}` |
