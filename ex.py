"""
Análise de Criptomoedas com Python
Extrai dados da API CoinGecko e gera visualizações
"""

import os
import requests
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from datetime import datetime
from sys import argv

sns.set_theme(style="whitegrid")

# URL da API CoinGecko
URL = 'https://api.coingecko.com/api/v3/coins/markets'

# Parâmetros da requisição
params = {
    'vs_currency': 'usd',
    'order': 'market_cap_desc',
    'per_page': 10,
    'page': 1
}

# Extraindo dados da API
try:
    response = requests.get(url=URL, params=params)
    response.raise_for_status()
    dados = response.json()
    print("Dados extraídos com sucesso!")
except requests.HTTPError as exc:
    print(f"Erro ao buscar dados: {exc}")
    exit()
except Exception as exc:
    print(f"Erro: {exc}")
    exit()

# Salvando dados em CSV
timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

if not os.path.exists('./cripto-dados.csv'):
    with open('./cripto-dados.csv', mode='w', encoding='utf8') as fp:
        fp.write('timestamp,nome,simbolo,preco_usd,variacao_24h\n')

with open('./cripto-dados.csv', mode='a', encoding='utf8') as fp:
    for crypto in dados:
        nome = crypto['name']
        simbolo = crypto['symbol'].upper()
        preco = crypto['current_price']
        variacao = crypto.get('price_change_percentage_24h', 0)
        fp.write(f'{timestamp},{nome},{simbolo},{preco},{variacao}\n')

print("Dados salvos em cripto-dados.csv")

# Processando dados com Pandas
df = pd.DataFrame(dados)
df_crypto = df[['name', 'symbol', 'current_price', 'price_change_percentage_24h']].copy()
df_crypto.columns = ['Nome', 'Símbolo', 'Preço (USD)', 'Variação 24h (%)']
df_crypto['Símbolo'] = df_crypto['Símbolo'].str.upper()

# Visualização 1: Gráfico de barras com preços
plt.figure(figsize=(12, 6))

ax = sns.barplot(data=df_crypto, x='Símbolo', y='Preço (USD)', palette='viridis')

for container in ax.containers:
    ax.bar_label(container, fmt='$%.0f')

plt.title('Top 10 Criptomoedas - Preço Atual', fontsize=14, fontweight='bold')
plt.xlabel('Criptomoeda')
plt.ylabel('Preço (USD)')
plt.xticks(rotation=45)
plt.tight_layout()

# Salvando gráfico 1
nome_arquivo = argv[1] if len(argv) > 1 else "cripto"
plt.savefig(f'{nome_arquivo}_precos.png')
print(f"Gráfico salvo: {nome_arquivo}_precos.png")
plt.close()

# Visualização 2: Gráfico de variação 24h
plt.figure(figsize=(12, 6))

cores = ['green' if x > 0 else 'red' for x in df_crypto['Variação 24h (%)']]
ax = sns.barplot(data=df_crypto, x='Símbolo', y='Variação 24h (%)', palette=cores)

for container in ax.containers:
    ax.bar_label(container, fmt='%.2f%%')

plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
plt.title('Variação de Preço nas Últimas 24 Horas', fontsize=14, fontweight='bold')
plt.xlabel('Criptomoeda')
plt.ylabel('Variação (%)')
plt.xticks(rotation=45)
plt.tight_layout()

# Salvando gráfico 2
plt.savefig(f'{nome_arquivo}_variacao.png')
print(f"Gráfico salvo: {nome_arquivo}_variacao.png")

# Exibindo resumo
print("\n--- RESUMO ---")
print(f"Total de criptomoedas: {len(df_crypto)}")
print(f"Maior preço: ${df_crypto['Preço (USD)'].max():.2f}")
print(f"Maior valorização 24h: {df_crypto['Variação 24h (%)'].max():.2f}%")
print(f"Maior desvalorização 24h: {df_crypto['Variação 24h (%)'].min():.2f}%")
print("\nAnálise concluída!")