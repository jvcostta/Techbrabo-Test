# Desafio Técnico: Cotador API

Solução para o desafio de análise de logs e infraestrutura. O projeto contém um script de automação para análise de métricas de performance e um documento de proposta arquitetural.

## Estrutura do Projeto

* `src/analyzer.py`: Script principal de análise de logs.
* `docs/INFRAESTRUTURA.md`: Respostas da parte teórica (Infraestrutura e Resiliência).
* `data/`: Diretório para armazenar o arquivo de log.

## Pré-requisitos

* Python 3.8+
* Pip

## Ambiente Virtual

Para garantir isolamento das dependências do projeto e evitar conflitos com outros projetos Python instalados na máquina.

### 1. Criando o ambiente virtual

Na raiz do projeto, execute:

```bash
python -m venv venv
💡 Você pode substituir venv por qualquer nome
```
### 2. Ativando o ambiente virtual
- Windows (PowerShell ou CMD)

    ```bash
    venv\Scripts\activate
    ```

- Linux

    ```bash
    source venv/bin/activate
    ```

- macOS
    ```bash
    source venv/bin/activate
    ```
## Instalação

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
    ```
## Execução
1. Gere um server.log na pasta `data` **executando** o comando na raiz do projeto:

    ```bash
    python gerar_logs_teste.py
    ```

2. Agora com os logs, **execute** o analisador:

    ```bash
    python src/analyzer.py
    ```

3. Aguarde e veja no terminal o json gerado, deve se parecer com algo do tipo:

    ```bash
    {
    "total_requests": 1000,
    "error_rate_total_percent": 18.8,
    "error_rate_5xx_percent": 4.6,
    "latency_p95": 1586.2,
    "latency_p99": 2174.91,
    "top_5_error_endpoints": {
        "/details": 34,
        "/proposal": 34,
        "/login": 31,
        "/search": 31,
        "/quote": 29
        }
    }

    --- MONITORAMENTO ATIVO ---
    ALERTA CRÍTICO: Taxa de erros 5xx está em 4.60% (Limite: 2%)
    ALERTA DE PERFORMANCE: Latência P95 está em 1586.20ms (Limite: 800ms)
    ```

## Decisões Técnicas
- Pandas: Escolhido para realizar cálculos estatísticos (percentis) e agrupamentos de forma performática e concisa.

- Regex: Utilizado para garantir robustez no parsing do log, aceitando variações de espaçamento.
