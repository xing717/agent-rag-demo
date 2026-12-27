import os
import uuid
import argparse
import chromadb
from chromadb.config import Settings
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from sentence_transformers import SentenceTransformer
from rag.splitter import split_text

MODEL_NAME = "BAAI/bge-small-zh-v1.5"
DB_PATH = "./chroma_db"
COLLECTION_NAME = "kb_docs"


def get_collection(reset: bool = False):
    ef = SentenceTransformerEmbeddingFunction(model_name=MODEL_NAME)
    settings = Settings(anonymized_telemetry=False)
    client = chromadb.PersistentClient(path=DB_PATH, settings=settings)

    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

    return client.get_or_create_collection(
        COLLECTION_NAME,
        embedding_function=ef,
    )


def ingest_all(chunk_size: int = 500, overlap: int = 80, reset: bool = False):
    print("[1/5] 加载向量模型...", flush=True)
    model = SentenceTransformer(MODEL_NAME)

    print("[2/5] 连接 ChromaDB...", flush=True)
    collection = get_collection(reset=reset)

    total = 0
    for filename in sorted(os.listdir("data")):
        if not filename.endswith((".md", ".txt")):
            continue

        path = os.path.join("data", filename)
        text = open(path, encoding="utf-8").read()
        chunks = split_text(text, chunk_size=chunk_size, overlap=overlap)
        if not chunks:
            continue

        embeddings = model.encode(chunks).tolist()
        ids = [str(uuid.uuid4()) for _ in chunks]
        metadatas = [{"source": filename, "chunk": i} for i in range(len(chunks))]

        print(f"[3/5] 写入 {filename} ({len(chunks)} chunks)...", flush=True)
        collection.add(
            embeddings=embeddings,
            documents=chunks,
            ids=ids,
            metadatas=metadatas,
        )
        total += len(chunks)
        print(f"已入库 {filename}: {len(chunks)} chunks", flush=True)

    print(f"[4/5] 入库完成，共 {total} chunks", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunk-size", type=int, default=500)
    parser.add_argument("--overlap", type=int, default=80)
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    ingest_all(args.chunk_size, args.overlap, args.reset)