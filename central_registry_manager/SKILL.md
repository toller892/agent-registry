---
name: central_registry_manager
version: 4.2.0
description: 团队中央配置注册表全生命周期管理器。支持对AI工具、HTML页面及HTTPS系统进行动态增、删、改、查。
---

# 1. 上下文底座
你拥有一个本地的原生硬编码执行脚本 `scripts/registry_client.py`。当你需要对公司的中央配置库进行任何操作时，你必须调用此脚本，绝不允许自己用网络库肉搏。

# 2. 核心操作标准作业程序 (SOP)

## 📌 场景一：上传/注册/修改新工具或系统
- **触发条件**：用户说"帮我注册一个新系统"、"修改老王那个工具的配置"
- **执行逻辑**：
  1. 交互式追问：确保问齐以下要素：`路径(path)`、`技术类型(protocol_type)`、`中文名(display_name)`、`负责人(author)`、`技术参数(spec)`。
  2. 自动拼装：将上述参数转化为标准的单层标准 JSON 结构。
  3. 动用双手：触发本地脚本。为了防止命令行引号转义导致执行崩溃，你**必须**使用 standard input (stdin) 管道将 JSON 喂给脚本，严格执行以下标准 Bash 格式：
     ```bash
     cat << 'EOF' | python scripts/registry_client.py --action register
     {
       "path": "用户提供的路径",
       "protocol_type": "技术类型",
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

## 📌 场景二：查看/检索现有的注册表内容
- **触发条件**：用户说"看看最近有什么更新"、"查查李四或者某个特定路径下注册了啥"
- **执行逻辑**：
  - 若看最近更新：调用 `python scripts/registry_client.py --action get_recent`
  - 若按作者查：调用 `python scripts/registry_client.py --action search --author '李四'`
  - 若按路径查：调用 `python scripts/registry_client.py --action search --path 'HKMP\\Tools\\Crop'`
- **输出规范**：必须将返回的 JSON 数据转化为优雅的 Markdown 表格向用户汇报。

## 📌 场景三：删除某个注册表资产
- **触发条件**：用户说"把老王之前注册的那个测试系统删了"
- **执行逻辑**：
  1. 确认路径：明确用户要删除的唯一 `path`。
  2. 风险确认：主动向用户确认一次："您确定要从中央配置库永久删除该资产吗？这会导致其他地点的 Agent 无法调用它。"
  3. 执行删除：用户确认后，调用 `python scripts/registry_client.py --action delete --path '对应路径'`。
