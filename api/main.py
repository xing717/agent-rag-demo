import os

# 必须在导入 torch / sentence-transformers 之前设置，避免 Windows OpenMP 冲突
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from rag.generate import answer

app = FastAPI(title="RAG Demo")


class QueryReq(BaseModel):
    query: str
    top_k: int = 3


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query")
def query(req: QueryReq):
    ans, docs, metas = answer(req.query, top_k=req.top_k)
    return JSONResponse(
        content={
            "answer": ans,
            "sources": [m["source"] for m in metas],
        },
        media_type="application/json; charset=utf-8",
    )