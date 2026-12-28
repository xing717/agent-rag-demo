# RAG + Agent 知识库问答系统

面向电商客服场景的 **RAG 知识库问答 + Agent 工具调用** 项目。

支持：
- 手写文档切分、向量化、ChromaDB 检索与生成链路
- FastAPI 封装 `/health`、`/query` 接口
- 手写 Agent 工具路由与 LangGraph 状态图
- 知识库问答 / 订单查询 / 普通对话 意图分流
- 异常兜底与调用日志可观测
- 20 条 RAG 评测集 + 切分参数对比 + 5 条 Agent 工具选择评测
- TRAE（原 Coze）工作流对比体验

---

## 1. 技术栈

- 语言：Python 3.12
- 大模型 API：DeepSeek（OpenAI 兼容接口）
- 向量化模型：`BAAI/bge-small-zh-v1.5`
- 向量数据库：ChromaDB（持久化本地 `./chroma_db`）
- Web 框架：FastAPI + Uvicorn
- Agent 编排：手写工具路由 + LangGraph 状态图
- 配置管理：python-dotenv
- 容器化配置：Dockerfile + docker-compose.yml（本机暂未安装 Docker Desktop，待后续构建验证）

---

## 2. 系统架构

```mermaid
flowchart LR
    U[用户提问] --> API[FastAPI /query]
    API --> AG[Agent 状态图 route]
    AG -->|查资料| KB[search_kb]
    AG -->|查订单| OD[get_order_status]
    AG -->|普通对话| NONE[none]

    KB --> EMB[问题向量化 bge-small-zh]
    EMB --> DB[(ChromaDB kb_docs)]
    DB --> CTX[检索 Top-K 片段]
    CTX --> LLM[DeepSeek 生成回答]

    OD --> ORD[模拟订单数据]
    NONE --> DIRECT[直接返回]
    LLM --> ANS[回答 + 来源]
    ORD --> ANS
    DIRECT --> ANS

    AG --> LOG[docs/agent_log.jsonl 调用日志]
```

### 核心流程

1. 用户问题进入 FastAPI `/query`
2. Agent `route` 节点判断意图：
   - 售后 / 退款 / 商品资料 → `search_kb`
   - 查订单状态 → `get_order_status`
   - 普通寒暄 / 无关 → `none`
3. 若调用 `search_kb`：
   - 问题用 `bge-small-zh-v1.5` 向量化
   - 去 `chroma_db` 的 `kb_docs` 集合检索 Top-K 片段
   - 拼 Prompt 交给 DeepSeek，要求只根据资料回答并给出来源
4. 若工具异常，`final` 节点返回兜底话术：“系统暂时不可用，已转人工处理。”
5. 每次调用记录 `query / tool / args / latency / success / answer` 到 `docs/agent_log.jsonl`

---

## 3. 仓库目录树

```text
agent-rag-demo/
├── api/                        # FastAPI 接口层
│   ├── __init__.py
│   └── main.py                 # GET /health、POST /query
├── agent/                      # Agent 工具路由
│   ├── __init__.py
│   ├── tools.py                # 知识库工具 + 模拟订单工具
│   ├── router_agent.py         # 手写 JSON 路由版本
│   └── graph.py                # LangGraph 状态图 + 兜底 + 日志
├── data/                       # 测试知识库文档
│   ├── faq.md
│   ├── refund_policy.md
│   └── shipping.md
├── docs/                       # 评测、排错与展示文档
│   ├── baseline.md             # 首次问答基线
│   ├── failure_analysis.md     # 切分参数对比与失败分析
│   ├── eval_result_40.json     # chunk=40/10 评测结果
│   ├── eval_result_80.json     # chunk=80/20 评测结果
│   ├── eval_result_500.json    # chunk=500/80 评测结果
│   ├── agent_eval.md           # Agent 工具选择评测
│   ├── agent_log.jsonl         # Agent 调用日志
│   ├── coze_compare.md         # TRAE（原 Coze）与手写实现对比
│   ├── trae_workflow.png       # TRAE 工作流截图
│   └── troubleshooting.md      # 真实排错记录
├── eval/                       # 评测脚本与题库
│   ├── __init__.py
│   ├── questions.jsonl         # 20 条 RAG 评测题
│   ├── run_eval.py             # RAG 命中率评测脚本
│   └── run_agent_eval.py       # Agent 工具选择评测脚本
├── rag/                        # 手写 RAG 链路
│   ├── __init__.py
│   ├── splitter.py             # 固定长度切分 + overlap
│   ├── embed.py                # 向量化并写入 ChromaDB
│   └── generate.py             # 检索 Top-K + 生成回答
├── .dockerignore
├── .env.example                # 环境变量模板
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── README.md
├── requirements.txt
└── step0_api.py                # 裸调 DeepSeek API 验证
```

