# Agent Platform

本项目建设可复用的 Python Agent 底座。**predictive-medicine（个人行为先兆分析）是首个业务模块**，用于验证平台能否在受控、可追溯的条件下运行真实业务流程。当前工作副本目录为 `agent_platform`，仓库沿用 `predictive_medicine` 名称。

## 平台与模块

| 层 | 职责 |
| --- | --- |
| 通用 Agent 底座 | 管理 Agent 定义、Thread、Run、模型与工具调用、Skills、主子 Agent 委派、执行权限、运行事件和恢复 |
| 应用装配 | 注册业务工具、策略和 Agent 配置，绑定模型路由与执行图 |
| predictive-medicine 模块 | 管理个人授权、观测质量、个人基线、漂移证据、ReviewCase 和人工复核结果 |

通用编排采用 LangGraph，模型与消息接口复用 LangChain，模型供应商路由复用现有 LiteLLM 运行时。主 Agent 负责规划、委派和汇总，子 Agent 可复用同一份图定义并持有独立状态。工具通过本地适配器或 MCP 接入。图状态拟由 LangGraph Checkpointer 保存，Thread、Run、事件和业务结果各自持久化。

先兆模块按「授权观测 → 时间对齐和质量检查 → 个人基线 → 确定性漂移检测 → 证据整理 → 人工复核和回放评测」推进。数值判断由统计程序完成，Agent 根据证据生成可复核的解释，数据不足时明确标记未知。首版使用合成或许可适用的去标识数据，输出限于行为变化线索。

## 当前进度

以下按 2026-12-11 当前工作副本源码整理，代码存在不等于已通过完整集成验收。

| 能力 | 当前状态 |
| --- | --- |
| 应用启动与配置 | 已有 FastAPI 工厂、总路由、YAML 配置、环境文件读取、Pydantic 校验与配置装配 |
| 数据库基础 | 已有异步 SQLAlchemy 资源、启动连接检查、Alembic 迁移、雪花 ID、审计及租户查询范围钩子 |
| 用户与租户 | 已有用户、租户、成员关系三表的迁移/ORM、查询及写入方法 |
| 注册与凭据校验 | 已有三表同事务注册、Argon2 密码哈希与校验、用户/租户/成员有效性查询 |
| 请求身份 | 已有 ASGI 认证中间件、配置化公开路由及 ContextVar 身份上下文；dev 使用 Header 并查询数据库验证身份 |
| Token 会话 | 仅有验证协议和中间件调用位置；工厂传入 `token_verifier=None`，Token 签发、验证实现、Redis 会话和过期/注销尚未完成 |
| 管理权限与开户限制 | 尚无完整管理角色/权限校验；`register` 可重复调用，一次性初始化限制已决定暂缓 |
| 个人数据授权 | ConsentGrant、撤回及模型外发策略尚未落地；用户租户身份不能替代个人数据授权 |
| 模型配置与运行资源 | 已增加供应商密钥引用、模型调用参数及共享 HTTPX AsyncClient，随应用生命周期装配 |
| 模型目录 | 已有供应商、模型及场景路由三表的 ORM、迁移和仓储，提供 SiliconFlow 目录查询、供应商创建及模型批量入库入口 |
| 模型调用 | ModelRuntime 基于 ChatLiteLLMRouter / LiteLLM Router，提供 ainvoke/astream、参数允许列表、重试/主备及流式等待时限；尚未完成当前版本端到端验收 |
| 路由与聊天 | 已有按 scene 加载主备模型及凭据的逻辑；已注册批量创建场景路由入口，统一聊天接口仍待接入 |
| 供应商客户端 | SiliconFlow 已封装目录、Batch 文件/任务及多模态等请求方法；这些是内部适配代码，各能力尚未逐项验证或开放业务 API；OpenRouter 客户端为占位 |
| MCP 联调 | 有 PEIS stdio 工具联调代码，演示模型选工具、执行工具并使用结果的固定流程 |
| 通用 Harness | Agent 定义与 Run/Thread、可复用执行图、主子委派和 Checkpointer 尚待落地 |
| predictive-medicine | 观测、质量、基线、漂移、ReviewCase、Outcome 与业务回放评测待实现 |
| 工程验收 | Docker 和旧测试仍引用历史入口，需要对齐；当前不能视为生产就绪 |

