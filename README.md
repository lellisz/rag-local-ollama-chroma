# RAG local (Ollama + Chroma) — projeto de validação AIF-C01

Pipeline de RAG sem framework (sem LangChain/LlamaIndex) para expor cada etapa que o
exame testa: chunking, embedding, vector search, augmentation, generation.

## Setup

```bash
# 1. Instalar Ollama: https://ollama.com/download
ollama pull nomic-embed-text   # embedding model
ollama pull llama3.2           # generation model (3B, roda em CPU)

# 2. Ambiente Python
cd rag-local
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Assumi `llama3.2` (3B) por rodar bem sem GPU. Se tiver GPU com VRAM sobrando, troque
`GEN_MODEL` em `query.py` para `llama3.1:8b` ou `qwen2.5:7b` — resposta mais coerente,
mesma arquitetura de pipeline.

## Uso

```bash
python ingest.py                          # indexa sample_docs/ no Chroma
python query.py "quando usar RAG em vez de fine-tuning?"
python query.py "quando usar RAG em vez de fine-tuning?" --no-rag
```

Rode as duas variantes acima lado a lado. Sem RAG, o modelo responde do conhecimento
paramétrico dele (pode ser genérico, desatualizado ou impreciso sobre nomenclatura
AWS). Com RAG, a resposta cita o chunk de origem e fica ancorada no seu documento —
isso é o mecanismo exato que o exame descreve como "reduzir alucinação sem
retreinar" (Domain 2/3).

## Experimentos que fecham lacuna conceitual

1. **Chunk size.** Mude `CHUNK_SIZE`/`CHUNK_OVERLAP` em `ingest.py` para 50 e depois
   para 800, reingira em coleções diferentes (`--collection chunk50`,
   `--collection chunk800`) e compare os `--k` recuperados na mesma pergunta.
   Chunk pequeno demais fragmenta contexto (recupera trecho sem a frase que completa
   o raciocínio); chunk grande demais dilui a relevância (mistura assunto irrelevante
   no mesmo chunk, gasta mais tokens). É o trade-off que a prova cobra como
   "estratégia de chunking".

2. **k (quantidade recuperada).** Rode com `--k 1` e `--k 8` na mesma pergunta.
   k baixo demais perde contexto necessário; k alto demais injeta ruído e aumenta
   custo de tokens por chamada — mapeia direto para o trade-off de custo/precisão do
   Bedrock Knowledge Bases.

3. **Sem contexto na base.** Pergunte algo que não está nos `sample_docs/` (ex:
   "qual o preço do S3 Glacier?"). Com o `SYSTEM_PROMPT` atual o modelo deve admitir
   que não sabe — teste também retirando essa instrução do prompt e observe se ele
   passa a inventar. Isso é grounding/contextual verification, o mesmo princípio do
   guardrail de "contextual grounding" do Bedrock.

4. **Troque o corpus.** Substitua `sample_docs/` pelos seus próprios documentos (specs
   do PRAXIS, anotações de estudo, PDFs convertidos para `.md`/`.txt`) e reingira.
   O pipeline é genérico — qualquer pasta de `.md`/`.txt` funciona.

## Resultado real observado (RAG vs sem RAG)

Rodando `python query.py "quando usar RAG em vez de fine-tuning?"` nos `sample_docs/`
deste repo (Ollama local, `nomic-embed-text` + `llama3.2` 3B):

**Com RAG** — resposta ancorada no chunk `rag_vs_finetuning.md#0` (distância 196.682,
bem separada dos demais chunks recuperados):

> RAG (Retrieval-Augmented Generation) deve ser usado em vez de fine-tuning quando o
> conhecimento que está sendo adaptado é frequentemente atualizado ou é muito
> específico de um domínio. Nesse caso, RAG permite atualizar o conhecimento sem
> precisar retrainar o modelo, o que é mais rápido e eficiente do que fine-tuning.

**Sem RAG** (`--no-rag`, mesma pergunta, sem contexto) — o modelo não reconhece a
sigla no sentido correto e **aluciona** uma definição inexistente ("RAG = Randomized
Autoencoder"), construindo uma resposta inteira, bem estruturada e confiante, porém
tecnicamente errada:

> RAG (Randomized Autoencoder) e o Fine-tuning são dois métodos de aprendizado de
> máquina diferentes [...] É mais adequado para tarefas de classificação e regressão
> [...]

Esse par de respostas é a evidência mais direta do valor do RAG: o modelo pequeno
(3B) não tem no seu conhecimento paramétrico a definição correta da sigla usada
neste domínio, mas recupera e usa corretamente a definição assim que ela está
disponível como contexto. É exatamente o mecanismo de "grounding" que reduz
alucinação sem retreinar, cobrado no exame (Domain 2/3).

## Mapeamento para Bedrock (Domain 3/5)

| Componente aqui              | Equivalente gerenciado AWS                          |
|-------------------------------|------------------------------------------------------|
| `nomic-embed-text` (Ollama)   | Titan Embeddings / Cohere Embed (Bedrock)             |
| Chroma persistente             | OpenSearch Serverless / Aurora pgvector (Bedrock KB)  |
| `llama3.2` (Ollama)            | Claude / Titan Text via `bedrock-runtime.invoke_model`|
| `ingest.py` + `query.py` manual| Bedrock Knowledge Bases (ingestão e retrieval gerenciados) |
| `SYSTEM_PROMPT` de grounding   | Bedrock Guardrails — contextual grounding check       |

Depois de rodar os 4 experimentos, o próximo passo natural é portar exatamente esse
pipeline para Bedrock KB trocando só essa camada — a lógica de chunk/k/grounding que
você já testou aqui é a mesma que você vai configurar lá.