> 以下本地生成物不进 Git：`.venv/`、`.env`、`chroma_db/`、`.vscode/`、`__pycache__/`、`*.pyc`。

---

## 4. 快速启动

### 4.1 环境要求

- Python 3.12（推荐独立安装的 Python，不要基于 Anaconda 创建 `.venv`，否则容易出现原生 DLL 冲突）
- Windows / Linux / macOS 均可
- 已配置 DeepSeek API Key

### 4.2 配置环境变量

复制 `.env.example` 为 `.env`：

```env
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
MODEL_NAME=deepseek-chat
```

### 4.3 安装依赖

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4.4 向量入库

最终选定的切分参数为 `chunk_size=80, overlap=20`：

```bash
python -m rag.embed --chunk-size 80 --overlap 20 --reset
```

成功标志：

```text
已入库 faq.md: 2 chunks
已入库 refund_policy.md: 2 chunks
已入库 shipping.md: 2 chunks
[4/5] 入库完成，共 6 chunks
```

### 4.5 本地运行 RAG 问答

```bash
python -m rag.generate
```

### 4.6 启动 FastAPI 接口

```bash
uvicorn api.main:app --reload --port 8000
```

健康检查：

```bash
curl http://127.0.0.1:8000/health
```

返回：

```json
{"status": "ok"}
```

调用 `/query`（Windows PowerShell 推荐用 Python requests 或带 `Content-Type: application/json` 的工具）：

```bash
python -c "import requests, json; r=requests.post('http://127.0.0.1:8000/query', json={'query':'退款多久到账','top_k':3}); print(json.dumps(r.json(), ensure_ascii=False, indent=2))"
```

返回示例：

```json
{
  "answer": "根据[refund_policy.md]，退款审核通过后，款项将在7个工作日内退回原支付账户。",
  "sources": [
    "refund_policy.md",
    "faq.md",
    "shipping.md"
  ]
}
```

### 4.7 运行 Agent 状态图

```bash
python -m agent.graph
```

### 4.8 Windows 常见环境变量

如果出现 OpenMP / 原生库冲突，先设置：

```powershell
$env:KMP_DUPLICATE_LIB_OK="TRUE"
$env:HF_ENDPOINT="https://hf-mirror.com"
```

---

## 5. 核心模块说明

### rag/splitter.py
- 固定长度切分 + overlap，避免关键句被切断
- 空文本保护，防止 `chunks[0]` 越界

### rag/embed.py
- 读取 `data/` 下 `.md/.txt`
- 切分后使用 `bge-small-zh-v1.5` 生成向量
- 写入 ChromaDB 集合 `kb_docs`，metadata 保存 `source` 和 `chunk` 编号
- 显式指定 `SentenceTransformerEmbeddingFunction`，避免默认 ONNX 路径触发环境冲突

### rag/generate.py
- 问题向量化 → 检索 Top-K → 拼 Prompt → 调 DeepSeek
- Prompt 要求：只根据资料回答；资料没有就回答“资料中未提及”；尽量指出出处文件名

### api/main.py
- `GET /health`：服务探活
- `POST /query`：参数 `query`、`top_k`，返回 `answer` 和 `sources`
- 明确 `charset=utf-8`，减少中文乱码

### agent/tools.py
- `search_kb(query)`：调用 RAG 链路
- `get_order_status(order_id)`：用内存字典模拟订单接口（1001 已发货、1002 退款中，其余返回订单不存在）

### agent/router_agent.py
- 手写 Function Calling 原型
- 让模型只输出 JSON 决定工具和参数，再由 Python 执行对应函数

### agent/graph.py
- LangGraph 状态图：`START → route → tool → final → END`
- 路由解析失败不崩，回退 `none`
- 工具异常由 `final` 返回“系统暂时不可用，已转人工处理。”
- 每次调用写入 `docs/agent_log.jsonl`

