import pandas as pd
import re
import json
import sys
import os

# Configuração
LOG_FILE = os.path.join("data", "server.log")

def parse_log_line(line):
    """
    Extrai dados de uma linha de log no formato chave=valor.
    Exemplo: method=GET path=/quote status=200 latency_ms=120
    """
    # Regex para capturar pares chave=valor
    # O regex captura qualquer coisa que não seja espaço após o =
    pattern = r"(\w+)=([^\s]+)"
    matches = re.findall(pattern, line)
    
    if not matches:
        return None
    
    return {key: value for key, value in matches}

def main():
    if not os.path.exists(LOG_FILE):
        print(f"Erro: Arquivo de log não encontrado em {LOG_FILE}")
        sys.exit(1)

    data = []
    
    # 1. Leitura e Parsing
    with open(LOG_FILE, 'r') as f:
        for line in f:
            parsed = parse_log_line(line)
            if parsed:
                data.append(parsed)

    if not data:
        print("Nenhum dado válido encontrado no log.")
        sys.exit(1)

    # Criação do DataFrame
    df = pd.DataFrame(data)

    # Conversão de tipos
    try:
        df['status'] = pd.to_numeric(df['status'], errors='coerce').fillna(0).astype(int)
        df['latency_ms'] = pd.to_numeric(df['latency_ms'], errors='coerce').fillna(0.0)
    except KeyError as e:
        print(f"Erro: O log não contém as colunas necessárias ({e})")
        sys.exit(1)

    # 2. Cálculos [cite: 14, 15, 16, 17]
    total_reqs = len(df)
    
    # Filtros de erro
    errors_total = df[df['status'] >= 400]
    errors_5xx = df[df['status'] >= 500]
    
    # Percentuais
    perc_errors_total = (len(errors_total) / total_reqs) * 100 if total_reqs > 0 else 0
    perc_errors_5xx = (len(errors_5xx) / total_reqs) * 100 if total_reqs > 0 else 0
    
    # Latência (p95 e p99)
    p95 = df['latency_ms'].quantile(0.95)
    p99 = df['latency_ms'].quantile(0.99)

    # 3. Top 5 Endpoints com mais erros
    # Filtra apenas linhas com erro, agrupa por path e conta
    top_errors = errors_total.groupby('path').size().sort_values(ascending=False).head(5)
    top_errors_dict = top_errors.to_dict()

    # 4. Montagem do JSON final
    result = {
        "total_requests": total_reqs,
        "error_rate_total_percent": round(perc_errors_total, 2),
        "error_rate_5xx_percent": round(perc_errors_5xx, 2),
        "latency_p95": round(p95, 2),
        "latency_p99": round(p99, 2),
        "top_5_error_endpoints": top_errors_dict
    }

    # Output JSON no terminal
    print(json.dumps(result, indent=4))

    # 5. Regra de Alerta 
    # "Caso erros 5xx > 2% ou latência p95 > 800ms"
    alerts = []
    if perc_errors_5xx > 2.0:
        alerts.append(f"ALERTA CRÍTICO: Taxa de erros 5xx está em {perc_errors_5xx:.2f}% (Limite: 2%)")
    
    if p95 > 800:
        alerts.append(f"ALERTA DE PERFORMANCE: Latência P95 está em {p95:.2f}ms (Limite: 800ms)")

    if alerts:
        print("\n--- MONITORAMENTO ATIVO ---")
        for alert in alerts:
            print(alert)

if __name__ == "__main__":
    main()