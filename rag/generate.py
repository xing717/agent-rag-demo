import os
import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer
from chromadb.config import Settings
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

load_dotenv()

MODEL_NAME = "BAAI/bge-small-zh-v1.5"
DB_PATH = "./chroma_db"
COLLECTION_NAME = "kb_docs"

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    timeout=30,
)
embed_model = SentenceTransformer(MODEL_NAME)


def get_collection():
    ef = SentenceTransformerEmbeddingFunction(model_name=MODEL_NAME)
    chroma_client = chromadb.PersistentClient(
        path=DB_PATH,
        settings=Settings(anonymized_telemetry=False),
    )
    return chroma_client.get_collection(
        COLLECTION_NAME,
        embedding_function=ef,
    )


collection = get_collection()


def retrieve(query: str, top_k: int = 3):
    emb = embed_model.encode([query]).tolist()
    res = collection.query(query_embeddings=emb, n_results=top_k)
    return res["documents"][0], res["metadatas"][0]


def answer(query: str, top_k: int = 3):
    docs, metas = retrieve(query, top_k=top_k)
    context = "\n\n".join(
        [f"[{m['source']}] {d}" for d, m in zip(docs, metas)]
    )
    prompt = f"""你是客服助手。只根据下面资料回答；资料没有就回答“资料中未提及”。尽量指出出处文件名。
资料：
{context}
问题：{query}
"""
    resp = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content, docs, metas


if __name__ == "__main__":
    q = "退款需要几天到账？"
    ans, docs, metas = answer(q)
    print("问题:", q)
    print("命中资料:", [m["source"] for m in metas])
    print("回答:", ans)