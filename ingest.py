import argparse
import re
from pathlib import Path

import chromadb
import ollama

EMBED_MODEL = "nomic-embed-text"
CHUNK_SIZE = 300      # palavras por chunk
CHUNK_OVERLAP = 50    # palavras repetidas entre chunks consecutivos


def load_documents(docs_dir: Path) -> list[tuple[str, str]]:
    paths = sorted(docs_dir.glob("*.md")) + sorted(docs_dir.glob("*.txt"))
    return [(p.name, p.read_text(encoding="utf-8")) for p in paths]


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    words = re.split(r"\s+", text.strip())
    chunks, start = [], 0
    while start < len(words):
        end = start + size
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = end - overlap
    return chunks


def main(docs_dir: str, db_dir: str, collection_name: str) -> None:
    client = chromadb.PersistentClient(path=db_dir)
    collection = client.get_or_create_collection(collection_name)

    docs = load_documents(Path(docs_dir))
    if not docs:
        raise SystemExit(f"nenhum .md/.txt encontrado em {docs_dir}")

    ids, texts, metadatas, embeddings = [], [], [], []
    for source, content in docs:
        for i, chunk in enumerate(chunk_text(content)):
            vector = ollama.embeddings(model=EMBED_MODEL, prompt=chunk)["embedding"]
            ids.append(f"{source}::{i}")
            texts.append(chunk)
            metadatas.append({"source": source, "chunk_index": i})
            embeddings.append(vector)

    collection.upsert(ids=ids, documents=texts, metadatas=metadatas, embeddings=embeddings)
    print(f"{len(ids)} chunks indexados em '{db_dir}' (collection='{collection_name}')")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--docs", default="sample_docs")
    parser.add_argument("--db", default="chroma_db")
    parser.add_argument("--collection", default="aif_notes")
    args = parser.parse_args()
    main(args.docs, args.db, args.collection)
