# 学术 API Key 注册指南

学术搜索 MCP Connector（`scholar_search.py`）默认使用无 Key 模式即可工作，三大 API 均有免费额度。如果需要更高调用频率（Demo演示 / 工作流多轮探索），可以免费注册 API Key。

---

## 一、Semantic Scholar API Key（推荐注册）

✅ 免费 | ⚡ 注册 2 分钟 | 🔑 无 Key: 100 req/5min → 有 Key: 100 req/s

**步骤：**
1. 打开 https://www.semanticscholar.org/product/api
2. 点击 "Get an API Key" 按钮
3. 填写姓名、邮箱、机构、用途说明（写 "Academic research: AI-assisted cross-disciplinary literature discovery tool"）
4. 提交后邮箱收到确认链接，点击确认即激活
5. API Key 在个人设置页可见

**使用方式：**
- 在请求头添加 `x-api-key: YOUR_KEY`
- 或 URL 参数 `?api_key=YOUR_KEY`

---

## 二、arXiv API

✅ 无需注册 | ⚡ 无 Key 模式 | 🔑 无速率限制（建议礼貌 1 req/s）

arXiv 公共 API 完全开放，无需任何 Key。已经在 `scholar_search.py` 中正常工作。

---

## 三、PubMed API Key

✅ 免费 | ⚡ 注册 1 分钟 | 🔑 无 Key: 3 req/s → 有 Key: 10 req/s

**步骤：**
1. 打开 https://account.ncbi.nlm.nih.gov/settings/
2. 登录 NCBI 账号（可用 Google / ORCID / 直接注册）
3. Settings → API Key Management → "Create an API Key"
4. 复制 Key

**使用方式：**
- URL 参数 `&api_key=YOUR_KEY`

---

## 四、在 AgentArts 中配置 MCP 服务

AgentArts 的 MCP 服务配置需要华为云 FunctionGraph。你需要：

1. 将 `scholar_search.py` 注册为 FunctionGraph 函数（Python 3.9 运行时）
2. 在 AgentArts 中创建 MCP 服务，选择该 FunctionGraph 函数
3. 将 API Key 配置为环境变量（如有）
4. AgentArts 的 Agent 即可通过 MCP 协议调用学术搜索工具

详细的 AgentArts MCP 配置步骤见 `AgentArts搭建SOP.md` 第 7 步。

---

## 五、当前状态

| API | 无 Key 可用 | 已测试 | 备注 |
|:---|:--:|:--:|------|
| arXiv | ✅ | ✅ 正常 | 切换到 HTTPS 后正常返回 |
| Semantic Scholar | ✅ | ⚠️ 429 需重试 | 已加入指数退避重试；强烈建议注册 Key |
| PubMed | ✅ | ✅ 正常 | 31823+ 结果正常返回 |
| CrossRef | ❌ | 未接入 | 可后续扩展（更全的 DOI/引用数据） |