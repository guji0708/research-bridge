# AgentArts 工作流编排配置

> 本文档记录「研探号全流程」在华为云 AgentArts 上的完整编排配置，可在控制台按此复现。
> 平台：华为云 AgentArts（region: cn-southwest-2）
> 工作流类型：**对话型工作流**（Chat Workflow），共 7 个节点

## 一、节点拓扑

```
开始(query) ──▶ 检索 ──▶ 精读 ──▶ 桥接 ──▶ 假设 ──▶ 综述 ──▶ 结束(result)
                 │        │        │        │        │
                 └────────┴────────┴────────┴────────┴──▶ 各节点输出 raw_output
```

每个 Agent 节点统一采用 **大模型节点（LLM Node）**：

| 配置项 | 值 |
|:---|:---|
| 输入参数 | `query`（String） |
| 输入取值 | 首节点引用「开始」节点的 `query`；后续节点引用**上一节点的 `raw_output`** |
| 输出参数 | `raw_output`（String）—— 该节点原始输出 |
| 系统提示词 | 见 `prompts/` 下对应文件（`检索Agent.txt` / `精读Agent.txt` / `桥接Agent.txt` / `假设Agent.txt` / `综述Agent.txt`） |
| 用户提示词 | `{{query}}` |

## 二、节点定义

| # | 节点名 | 类型 | 输入 | 输出 | 提示词文件 | 依赖工具/知识库 |
|:--|:---|:---|:---|:---|:---|:---|
| 1 | 开始 | 开始节点 | 用户输入 `query` | `query` | — | — |
| 2 | 检索 | 大模型节点 | `query` ← 开始.query | `raw_output` | `prompts/检索Agent.txt` | 学术检索 MCP 6 工具 |
| 3 | 精读 | 大模型节点 | `query` ← 检索.raw_output | `raw_output` | `prompts/精读Agent.txt` | — |
| 4 | 桥接 | 大模型节点 | `query` ← 精读.raw_output | `raw_output` | `prompts/桥接Agent.txt` | 桥接推理 MCP 7 工具 + 知识库①②③ |
| 5 | 假设 | 大模型节点 | `query` ← 桥接.raw_output | `raw_output` | `prompts/假设Agent.txt` | 质量门禁逻辑内置于提示词 |
| 6 | 综述 | 大模型节点 | `query` ← 假设.raw_output | `raw_output` | `prompts/综述Agent.txt` | — |
| 7 | 结束 | 结束节点 | `result` ← 综述.raw_output | `result` | — | — |

> 桥接节点需要上游（精读）的完整结构化输出，因此串联式 `raw_output → query` 传递可保证信息不丢失。

## 三、知识库配置（3 个）

在 AgentArts「知识库」中分别创建，上传 `knowledge_base/agentarts_ready/` 下对应 txt：

| 知识库 | 上传文件 | 规模 |
|:---|:---|:---|
| KB① 跨学科术语映射表 | `kb_术语跨学科映射表.txt` | 113 条 / 13 学科对 |
| KB② 桥接案例库 | `kb_桥接案例库.txt` | 30 例 |
| KB③ 金牌桥接案例库 | `kb_金牌桥接案例库.txt` | 12 例 |

挂载到 **桥接节点**，检索策略建议：向量检索 Top-K = 5，相似度阈值 0.5。

## 四、MCP 服务接入

1. 将 `mcp_server/` 打包上传至 **FunctionGraph**（入口 `fg_handler.handler`，Python 3.9 运行时）
2. 在 AgentArts「MCP 服务」中新建服务，选择该 FunctionGraph 函数
3. 工具列表自动发现 13 个工具（7 桥接 + 6 学术检索）
4. 分别挂载到：检索节点（6 个学术检索工具）、桥接节点（7 个桥接推理工具）

## 五、发布渠道

| 渠道 | 用途 | 配置要点 |
|:---|:---|:---|
| API | 供外部系统集成调用 | 发布后获取 `runtimes/<runtime-name>/invocations` 端点 |
| 网页 | **在线体验链接**（读者可直接对话） | 发布时勾选「部署至实例」；每日限额 100 次；分享范围：当前租户可用 |

> ⚠️ 平台限制：每次「更新版本」后，旧的网页链接 code 会立即失效（返回 403 `AgentArts.11010304`），
> 必须在「渠道管理 → 网页 → 重新生成链接」重新生成后再对外分发。
> 这是本项目排障过程中确认的官方行为，写在这里避免复现者踩坑。

## 六、复现步骤（10 步速查）

1. 开通 AgentArts / MaaS 模型服务 / OBS / 智能体卫士（授权管理 → 云服务）
2. 创建 5 个智能体，粘贴 `prompts/` 中的系统提示词
3. 创建 3 个知识库，上传 `knowledge_base/agentarts_ready/*.txt`
4. 打包 `mcp_server/` → FunctionGraph 函数，配置 HTTP 触发器
5. AgentArts 创建 MCP 服务，绑定该函数，确认 13 个工具可发现
6. 新建对话型工作流，按上表拖出 7 个节点并连线
7. 逐节点配置输入引用（`raw_output`）、输出参数、提示词、MCP / 知识库
8. 「试运行」用 `单原子催化剂在氧还原反应中的应用` 验证全链路
9. 「更新版本」并勾选「部署至实例」→ 部署成功
10. 渠道管理 → 网页 → 发布 → **重新生成链接** → 得到在线体验 URL

详细图文指引见 [`../docs/移植操作手册.md`](../docs/移植操作手册.md)。
