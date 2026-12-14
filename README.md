<div align="center">

# 🔬 研探号 · ResearchBridge

**基于华为云 AgentArts 的跨学科自主知识发现多智能体系统**

从「你问我答」到「帮你想你没想到的」

[![AgentArts](https://img.shields.io/badge/Platform-华为云%20AgentArts-c7000a)](https://www.huaweicloud.com/product/agentarts.html)
[![MCP](https://img.shields.io/badge/Protocol-MCP-6f42c1)](#-自定义-mcp-服务13-个工具)
[![Agents](https://img.shields.io/badge/Agents-5%20个协同-0aa1dd)](#-五智能体协同架构)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

*基于华为云 AgentArts 智能体开发平台的跨学科知识发现开源实现*

**[▶ 在线体验](https://FgmkNPN3.studio.cn-southwest-2.chat.huaweicloud-agentarts.com/chatworkflow/FgmkNPN3)**（华为云账号登录，免部署）· **[离线 Demo](demo/index.html)**（双击即开）

</div>

---

## 🎯 它解决什么问题

科研人员做跨学科调研时存在三大盲区：

| 痛点 | 现有工具 | 研探号 |
|:---|:---|:---|
| **只见树木** | 单学科关键词匹配，不做跨学科关联发现 | 在 13 个学科对、113 条术语映射中发现「说的其实是同一件事」 |
| **只给列表** | 返回一堆文献，用户自己读 | 直接生成**带证据链和置信度的可验证研究假设** |
| **被动筛选** | 用户提问 → 系统回答 | 好奇心驱动，**自主规划多跳检索路径**，主动探索 |

> 调研一个远距离领域的方法迁移，传统方式耗时数周 → 研探号压缩到 **1 小时以内**（单次桥接发现 5 秒内给出候选）。

**示例**：`多巴胺神经科学 × 强化学习` → 桥接 Agent 发现「奖励预测误差」与「TD 误差」在数学形式上同构，置信度 **98%**，并附上 3 篇跨领域文献作为证据链。

---

## 🏗 五智能体协同架构

```mermaid
flowchart LR
    Q([研究问题]) --> S1[🔍 检索 Agent]
    S1 -->|多跳检索计划| MCP1[(学术检索 MCP<br/>arXiv / S2 / PubMed)]
    MCP1 --> S1
    S1 -->|文献列表| S2[📖 精读 Agent]
    S2 -->|method / finding 结构化抽取| S3[🌉 桥接 Agent ⭐]
    KB1[(术语跨学科映射表<br/>113 条 / 13 学科对)] --> S3
    KB2[(桥接案例库<br/>30 例 + 12 金牌案例)] --> S3
    S3 -->|概念映射 + 类比 + confidence| S4[💡 假设 Agent]
    S4 -->|质量门禁：过滤平凡关联| S4
    S4 -->|可验证假设 + 证据链| S5[📊 综述 Agent]
    S5 --> R([结构化桥接报告])

    style S3 fill:#fff3cd,stroke:#d39e00,stroke-width:2px
    style S4 fill:#d1ecf1,stroke:#0c5460
```

| Agent | 职责 | 关键设计 |
|:---|:---|:---|
| 🔍 检索 Agent | 解析研究问题，规划多跳检索路径 | 调用学术检索 MCP，多源取证 |
| 📖 精读 Agent | 从论文中结构化抽取 `method` / `finding` / 局限 | 输出 schema 化，供下游机器消费 |
| 🌉 桥接 Agent ⭐ | 跨学科概念映射与类比推理 | **核心创新**：知识库 RAG + 7 个桥接推理 MCP 工具 |
| 💡 假设 Agent | 生成带置信度与证据链的研究假设 | 内置质量门禁：过滤平凡对、校验阈值，不达标触发再探索 |
| 📊 综述 Agent | 汇总全部上游输出，撰写结构化学术综述 | 缺口显式化：无文献/无假设时如实说明，不编造引用 |

> **实现状态说明（重要，避免误解）**
>
> | 形态 | 状态 | 位置 |
> |:---|:---|:---|
> | **在线体验入口**（用户直接对话） | ✅ 已上线 | AgentArts 工作流「研探号」：五阶段逻辑在一次串行生成中完成，末尾接排版净化节点，输出六节结构化报告，单次 20–50 秒 |
> | **5 个独立子智能体**（第二入口） | ✅ 已上线 | 检索/精读/桥接/假设/综述 5 个 Agent 已分别发布为独立网页应用：`https://<short_code>.studio.cn-southwest-2.chat.huaweicloud-agentarts.com/agent/<short_code>`，可单个对话体验 |
> | **13 个 MCP 工具** | ✅ 代码开源、可本地复现并已自测 | `mcp_server/`（7 桥接 + 6 学术检索）、`prompts/`（5 个 Agent 提示词）、`knowledge_base/`（3 个知识库）、`docs/移植操作手册.md`（10 步在 AgentArts 控制台重建 5 Agent + FunctionGraph 部署） |
>
> 即：**线上有两条体验路径**——「研探号」主工作流零配置一键体验完整六节报告；5 个独立子智能体可分别对话、观察每一步中间产物。两者共享同一套提示词、知识库与桥接推理逻辑；13 个 MCP 工具为独立开源实现，可部署 FunctionGraph 或本地 stdio 直连，按 `docs/移植操作手册.md` 复现。

---

## 🔧 自定义 MCP 服务：13 个工具

MCP 服务为**独立可运行的开源实现**（`mcp_server/`，无第三方依赖，Python 3.9+ 直接跑），可经**华为云 FunctionGraph** 部署并由统一 HTTP 触发器分发，供 AgentArts 中 5 个 Agent 按需调用（部署步骤见 `docs/移植操作手册.md`）。

### 桥接推理工具（7 个，`mcp_server/server.py`）

| 工具 | 功能 |
|:---|:---|
| `term_lookup` | 术语跨学科查询：给定概念，找出其他学科中的对应概念 |
| `cross_field_map` | 领域对映射：`源领域 × 目标领域` 的概念对齐表 |
| `find_analogies` | 问题类比：给定一段问题描述，找出历史上同构的跨领域问题 |
| `search_cases` | 桥接案例检索：按学科对检索已验证的迁移案例 |
| `explore` | 一体化探索：问题 → 术语映射 + 案例 + 金牌案例 + 建议路径 |
| `get_stats` | 知识库统计（映射条目数、案例数、学科覆盖） |
| `get_gold_cases` | 金牌案例召回（现场演示保底模式） |

### 学术检索工具（6 个，`mcp_server/scholar_search.py`）

| 工具 | 数据源 | 说明 |
|:---|:---|:---|
| `search_arxiv` | arXiv | 预印本，无需 Key |
| `search_semantic_scholar` | Semantic Scholar | 内置 429 限速重试与指数退避 |
| `search_pubmed` | PubMed | 生物医学文献 |
| `cross_discipline_search` | 三源联合 | 两个领域概念联合检索 |
| `get_paper_abstract` | 三源 | 按 ID 取摘要（DOI 级可溯源） |
| `find_bridge_papers` | 三源联合 | 发现同时涉及两个领域的桥接论文 |

> 三个学术 API **均使用免费公开接口，无需注册 API Key** 即可运行。

---

## 📚 知识库

| 知识库 | 规模 | 构建方式 |
|:---|:---|:---|
| 跨学科术语映射表 | **113 条 / 13 个学科对** | 教科书与综述人工整理 + 脚本扩展校验 |
| 桥接案例库 | **30 例** | 均标注跨领域迁移逻辑与文献出处 |
| 金牌桥接案例库 | **12 例** | 演示保底 + 假设 Agent 的 few-shot 范例 |

13 个学科对覆盖：`AI×认知科学`、`生物×信息`、`化学×药学`、`深度学习×化学`、`生态×AI`、`经济×物理`、`能源×催化`、`材料×能源`、`数学×物理`、`纳米×药物`、`神经×工程`、`物理×电子工程` 等。

知识库已整理为 **AgentArts 知识库可直接上传的 txt 格式**（`knowledge_base/agentarts_ready/`），并附格式转换脚本。

---

## 🚀 快速开始

### 1. 本地跑通 MCP 服务

```bash
git clone https://github.com/<your-account>/research-bridge.git
cd research-bridge

# 无第三方依赖，Python 3.9+ 即可
python mcp_server/server.py            # 桥接推理 MCP（stdio，可直接接入 Claude/Cursor 等 MCP 客户端）
python mcp_server/http_server.py       # HTTP 模式，便于本地调试与 FunctionGraph 部署
python mcp_server/scholar_search.py    # 学术检索：交互式自测
```

### 2. 自测 13 个工具

```bash
python mcp_server/test_mcp_http.py     # 覆盖 7 个桥接工具
python mcp_server/scholar_search.py --tool search_arxiv --args '{"query":"perovskite stability","max_results":3}'
```

### 3. 体验 Demo 页

直接双击打开 `demo/index.html`（纯静态、零依赖、可离线）：

- 🏆 **金牌桥接 · 一键演示**：6 个已发表级的跨学科桥接案例，每个附带**真实证据链 + 30 秒讲解台词**，现场演示永不翻车
- 🎬 **5-Agent 流水线可视化**：检索 → 精读 → 桥接 → 假设 → 综述 全链路动画
- 💊 示例问题一键填充：自组装纳米药物递送 / GNN 分子性质预测 / PINN 工业数字孪生

> Demo 页是**离线回放式演示**（内置种子案例与流水线动画，不调用在线模型），用于断网/现场演示保底；真实问答请用上方[在线体验链接](https://FgmkNPN3.studio.cn-southwest-2.chat.huaweicloud-agentarts.com/chatworkflow/FgmkNPN3)。

![金牌桥接演示](screenshots/screenshot-gold-mode.png)

### 4. 在 AgentArts 上复现

按 [`docs/移植操作手册.md`](docs/移植操作手册.md) 的 10 步指引，在华为云 AgentArts 控制台完成：

1. 创建 5 个智能体（提示词见 `prompts/`）
2. 创建 3 个知识库并上传 `knowledge_base/agentarts_ready/*.txt`
3. 经 FunctionGraph 部署 MCP 服务（`mcp_server/fg_handler.py` 为入口）
4. 用工作流串联 5 个 Agent（编排说明见 [`agentarts/workflow.md`](agentarts/workflow.md)）
5. 发布网页渠道 → 获得在线体验链接

---

## 📁 项目结构

```
research-bridge/
├── mcp_server/            # 自定义 MCP 服务（13 个工具）
│   ├── server.py          #   桥接推理 7 工具 + MCP 协议实现
│   ├── scholar_search.py  #   学术检索 6 工具（arXiv / S2 / PubMed）
│   ├── http_server.py     #   HTTP 触发器模式
│   ├── fg_handler.py      #   FunctionGraph 函数入口
│   └── test_mcp_http.py   #   端到端自测
├── prompts/               # 5 个 Agent 的提示词（含迭代版本 prompts/chain/）
├── knowledge_base/        # 113 条术语映射 / 30 例案例 / 12 金牌案例
│   ├── 术语映射表/         #   *.jsonl，13 个学科对
│   ├── 桥接案例库/         #   *.json
│   ├── agentarts_ready/   #   可直接上传 AgentArts 知识库的 txt
│   └── gold_cases.json    #   金牌案例（演示保底 + few-shot）
├── demo/index.html        # 可离线运行的交互式 Demo 页
├── agentarts/             # AgentArts 工作流编排配置
├── docs/                  # 方案设计 / 移植手册 / 视频脚本 / 案例库 / 数据包
└── screenshots/           # Demo 截图
```

---

## 📈 量化指标

| 指标 | 数值 |
|:---|:---|
| 跨学科调研耗时 | 数周 → **≤ 1 小时** |
| 单次桥接发现延迟 | **≤ 5 秒**（知识库命中） |
| 金牌案例演示置信度 | **≥ 0.85**（附真实文献证据链） |
| 多跳检索深度 | 可配置 2–4 跳 |
| 知识库规模 | 113 术语映射 + 30 案例 + 12 金牌案例 |
| 工具数量 | 13 个 MCP 工具（7 桥接 + 6 学术检索） |

---

## 🤝 参与贡献

欢迎提交 Issue / PR：

- 扩充跨学科术语映射（尤其 `物理×生物`、`法学×AI` 等稀缺学科对）
- 提交你验证过的桥接案例（需附文献 DOI）
- 适配更多学术数据源（CrossRef、OpenAlex、CNKI 等）

---

## 📄 License

[Apache License 2.0](LICENSE)

---

<div align="center">

**研探号 ResearchBridge**

欢迎 Issue / PR 共建跨学科知识发现

*"检索工具让你读得更多，研探号让你想得不同。"*

</div>
