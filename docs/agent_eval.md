# Agent 工具选择评测

## 汇总
- 用例数：5
- 正确数：5
- 正确率：5/5 = 100.0%
- 失败用例：无

## 用例明细

| 问题 | 期望工具 | 实际工具 | 结果 |
|---|---|---|---|
| 退款几天到账 | search_kb | search_kb | OK |
| 哪些商品不支持七天无理由 | search_kb | search_kb | OK |
| 查一下订单1001 | get_order_status | get_order_status | OK |
| 查一下订单1002 | get_order_status | get_order_status | OK |
| 你好 | none | none | OK |

## 说明
- 评测脚本：`eval/run_agent_eval.py`
- 每次运行会调用 `agent.graph.run()`，同时写入 `docs/agent_log.jsonl`
- 除工具选择正确率外，日志中还记录 `latency`、`success`、`args`、`answer`，用于排查失败与观察兜底