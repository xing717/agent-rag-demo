import json
import argparse
from rag.generate import answer


def normalize(text: str) -> str:
    # 去掉空格和换行，避免“7 个工作日”和“7个工作日”误判
    return text.replace(" ", "").replace("\n", "")


def run(out_path: str = "docs/eval_result.json"):
    results = []
    with open("eval/questions.jsonl", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            ans, docs, metas = answer(item["q"])
            hit = normalize(item["keyword"]) in normalize(ans)
            results.append({
                "question": item["q"],
                "keyword": item["keyword"],
                "hit": hit,
                "answer": ans,
                "sources": [m["source"] for m in metas],
            })

    total = len(results)
    hit_count = sum(1 for r in results if r["hit"])
    print(f"命中率: {hit_count}/{total} = {hit_count / total:.1%}", flush=True)
    for r in results:
        status = "OK" if r["hit"] else "FAIL"
        print(f"[{status}] {r['question']} | sources={r['sources']}", flush=True)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="docs/eval_result.json")
    args = parser.parse_args()
    run(args.out)