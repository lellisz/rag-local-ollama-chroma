# Tipos de Inference no SageMaker

Real-time inference: endpoint fica ativo permanentemente, latência baixa (milissegundos), cobrança por hora enquanto o endpoint existe, independente de tráfego. Adequado para aplicações que precisam de resposta imediata e volume de requisições relativamente constante.

Serverless inference: endpoint escala a zero quando não há requisições, cobrança por uso real (tempo de computação + memória alocada), com cold start quando a primeira requisição chega após período ocioso. Adequado para tráfego intermitente ou imprevisível, onde manter um endpoint always-on desperdiçaria custo.

Batch transform: processa um lote grande de dados de uma vez, sem manter endpoint persistente — o job sobe, processa, e desliga. Adequado quando não há necessidade de resposta em tempo real, como scoring offline de um dataset inteiro.

Asynchronous inference: fila de requisições processadas de forma assíncrona, adequado para payloads grandes (imagens, vídeo) ou processamento que leva mais tempo que o timeout de uma chamada síncrona normal, sem precisar manter o cliente esperando.

Erro comum: usar real-time inference para uma carga de trabalho esporádica e esquecer de deletar o endpoint, gerando cobrança contínua sem uso — o custo de real-time inference é por tempo de existência do endpoint, não por chamada.
