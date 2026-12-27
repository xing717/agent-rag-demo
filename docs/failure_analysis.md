# 切分参数对比与失败分析

## 实验 A：chunk_size=40, overlap=10（过碎）
- 入库 chunks：12
- 命中率：19/20 = 95.0%
- 失败题目：
  - 退款需要几天到账？ | sources=['refund_policy.md', 'shipping.md', 'faq.md']
- 原因分析：
  - chunk 过小，关键句可能被切断，关键数字“7个工作日”与上下文分离；
  - top_k=3 下混入其他文件片段，模型未能完整答出关键词。

## 实验 B：chunk_size=80, overlap=20（适中）
- 入库 chunks：6
- 命中率：20/20 = 100.0%
- 失败题目：无
- 说明：关键句完整保留在单个 chunk 内，检索稳定带出答案。

## 实验 C：chunk_size=500, overlap=80（整篇）
- 入库 chunks：3（每个文件 1 chunk）
- 命中率：20/20 = 100.0%
- 现象：所有题目的 sources 均为 ['refund_policy.md', 'faq.md', 'shipping.md'] 三个文件。
- 原因分析：
  - 知识库只有 3 个文件，top_k=3 基本把全部资料都塞进上下文，属于“全召回”导致的 100%，不代表检索能力强；
  - 文档增多后会导致上下文稀释、token 成本和幻觉风险上升。

## 结论
- 最终选择：chunk_size=80, overlap=20
- 原因：既避免 A 的语义切断，又避免 C 的整篇全召回；命中率最高且粒度合理。
- 局限：部分题目 sources 仍混有非目标文件；后续可通过 rerank、query 改写、扩库或调小 top_k 提升精确度。