import os

# 必须在导入 torch / sentence-transformers / rag.generate 之前设置
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

import json
import time
from typing import TypedDict
from dotenv import load_dotenv
from openai import OpenAI
from langgraph.graph import StateGraph, START, END
from agent.tools import search_kb, get_order_status

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    timeout=30,
)

TOOLS_DESC = """
可用工具：
1. search_kb(query): 查售后/退款/商品资料
2. get_order_status(order_id): 查订单状态
只输出JSON: {"tool":"工具名","args":{...}} 或 {"tool":"none","args":{}}
"""


class AgentState(TypedDict, total=False):
    query: str
    tool: str
    args: dict
    result: str
    answer: str
    success: bool


def route_node(state: AgentState):
    prompt = f"{TOOLS_DESC}\n用户问题：{state['query']}\n只输出JSON。"
    try:
        resp = client.chat.completions.create(
            model=os.getenv("MODEL_NAME"),
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        text = resp.choices[0].message.content.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            text = text[start : end + 1]
        data = json.loads(text)
        return {
            "tool": data.get("tool", "none"),
            "args": data.get("args", {}),
        }
    except Exception:
        # 路由失败不崩，退回普通回答
        return {"tool": "none", "args": {}}


def tool_node(state: AgentState):
    tool = state.get("tool", "none")
    args = state.get("args", {})
    try:
        if tool == "search_kb":
            result = search_kb(args.get("query", state["query"]))
        elif tool == "get_order_status":
            result = get_order_status(str(args.get("order_id", "")))
        else:
            result = state["query"]
        return {"result": str(result), "success": True}
    except Exception as e:
        return {"result": f"工具调用失败：{e}", "success": False}


def final_node(state: AgentState):
    if not state.get("success", False):
        return {"answer": "系统暂时不可用，已转人工处理。"}
    return {"answer": str(state.get("result", ""))}


def log_run(state: AgentState, latency: float):
    os.makedirs("docs", exist_ok=True)
    record = {
        "query": state.get("query"),
        "tool": state.get("tool"),
        "args": state.get("args"),
        "latency": round(latency, 2),
        "success": state.get("success"),
        "answer": state.get("answer"),
    }
    with open("docs/agent_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("route", route_node)
    graph.add_node("tool", tool_node)
    graph.add_node("final", final_node)

    graph.add_edge(START, "route")
    graph.add_edge("route", "tool")
    graph.add_edge("tool", "final")
    graph.add_edge("final", END)
    return graph.compile()


app = build_graph()


def run(query: str):
    t0 = time.time()
    state = app.invoke({"query": query})
    log_run(state, time.time() - t0)
    return state


if __name__ == "__main__":
    for q in [
        "退款几天到账",
        "查一下订单1001",
        "查一下订单9999",
        "你好",
    ]:
        state = run(q)
        print(
            q,
            "=> tool:",
            state.get("tool"),
            "| success:",
            state.get("success"),
            "| answer:",
            state.get("answer"),
            flush=True,
        )