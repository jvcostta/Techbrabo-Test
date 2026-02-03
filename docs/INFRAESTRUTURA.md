# Planejamento de Infraestrutura e Resiliência: Cotador-API

## 1. Estratégia de Deploy: Serverless Containers

Para colocar o serviço `cotador-api` em produção, a estratégia escolhida é a utilização de **Serverless Containers** (ex: AWS Fargate ou Google Cloud Run).

Esta abordagem une a portabilidade do Docker com a simplicidade de gestão do Serverless.

### Justificativa da Decisão (Trade-offs)

Para chegar a esta conclusão, analisei as três opções solicitadas sob a ótica de "evitar overengineering" e resolver a latência:

1.  **Virtual Machines (EC2/Droplets):** *Descartada.*
    * **Motivo:** Escalonamento lento. Para reagir a picos de latência e tráfego, subir uma VM nova demora minutos (boot do SO + app). Isso não resolve a indisponibilidade pontual mencionada no incidente.
2.  **Kubernetes (EKS/GKE):** *Descartada (Overengineering).*
    * **Motivo:** Embora poderoso, gerenciar um cluster (Control Plane, Nodes, VPC CNI, Ingress) para **um único serviço** adiciona complexidade operacional e custo desnecessários. O esforço de manutenção supera o benefício.
3.  **Serverless Containers (Escolhida):**
    * **Autoscaling Instantâneo:** Escala de 0 a 1000 instâncias em segundos baseando-se em requisições simultâneas ou CPU, resolvendo diretamente o problema de latência sob carga.
    * **Custo-Eficiência:** Modelo *Pay-as-you-go*. Se o serviço não é usado, o custo tende a zero.
    * **Imutabilidade:** O container que roda em Dev é o mesmo de Prod (evita "na minha máquina funciona").

---

## 2. Observabilidade (Logs, Métricas e Alertas)

A falta de visibilidade clara (erros 5xx vs 4xx misturados) foi a causa da demora no diagnóstico. A nova estrutura propõe:

### Logs Estruturados
* **Formato:** JSON obrigatório. Isso permite indexar campos como `latency_ms`, `method` e `status_code` automaticamente.
* **Ferramenta:** Centralização via **CloudWatch Logs** (AWS) ou **Stack ELK** (Elasticsearch, Logstash, Kibana).
* **Correlação:** Uso de um `Request-ID` único que trafega do Load Balancer até a aplicação para rastrear uma requisição específica.

### Métricas e Alertas
Utilização de **Prometheus** + **Grafana** (ou Datadog) monitorando os "Golden Signals":
* **Latência:** Alerta se p95 > 800ms por 5 minutos consecutivos.
* **Tráfego:** Monitoramento de RPS (Requests per Second) para identificar picos anômalos.
* **Erros:**
    * *Alerta Crítico:* Taxa de erros 5xx > 2% (Aciona Engenheiro on-call).
    * *Alerta Warning:* Aumento súbito de erros 4xx (pode indicar ataque ou mudança de contrato por parte dos clientes).
* **Saturação:** Uso de CPU/Memória dos containers.

---

## 3. Melhorias de Resiliência

Para evitar que falhas pontuais derrubem todo o serviço (efeito dominó):

1.  **Timeouts Agressivos:** Configurar timeouts curtos na comunicação com dependências externas (bancos, APIs de terceiros). É melhor falhar rápido (*fail fast*) e retornar um erro tratado do que deixar a thread travada consumindo recursos.
2.  **Retries com Exponential Backoff:** Em caso de falha de rede temporária, tentar novamente a requisição, mas aumentando o tempo de espera entre as tentativas (ex: 100ms, 200ms, 400ms) para não sobrecarregar o sistema de destino (evitar o problema de "Thundering Herd").
3.  **Circuit Breaker:** Se uma dependência estiver fora do ar (muitos erros 5xx consecutivos), o circuito "abre" e a aplicação para de enviar requisições para lá temporariamente, retornando um erro imediato ou um dado em cache.
4.  **Healthchecks (Liveness & Readiness):**
    * *Liveness:* O orquestrador reinicia o container se ele travar (deadlock).
    * *Readiness:* O Load Balancer só envia tráfego quando a aplicação confirma que terminou de iniciar e conectou ao banco.

---

## 4. Plano de Prevenção (Post-Mortem)

O que faremos para garantir que o incidente não se repita:

1.  **Testes de Carga no CI/CD:** Implementação de testes com **k6** ou **Locust** no pipeline de deploy. Se uma nova versão aumentar a latência média acima do baseline, o deploy é cancelado automaticamente.
2.  **Blameless Post-Mortem:** Após a resolução, documentar a causa raiz (Root Cause Analysis), sem buscar culpados, focando em criar tarefas automáticas para evitar recorrência.
3.  **Graceful Shutdown:** Garantir que, ao escalar para baixo, o container termine de processar as requisições em andamento antes de desligar, evitando erros 502 para o usuário final.