当前主线已进入最小 Agent 运行结构设计：先明确一次 Run 的用例、输入输出及状态，再定义最小数据契约和必要能力协议，在已有模型运行时上接入 LangGraph。可先用固定合成证据验证解释链；完整业务闭环仍需逐步补齐观测、质量、基线和漂移检测。

## 代码结构与职责

采用模块化单体，主要调用关系为 `API → Service → Repository`。Service 协调用例、身份授权和事务，Repository 负责查询与持久化；未来统计规则独立于 HTTP、数据库和 LLM，Agent 工具通过 Service 访问受控能力。

```text
backend/
├── main.py                         # 配置加载、迁移、Uvicorn 启动
├── app/
│   ├── factor.py                   # 当前实际文件名：应用工厂与 lifespan
│   ├── api/
│   │   ├── router.py               # 汇总路由
│   │   ├── health/health.py        # 带身份的数据库写入检查
│   │   ├── identity/identity.py    # 注册、凭据校验、创建租户
│   │   └── llm/                    # 供应商创建、目录查询和模型入库
│   ├── middleware/authentication/ # 身份解析、拒绝响应、Token 验证协议
│   ├── dependencies/
│   ├── exception/
│   └── schema/
├── services/                       # health、identity、llm_model 用例与契约
├── repository/                     # ORM、仓储协议、PostgreSQL 实现
├── infrastructure/
│   ├── database/                   # Session、审计、租户范围与连接检查
│   ├── llm/                       # LiteLLM / LangChain 模型运行时
│   ├── httpx/                     # 供应商 HTTP 客户端与装配
│   └── runtime.py                 # 数据库、ID、模型及共享 HTTP 资源
├── common/
│   ├── config/                    # Loader、Manager、Bootstrap、配置模型
│   ├── identity/                  # IdentityContext 与上下文操作
│   ├── id/                        # 雪花 ID
│   └── secuirty/password.py        # 当前拼写如此，Argon2 哈希与验证
├── config/                        # YAML 配置
├── env/example/                   # 本地环境文件模板
├── migrations/versions/            # 健康记录与身份三表迁移
├── agent/                         # PEIS 工具调用联调示例
├── observability/                 # 可观测能力扩展位置
└── tests/                         # 历史测试，待适配当前结构
```

`factor.py` 已实现工厂，生命周期目前也定义在这个文件内。部分其他目录只有占位，目录存在不表示相关功能已完成。内部绝对导入使用 `backend.` 前缀。

## 本地启动

需要 Python 3.12+、uv 和可连接的 PostgreSQL。以下命令从项目根目录执行。

```bash
uv sync --project backend --no-install-project
```

当前 setuptools 尚未配置平铺多包发现，直接 `uv sync --project backend` 会尝试安装项目并报 `Multiple top-level packages discovered`。上述命令安装依赖并跳过项目自身安装；项目包名和描述仍保留历史 RAG 命名。

首次配置环境目录（已有 `backend/env/dev/` 时保留现有文件）：

```bash
mkdir -p backend/env/dev
cp -n backend/env/example/*.env backend/env/dev/
```

编辑其中的 `.env` 文件，替换模板中的 `******`。数据库连接使用 `DATABASE_URL=postgresql+asyncpg://用户名:密码@主机:端口/数据库名`；服务配置可使用：

```ini
PREDICTIVE_MEDICINE_PREFIX=/predictive/medicine
PREDICTIVE_MEDICINE_HOST=127.0.0.1
PREDICTIVE_MEDICINE_PORT=8001
```

启动前确保数据库已存在且连接账号有迁移所需权限：

```bash
APP_ENV=dev backend/.venv/bin/python -m backend.main
```

`APP_ENV` 必须显式设置，用于选择 `backend/env/<环境>/`，认证中间件也据此选择身份模式。配置装配读取该目录内的 `*.env`，同名变量由进程环境覆盖；YAML 支持 `${NAME}` 和 `${NAME:-default}` 替换。IDE 使用本项目 `backend/.venv/bin/python`，工作目录设为项目根目录，并设置 `APP_ENV=dev`。

当前启动顺序为：

