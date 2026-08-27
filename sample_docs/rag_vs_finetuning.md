# RAG vs Fine-tuning vs Prompt Engineering

Três formas de adaptar um foundation model a um domínio específico, com custos e efeitos diferentes.

Prompt engineering (few-shot, chain-of-thought) muda o comportamento apenas na requisição atual, sem custo de infraestrutura adicional além da chamada de inferência. Efeito é temporário e limitado pelo tamanho da janela de contexto do modelo.

RAG (Retrieval-Augmented Generation) injeta conhecimento externo no momento da inferência, recuperando trechos relevantes de uma base vetorial e anexando ao prompt. Reduz alucinação em domínios específicos sem retreinar o modelo. O conhecimento pode ser atualizado a qualquer momento apenas reindexando os documentos, sem novo treinamento. Custo principal é a infraestrutura de busca vetorial e o overhead de tokens de contexto em cada chamada.

Fine-tuning ajusta os pesos do modelo com um dataset supervisionado, mudando o comportamento base do modelo de forma persistente (estilo de resposta, terminologia, formato). É a opção certa quando o problema é de comportamento/estilo, não de conhecimento factual desatualizado. Fine-tuning não resolve bem desatualização de conhecimento, porque qualquer mudança de fato exige retreinar. Custo de treino é maior e a atualização é lenta comparada a RAG.

Regra prática: conhecimento que muda com frequência ou é muito específico de domínio -> RAG. Comportamento/formato/estilo consistente -> fine-tuning. Ajuste pontual e simples -> prompt engineering.
