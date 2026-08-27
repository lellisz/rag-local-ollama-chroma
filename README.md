# RAG local (Ollama + Chroma)

Fiz esse projeto pra estudar RAG na prática, sem framework — sem LangChain, sem
LlamaIndex. Queria entender de verdade o que acontece em cada etapa (chunking,
embedding, busca vetorial, montagem do prompt) em vez de só chamar uma função
pronta. Foi parte da minha preparação pra AIF-C01.

## Como rodar

```bash
# 1. Instale o Ollama: https://ollama.com/download
ollama pull nomic-embed-text   # modelo de embedding
ollama pull llama3.2           # modelo de geração (3B, roda numa CPU comum)

# 2. Ambiente Python
cd rag-local
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Usei o `llama3.2` (3B) porque roda bem sem GPU. Se você tiver GPU sobrando, troca
o `GEN_MODEL` em `query.py` por algo maior tipo `llama3.1:8b` — a arquitetura do
pipeline continua a mesma.

## Uso

```bash
python ingest.py                          # indexa sample_docs/ no Chroma
python query.py "quando usar RAG em vez de fine-tuning?"
python query.py "quando usar RAG em vez de fine-tuning?" --no-rag
```

Vale rodar os dois comandos acima e comparar. Sem RAG, o modelo responde só do que
ele já sabe — e pode inventar coisa. Com RAG, a resposta vem ancorada num chunk real
dos documentos, com a fonte citada. Foi exatamente esse comportamento que observei
(veja abaixo).

## O que eu vi acontecer na prática

Perguntei "quando usar RAG em vez de fine-tuning?" das duas formas:

**Com RAG**, a resposta veio certinha, puxando o chunk certo (`rag_vs_finetuning.md`):

> RAG (Retrieval-Augmented Generation) deve ser usado em vez de fine-tuning quando o
> conhecimento que está sendo adaptado é frequentemente atualizado ou é muito
> específico de um domínio. Nesse caso, RAG permite atualizar o conhecimento sem
> precisar retrainar o modelo, o que é mais rápido e eficiente do que fine-tuning.

**Sem RAG**, o modelo simplesmente não sabia o que era RAG nesse contexto — e em vez
de admitir isso, inventou uma definição inteira ("RAG = Randomized Autoencoder") e
construiu uma resposta longa, organizada e completamente errada:

> RAG (Randomized Autoencoder) e o Fine-tuning são dois métodos de aprendizado de
> máquina diferentes [...] É mais adequado para tarefas de classificação e regressão
> [...]

Isso resumiu pra mim, de um jeito bem concreto, por que RAG existe: não é só "dar
mais contexto", é literalmente a diferença entre uma resposta confiável e uma
alucinação bem escrita.

## Experimentos que valem a pena rodar

- **Mude o tamanho do chunk** (`CHUNK_SIZE`/`CHUNK_OVERLAP` em `ingest.py`). Chunk
  pequeno demais corta o raciocínio no meio; grande demais mistura assuntos e gasta
  mais tokens à toa.
- **Mude o `--k`** (quantos chunks recuperar). Baixo demais perde contexto; alto
  demais injeta ruído.
- **Pergunte algo fora da base** (tipo "qual o preço do S3 Glacier?") e veja se o
  modelo admite que não sabe, ou se começa a inventar.
- **Troque o corpus** — qualquer pasta de `.md`/`.txt` funciona, é só reingerir.

## Como isso mapeia pro Bedrock

| Aqui                            | Equivalente gerenciado na AWS                         |
|-----------------------------------|--------------------------------------------------------|
| `nomic-embed-text` (Ollama)      | Titan Embeddings / Cohere Embed (Bedrock)               |
| Chroma persistente                | OpenSearch Serverless / Aurora pgvector (Bedrock KB)    |
| `llama3.2` (Ollama)               | Claude / Titan Text via `bedrock-runtime.invoke_model`  |
| `ingest.py` + `query.py`         | Bedrock Knowledge Bases (ingestão e retrieval gerenciados) |
| `SYSTEM_PROMPT` de grounding      | Bedrock Guardrails — contextual grounding check         |

A ideia é que, depois de entender esse pipeline na unha, portar pra Bedrock KB vira
só trocar a camada de infraestrutura — a lógica de chunk/k/grounding é a mesma.
