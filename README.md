# RAG local (Ollama + numpy)

Fiz esse projeto pra estudar RAG na prática, sem framework — sem LangChain,
sem LlamaIndex, e sem vector database gerenciado (troquei ChromaDB por busca
vetorial manual com numpy depois de esbarrar em problema de build no
Windows — ver seção "Desafios" abaixo). Queria entender de verdade o que
acontece em cada etapa: chunking, embedding, similaridade de cosseno,
montagem do prompt. Foi parte da minha preparação pra certificação AWS AI
Practitioner (AIF-C01).

## Como rodar

```bash
ollama pull nomic-embed-text
ollama pull llama3.2

pip install -r requirements.txt
python ingest.py
python query.py "quando usar RAG em vez de fine-tuning?"
python query.py "quando usar RAG em vez de fine-tuning?" --no-rag
```

## O que eu vi acontecer na prática

Testei a mesma pergunta, sem contexto nenhum, em dois modelos de tamanhos
diferentes — um local, um via Amazon Bedrock.

**Llama 3.2 (3B, local, sem RAG)** respondeu em **italiano** — sem eu ter
pedido — definindo RAG como "Resizing and Padding" e escrevendo um trecho de
código PyTorch com um parâmetro (`window_size=`) que não existe na API real
do `transformers`. Bem estruturado, plausível, completamente errado.

**Amazon Nova Micro (Bedrock, sem RAG)** não teve essa falha grosseira, mas
cometeu um erro mais sutil: descreveu RAG como técnica que "combina" com
fine-tuning — quando na verdade são abordagens alternativas para problemas
diferentes (conhecimento desatualizado vs. comportamento do modelo).

**Com RAG, nos dois casos**, a resposta veio correta e com a fonte citada.

O padrão: modelo menor alucina de forma óbvia (fato inventado, até troca de
idioma); modelo maior alucina de forma sutil (confusão conceitual,
plausível o bastante pra enganar quem ainda tá aprendendo o assunto). RAG
resolve os dois, independente do tamanho do modelo — não é uma muleta pra
modelo fraco, é mitigação de alucinação em geral.

## Desafios (pra quem for reproduzir)

- `chroma-hnswlib` (dependência do ChromaDB) falha ao instalar no Windows
  sem o Visual C++ Build Tools. Troquei o vector store por numpy puro —
  pra um corpus pequeno, busca por força bruta é instantânea e remove a
  dependência de compilação nativa inteira.
- Múltiplos Pythons instalados na mesma máquina (venv de outra ferramenta na
  frente no PATH) fazia `pip install` e `python` apontarem pra
  interpretadores diferentes. Resolvido chamando o interpretador certo pelo
  caminho completo.

## Experimentos que valem a pena rodar

- **Mude o tamanho do chunk** (`CHUNK_SIZE`/`CHUNK_OVERLAP` em `ingest.py`).
- **Mude o `--k`** (quantos chunks recuperar).
- **Pergunte algo fora da base** e veja se o modelo admite que não sabe.
- **Troque o corpus** — qualquer pasta de `.md`/`.txt` funciona.

## Mapeamento para Bedrock

Portei esse mesmo pipeline pro Amazon Bedrock Knowledge Bases. Lição extra
de infraestrutura: o "quick create" do console sugere OpenSearch Serverless
como vector store, com piso de ~$700/mês cobrado mesmo com índice vazio.
Usei o Bedrock Managed Knowledge Base (lançado em junho/2026) em vez disso —
billing por uso real, sem esse piso.
