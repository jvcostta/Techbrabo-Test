import random
import datetime
import os

# Cria diretório data se não existir
if not os.path.exists("data"):
    os.makedirs("data")

endpoints = ["/quote", "/proposal", "/login", "/search", "/details", "/status"]
methods = ["GET", "POST", "PUT", "DELETE"]

# Pesos para distribuição realista
# 80% Sucesso | 15% Erro Cliente (4xx) | 5% Erro Servidor (5xx)
STATUS_CHOICES = {
    "success": [200, 201, 204],
    "client_error": [400, 401, 403, 404, 429],
    "server_error": [500, 502, 503, 504]
}

print("Gerando data/server.log com cenário realista...")

with open("data/server.log", "w") as f:
    for _ in range(1000):
        timestamp = datetime.datetime.now().isoformat()
        method = random.choice(methods)
        path = random.choice(endpoints)
        
        # Decide o tipo de resultado baseado em probabilidades
        rand_val = random.random()
        
        if rand_val < 0.05: 
            # 5% de chance de Erro de Servidor (5xx)
            # Simula latência alta em erros de servidor
            status = random.choice(STATUS_CHOICES["server_error"])
            latency = random.randint(500, 3000) 
            
        elif rand_val < 0.20:
            # 15% de chance de Erro de Cliente (4xx) (0.05 a 0.20)
            # Erros 4xx geralmente são rápidos
            status = random.choice(STATUS_CHOICES["client_error"])
            latency = random.randint(10, 100)
            
        else:
            # 80% de chance de Sucesso (2xx)
            status = random.choice(STATUS_CHOICES["success"])
            # Maioria rápido, mas alguns lentos
            if random.random() < 0.1:
                latency = random.randint(800, 2000) # Pico de latência mesmo em sucesso
            else:
                latency = random.randint(20, 300)

        # Formato do desafio
        line = f"{timestamp} method={method} path={path} status={status} latency_ms={latency}\n"
        f.write(line)

print("Arquivo gerado com sucesso! Agora rode o analyzer.py.")