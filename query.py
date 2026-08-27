import argparse
import json
from pathlib import Path

import numpy as np
import ollama

EMBED_MODEL = "nomic-embed-text"
GEN_MODEL = "llama3.2"

SYSTEM_PROMPT = (
    "Responda apenas com base no CONTEXTO fornecido. "
    "Se o contexto não tiver a resposta, diga que não sabe."
)


def retrieve(db_path: str, query: str, k: int):
    vectors = np.load(f"{db_path}.npy")
    records = json.loads(Path(f"{db_path}.json").read_text(encoding="utf-8"))

    query_vec = np.array(ollama.embeddings(model=EMBED_MODEL, prompt=query)["embedding"])
    vec_norms = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    query_norm = query_vec / np.linalg.norm(query_vec)
    scores = vec_norms @ query_norm

    top_idx = np.argsort(-scores)[:k]
    return [(records[i], float(scores[i])) for i in top_idx]


def build_prompt(query: str, chunks) -> str:
    context = "\n\n".join(f"[{r['source']}#{r['chunk_index']}] {r['text']}" for r, _ in chunks)
    return f"CONTEXTO:\n{context}\n\nPERGUNTA: {query}"


def ask(query: str, use_rag: bool, k: int, db_path: str) -> None:
    chunks = []
    if use_rag:
        chunks = retrieve(db_path, query, k)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(query, chunks)},
        ]
    else:
        messages = [{"role": "user", "content": query}]

    response = ollama.chat(model=GEN_MODEL, messages=messages)

    print("=== RESPOSTA", "(RAG)" if use_rag else "(sem RAG)", "===")
    print(response["message"]["content"])
    if chunks:
        print("\n--- fontes recuperadas ---")
        for r, score in chunks:
            print(f"{r['source']}#{r['chunk_index']} (score={score:.3f})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--no-rag", action="store_true")
    parser.add_argument("--k", type=int, default=4)
    parser.add_argument("--db", default="vector_store")
    args = parser.parse_args()
    ask(args.query, not args.no_rag, args.k, args.db)
