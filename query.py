import argparse

import chromadb
import ollama

EMBED_MODEL = "nomic-embed-text"
GEN_MODEL = "llama3.2"

SYSTEM_PROMPT = (
    "Responda apenas com base no CONTEXTO fornecido. "
    "Se o contexto não tiver a resposta, diga que não sabe."
)


def retrieve(collection, query: str, k: int):
    vector = ollama.embeddings(model=EMBED_MODEL, prompt=query)["embedding"]
    result = collection.query(query_embeddings=[vector], n_results=k)
    return list(zip(result["documents"][0], result["metadatas"][0], result["distances"][0]))


def build_prompt(query: str, chunks) -> str:
    context = "\n\n".join(f"[{m['source']}#{m['chunk_index']}] {doc}" for doc, m, _ in chunks)
    return f"CONTEXTO:\n{context}\n\nPERGUNTA: {query}"


def ask(query: str, use_rag: bool, k: int, db_dir: str, collection_name: str) -> None:
    chunks = []
    if use_rag:
        client = chromadb.PersistentClient(path=db_dir)
        try:
            collection = client.get_collection(collection_name)
        except Exception:
            raise SystemExit(
                f"collection '{collection_name}' não encontrada em '{db_dir}' — "
                "rode 'python ingest.py' primeiro"
            )
        chunks = retrieve(collection, query, k)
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
        for _, m, dist in chunks:
            print(f"{m['source']}#{m['chunk_index']} (distância={dist:.3f})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--no-rag", action="store_true")
    parser.add_argument("--k", type=int, default=4)
    parser.add_argument("--db", default="chroma_db")
    parser.add_argument("--collection", default="aif_notes")
    args = parser.parse_args()
    ask(args.query, not args.no_rag, args.k, args.db, args.collection)