```text
加载环境与 YAML 配置 → create_app
  → Alembic upgrade head
  → 启动 Uvicorn
  → lifespan 创建数据库资源并执行连接检查
  → 注册运行资源、完成 startup、接收请求
  → 关闭时清理资源并释放数据库连接
```

**运行入口会自动执行待应用迁移并修改数据库结构。** 连接检查及共享 HTTPX/模型运行资源装配在 lifespan 的 `yield` 前完成；迁移或检查失败会阻止完成启动。当前 Dockerfile 仍使用旧 `app.main:app` 且未复制完整后端，尚不能作为当前版本部署入口。

## 当前接口与身份规则

默认全局前缀为 `/predictive/medicine`，仅在总路由注册时添加一次，实际值可由环境覆盖。

| 方法 | 完整路径 | 身份要求与行为 |
| --- | --- | --- |
| POST | `/predictive/medicine/identity/register` | 匿名注册；创建租户、用户及成员关系，返回 ID、用户名和邮箱，不签发 Token |
| POST | `/predictive/medicine/identity/verify` | 匿名提交用户名、密码、tenant_id；成功返回 IdentityContext，不签发 Token |
| POST | `/predictive/medicine/identity/create_tenant` | 要求请求身份；创建租户，尚未补管理权限校验或自动成员绑定 |
| POST | `/predictive/medicine/check/health` | 要求请求身份；事务写入健康检查记录并返回结果，会产生数据库数据 |
| GET | `/predictive/medicine/silicon_flow/model_list` | 要求请求身份；vendor_name 必填，model_type/sub_type 可选，调用上游目录 |
| POST | `/predictive/medicine/llm_vendor/create_llm_vendor` | 要求请求身份；请求体为供应商 DTO 列表，写入供应商注册记录 |
| POST | `/predictive/medicine/llm_vendor/batch_create_llm_model` | 要求请求身份；vendor_name 为查询参数，拉取供应商目录并写入模型表 |
| POST | `/predictive/medicine/llm_vendor/batch_create_llm_routes` | 要求请求身份，接收场景路由列表 |
| POST | `/predictive/medicine/llm_vendor/get_check_info` | 要求请求身份，使用 test 模型场景演示 PEIS MCP 工具调用 |

公开路由由 `backend/config/white_list.yaml` 中的 `method + path` 精确配置；配置路径不含全局前缀，由工厂拼接。当前仅注册和凭据校验公开，注册没有一次性限制，也没有赋予“默认管理员”的权限模型。

身份模式互斥：

- **dev**：传入完整的 `X-Tenant-Id` 和 `X-User-Id`，中间件通过 Service 查询有效用户、租户及成员关系，再设置 IdentityContext；这用于本地开发，Header 本身不能证明请求者身份。
- **非 dev**：设计为仅接收 `Authorization: Bearer <token>`；当前缺少验证实现，尚不可作为可用认证链路。
- Token 与身份 Header 不可同时传递；重复身份 Header 会被拒绝。业务通过 `require_identity()` 读取经过中间件设置的上下文，匿名公开请求没有该上下文。

使用数据库内已有且有效的成员 ID 测试健康接口：

```bash
curl -X POST http://127.0.0.1:8001/predictive/medicine/check/health \
  -H 'X-Tenant-Id: <真实租户ID>' \
  -H 'X-User-Id: <真实用户ID>'
```

请求字段以 `backend/services/identity/model/common.py` 为准。当前可空字段未设置默认值，不能把“允许 null”理解为“可以省略”；必填约束仍需完善。缺失/非法身份 Header、认证失败和数据库冲突的受控错误响应也尚未完整覆盖，可能返回 500。

`verification_timeout_seconds` 位于 `backend/config/identity.yaml`，单位为秒，表示单次 Token 验证等待上限，**不是 Token 有效期**。Redis 会话 TTL、过期与注销为后续工作。

FastAPI 保留默认 `/docs` 与 `/openapi.json` 路径，但当前认证中间件同样会处理这些路径；它们没有自动列入公开路由。

## 模型接入与调用

当前链路为 `场景 scene → pm_model_route → pm_llm_model / pm_llm_vendor → 凭据解析 → ModelRuntime → ChatLiteLLMRouter → LiteLLM Router → 上游模型`。