---

## 6. 评测结果

### 6.1 RAG 切分参数对比

| 实验 | chunk_size | overlap | 入库 chunks | 命中率 | 结论 |
|---|---:|---:|---:|---:|---|
| A | 40 | 10 | 12 | 19/20 = 95.0% | 切太碎，1 题失败 |
| B | 80 | 20 | 6 | 20/20 = 100.0% | 最终选择，粒度适中 |
| C | 500 | 80 | 3 | 20/20 = 100.0% | 整篇全召回，知识库变大后易稀释上下文 |

- A 组失败题：`退款需要几天到账？`，原因：关键句被切断，关键数字与上下文分离
- C 组虽然 100%，但所有题 `sources` 都是三个文件全召回，属于知识库太小导致的全召回，不代表检索精度高
- 详细分析见 `docs/failure_analysis.md`
- 明细结果见 `docs/eval_result_40.json`、`eval_result_80.json`、`eval_result_500.json`

### 6.2 Agent 工具选择评测

| 问题 | 期望工具 | 实际工具 | 结果 |
|---|---|---|---|
| 退款几天到账 | search_kb | search_kb | OK |
| 哪些商品不支持七天无理由 | search_kb | search_kb | OK |
| 查一下订单1001 | get_order_status | get_order_status | OK |
| 查一下订单1002 | get_order_status | get_order_status | OK |
| 你好 | none | none | OK |

- 正确率：`5/5 = 100.0%`
- 明细见 `docs/agent_eval.md`

---

## 7. 异常兜底与可观测性

- 路由节点模型输出解析失败 → 回退 `tool=none`，不崩溃
- 工具执行异常 → `success=False`，`final` 返回“系统暂时不可用，已转人工处理。”
- 订单不存在 → 返回 `{"error": "订单不存在"}`，不影响后续流程
- 调用日志：`docs/agent_log.jsonl`

日志字段示例：

```json
{
  "query": "查一下订单1001",
  "tool": "get_order_status",
  "args": {"order_id": "1001"},
  "latency": 1.23,
  "success": true,
  "answer": "{'status': '已发货', 'eta': '2天'}"
}
```

---

## 8. 平台方案对比：TRAE（原 Coze）

- 已在 TRAE 中用 DeepSeek 生成知识库问答工作流，包含 BM25 检索、命中判断、未命中兜底、调用大模型、23 个测试与 mypy 检查
- 截图见 `docs/trae_workflow.png`
- 详细对比见 `docs/coze_compare.md`
- 结论：平台适合快速生成原型和验证流程；本项目保留手写 RAG + LangGraph + 日志 + 评测实现，方便掌握底层与面试深挖

---

## 9. 排错记录

真实开发过程中的问题与修复记录在 `docs/troubleshooting.md`，包括：

1. `data/refund_policy.md` 未保存导致切分空列表 `IndexError`
2. ChromaDB 集合名 `kb` 过短报 `InvalidArgumentError`，改为 `kb_docs`
3. PowerShell 命令漏掉开头点号 `.\` 导致找不到 python
4. Windows 下 ChromaDB 写入静默崩溃，用 `python -X faulthandler` 定位到 `onnxruntime` 访问冲突
5. 检查 `.venv/pyvenv.cfg` 发现虚拟环境基于 Anaconda，DLL 搜索路径被污染；改用独立 Python `D:\python\python.exe` 重建 `.venv` 后解决
6. PowerShell 控制台 UTF-8 中文乱码，改用 Python requests / 明确 charset 验证

---

## 10. Docker

已提供：

- `Dockerfile`
- `docker-compose.yml`
- `.dockerignore`

本机暂未安装 Docker Desktop，实际容器构建待后续补充。本地已通过 Uvicorn 验证接口正常。

---

## 11. 局限与后续优化

- 当前仅单 Agent，未接真实数据库、权限系统和线上监控
- 知识库文档较少，Top-K 检索时容易混入非目标文件片段
- 后续可加入：
  - rerank 重排
  - query 改写
  - 扩充真实业务知识库
  - Redis 缓存与消息队列
  - 接入真实订单系统
  - Docker 实际构建与部署
  - 更细粒度的评测指标（准确率、耗时、token 成本）