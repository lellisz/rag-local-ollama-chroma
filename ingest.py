import argparse
import json
import re
from pathlib import Path

import numpy as np
import ollama

EMBED_MODEL = "nomic-embed-text"
CHUNK_SIZE = 300
CHUNK_OVERLAP = 50


def load_documents(docs_dir: Path):
    paths = sorted(docs_dir.glob("*.md")) + sorted(docs_dir.glob("*.txt"))
    return [(p.name, p.read_text(encoding="utf-8")) for p in paths]


def chunk_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    words = re.split(r"\s+", text.strip())
    chunks, start = [], 0
    while start < len(words):
        end = start + size
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = end - overlap
    return chunks


def main(docs_dir: str, db_path: str):
    docs = load_documents(Path(docs_dir))
    if not docs:
        raise SystemExit(f"nenhum .md/.txt encontrado em {docs_dir}")

    records, vectors = [], []
    for source, content in docs:
        for i, chunk in enumerate(chunk_text(content)):
            vector = ollama.embeddings(model=EMBED_MODEL, prompt=chunk)["embedding"]
            records.append({"source": source, "chunk_index": i, "text": chunk})
            vectors.append(vector)

    np.save(f"{db_path}.npy", np.array(vectors, dtype=np.float32))
    Path(f"{db_path}.json").write_text(json.dumps(records, ensure_ascii=False, indent=2))
    print(f"{len(records)} chunks indexados em {db_path}.npy / {db_path}.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", default="sample_docs")
    parser.add_argument("--db", default="vector_store")
    args = parser.parse_args()
    main(args.docs, args.db)