`pm_llm_vendor` 保存 API 供应商名称、URL 和 `passport` 凭据引用。`passport` 匹配 `backend/config/llm_vendor.yaml` 中的 `vendor_name`，密钥经环境变量注入。API 供应商与模型开发厂商分别表达，例如 SiliconFlow 是托管 API 平台，模型 ID 标识具体模型。

首次配置时，将 `backend/env/example/llm.env` 复制到所选环境目录并填写所需密钥。当前 YAML 引用 `SILICON_FLOW_API_KEY` 与 `OPENROUTER_API_KEY`。共享 HTTP 请求超时由 server.http_timeout 控制，模型调用参数由 `backend/config/llm_local_params.yaml` 装配。

`ModelRuntime.ainvoke()` 接收 LangChain 消息并返回 AIMessage，`astream()` 产出 AIMessageChunk。主备模型、重试次数、首段等待、片段间等待和总流时限已有实现。输入/输出 Token 上限、循环次数等配置字段的存在，不代表所有限制均已接入执行逻辑。流式过程中关闭 fallback continuation。

供应商创建后可查询目录或批量写入模型。批量入库当前没有完整的重复同步/upsert 闭环，反复执行前需明确重复数据处理。模型目录存在也不能证明模型支持工具调用、结构化输出或已验证推理效果。

SiliconFlowClient 封装的 Batch 文件上传接收推理请求 JSONL，上传和创建 Batch 任务分为两步。该入口尚未作为通用文档上传、解析或知识库能力暴露。视频、语音、图像、Embedding、Rerank 和快速决策等客户端方法也需按具体任务单独验证。

当前已注册场景路由批量创建接口及 PEIS 联调入口。统一聊天接口尚待接入。路由创建代码、模型缓存更新、凭据与模型失效处理、统一错误响应、外发策略和用量追踪仍需继续完善。供应商 Client 通过内部工厂复用，业务 API 按用例建设。

## 数据库迁移与验证

迁移配置为 `backend/alembic.ini`，现有版本包括健康记录表、身份三表、模型供应商/模型/场景路由表，以及模型表的租户字段调整。手动查看历史或执行迁移时，也从项目根目录使用后端解释器：

```bash
APP_ENV=dev backend/.venv/bin/python -m alembic -c backend/alembic.ini history
APP_ENV=dev backend/.venv/bin/python -m alembic -c backend/alembic.ini current
APP_ENV=dev backend/.venv/bin/python -m alembic -c backend/alembic.ini upgrade head
```

后两条需要数据库连接，`upgrade head` 会修改数据库。已应用版本不会因编辑旧脚本而重新执行；结构变更新建迁移。自动生成迁移前还需确认 `env.py` 导入了全部受管理 ORM，避免仅加载 Base 得到不完整 metadata。

数据库已有针对 `BusinessEntityMixin` 的租户/软删除查询范围与审计钩子；身份查询使用限定的 `authentication_query=True` 例外。它们不等同于完整权限体系，事务内 `set_config` 也不等于已实现 PostgreSQL RLS。

旧测试仍引用已移除的 `app.main` / `app.domain.model_policy`，需要迁移到当前代码；不能用历史测试结果证明当前版本通过。下一阶段应补身份拒绝路径、注册事务回滚、租户隔离、模型场景路由/主备切换/流式超时和最小 Agent 运行的验收样例。

## 后续实施与文档

1. 定义 Agent 配置、Thread、Run、状态和运行事件，用现有模型运行时验证最小执行图。
2. 在执行图上接入受控工具、主子 Agent 委派与检查点，验证权限、失败、取消和恢复。
3. 通过业务适配器接入 predictive-medicine，用合成观测验证稳定、漂移和数据不足三种分支，再验证证据引用与人工复核。真实数据接入前落实同意、撤回、存储删除和模型外发策略。

本地开发资料在 `temp/`。其中「通用Agent基座阶段规划」收录平台方向，「个人行为先兆预判Agent」收录首个业务模块的详细任务书，「待办」区分已有实现和待验收事项。项目记忆记录最近决策。

旧的[安全与模型外发策略](docs/security-and-model-policy.md)保留了默认拒绝外发、最小权限和审计原则，可供平台设计参考。
