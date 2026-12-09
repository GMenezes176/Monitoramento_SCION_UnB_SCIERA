import subprocess
import time
import re
from prometheus_client import start_http_server, Gauge

# Definindo as métricas customizadas para o Grafana
LATENCIA = Gauge('scion_global_latency_ms', 'Latência (RTT) ponta a ponta', ['as_destino'])
SALTOS = Gauge('scion_global_hops', 'Quantidade de saltos no melhor caminho', ['as_destino'])

def carregar_destinos():
    alvos = {}
    try:
        with open("destinos.txt", "r") as f:
            for linha in f:
                match = re.search(r'(71-[0-9a-fA-F:]+)\s*(.*)', linha.strip())
                if match:
                    as_id = match.group(1)
                    nome = match.group(2) if match.group(2) else as_id
                    alvos[as_id] = nome
    except FileNotFoundError:
        print("Arquivo destinos.txt não encontrado.")
    return alvos

def varrer_rede():
    destinos = carregar_destinos()
    for as_id, nome_descritivo in destinos.items():
        try:
            # 1. Medir Saltos (showpaths)
            res_paths = subprocess.run(["scion", "showpaths", as_id], capture_output=True, text=True, timeout=10)
            trecho_hops = re.search(r'Hops: \[(.*?)\]', res_paths.stdout)
            qtd_saltos = trecho_hops.group(1).count('>') + 1 if trecho_hops else 0
            SALTOS.labels(as_destino=nome_descritivo).set(qtd_saltos)

            # 2. Medir Latência (traceroute com IP default)
            # Ex: scion traceroute 71-20965,127.0.0.1
            alvo_trace = f"{as_id},127.0.0.1"
            res_trace = subprocess.run(["scion", "traceroute", alvo_trace], capture_output=True, text=True, timeout=20)

            # O traceroute gera várias linhas com tempos (ex: 2.345ms).
            # Pegamos todos e usamos o último (tempos[-1]), que é a latência final.
            tempos = re.findall(r'([\d\.]+)\s*ms', res_trace.stdout)

            if tempos:
                latencia_final = float(tempos[-1])
            else:
                latencia_final = 0.0

            LATENCIA.labels(as_destino=nome_descritivo).set(latencia_final)

        except Exception as e:
            # Em caso de erro (timeout da rede), grava 0.0 para não quebrar o Grafana
            LATENCIA.labels(as_destino=nome_descritivo).set(0.0)

if __name__ == '__main__':
    start_http_server(8000)
    print("Monitor Global ativo na porta 8000. Lendo destinos.txt...")
    while True:
        varrer_rede()
        time.sleep(30)