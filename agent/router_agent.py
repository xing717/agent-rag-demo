import os

# 必须在导入 torch / sentence-transformers / rag.generate 之前设置
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

import json
from dotenv import load_dotenv
from openai import OpenAI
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


def decide(user_input: str):
    prompt = f"{TOOLS_DESC}\n用户问题：{user_input}\n只输出JSON。"
    resp = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    text = resp.choices[0].message.content.strip()
    text = text.replace("```json", "").replace("```", "").strip()

    # 防止模型偶尔加解释文字：只截取最外层 JSON
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start : end + 1]

    return json.loads(text)


def run(user_input: str):
    d = decide(user_input)
    tool = d.get("tool", "none")
    args = d.get("args", {})

    if tool == "search_kb":
        return {"tool": "search_kb", "result": search_kb(args.get("query", user_input))}

    if tool == "get_order_status":
        return {
            "tool": "get_order_status",
            "result": get_order_status(str(args.get("order_id", ""))),
        }

    return {"tool": "none", "result": user_input}


if __name__ == "__main__":
    for q in ["退款几天到账", "查一下订单1001", "你好"]:
        print(q, "->", run(q), flush=True)