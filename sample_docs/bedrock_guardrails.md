# Amazon Bedrock Guardrails

Guardrails são políticas configuráveis aplicadas entre o usuário e o foundation model, independentes do modelo escolhido. Funcionam tanto na entrada (prompt do usuário) quanto na saída (resposta do modelo).

Categorias principais: filtro de conteúdo (bloqueia categorias como violência, ódio, conteúdo sexual, com níveis de sensibilidade ajustáveis), tópicos negados (bloqueia assuntos definidos pela política, como aconselhamento financeiro específico), filtro de palavras (bloqueio literal de termos ou frases), redação de informação sensível (detecta e mascara PII como CPF, e-mail, número de cartão) e verificação de fundamentação (contextual grounding, compara a resposta do modelo com a fonte fornecida via RAG para reduzir alucinação).

Ponto importante para casos de uso: guardrails funcionam como camada de governança centralizada, aplicável a múltiplos modelos e aplicações ao mesmo tempo, sem precisar reimplementar a lógica de moderação em cada aplicação separadamente. Isso é diferente de colocar a instrução de moderação apenas no prompt do sistema, que depende do modelo respeitar a instrução e não é auditável nem centralizado.

Guardrails não substituem controle de acesso (IAM) nem criptografia — são uma camada de conteúdo e comportamento, não de segurança de infraestrutura.
