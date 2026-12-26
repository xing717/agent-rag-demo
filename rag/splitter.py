def split_text(text: str, chunk_size: int = 500, overlap: int = 80):
    """固定长度切分，overlap 保留上下文，避免关键句被切断。"""
    if not text or not text.strip():
        return []
    
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap  # 往回重叠，防止边界丢语义
        if start < 0:
            break
    return chunks


if __name__ == "__main__":
    text = open("data/refund_policy.md", encoding="utf-8").read()
    print("读取到的文本长度:", len(text))
    chunks = split_text(text)
    print("chunks:", len(chunks))
    if chunks:
        print("第一段:", chunks[0][:200])
    else:
        print("警告：切分结果为空，请检查输入文件是否为空。")