import os

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from agent.graph import run

CASES = [
    ("退款几天到账", "search_kb"),
    ("哪些商品不支持七天无理由", "search_kb"),
    ("查一下订单1001", "get_order_status"),
    ("查一下订单1002", "get_order_status"),
    ("你好", "none"),
]


def main():
    correct = 0
    for q, expected_tool in CASES:
        state = run(q)
        actual = state.get("tool")
        ok = actual == expected_tool
        correct += int(ok)
        print(
            f"[{'OK' if ok else 'FAIL'}] {q} | expected={expected_tool} actual={actual} | success={state.get('success')}",
            flush=True,
        )
    print(
        f"工具选择正确率: {correct}/{len(CASES)} = {correct / len(CASES):.1%}",
        flush=True,
    )


if __name__ == "__main__":
    main()