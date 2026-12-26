# 问题与解决记录

## 2026-12-26 第3天：文本切分时报 IndexError

### 现象
运行 `rag/splitter.py` 时出现：

    IndexError: list index out of range

报错位置：

    print("第一段:", chunks[0][:200])

### 原因
`data/refund_policy.md` 当时未保存/内容为空，读取到的文本长度为 0，`split_text()` 返回空列表 `[]`，再访问 `chunks[0]` 就越界了。

### 排查过程
1. 查看报错行：`chunks[0]` 说明 `chunks` 为空。
2. 检查 `data/refund_policy.md` 是否已输入内容并按 `Ctrl+S` 保存。
3. 检查文件扩展名是否为 `.md`，避免出现 `.md.txt`。
4. 在脚本里增加 `读取到的文本长度` 打印，确认输入文本是否为空。

### 解决
1. 保存 `data/refund_policy.md`，确认内容写入。
2. 在 `split_text()` 中增加空文本保护：

    if not text or not text.strip():
        return []

3. 在 `__main__` 中先打印读取长度，并对空结果给出警告，避免直接索引越界。

### 结果
重新运行后输出：

    读取到的文本长度: 113
    chunks: 1
    第一段: # 退款政策 ...

### 复盘
- 先确认输入数据是否有效，再排查函数逻辑。
- 对空输入做防御式处理，避免边界条件导致程序崩溃。
- 这类“输入为空/未保存导致索引越界”的问题可以写进面试项目排错案例。