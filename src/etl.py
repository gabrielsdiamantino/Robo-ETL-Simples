import pandas as pd
import os
from datetime import datetime


RAW_PATH = "../entrada/"
PROCESSED_PATH = "../saida/"
REPORTS_PATH = "../relatorios/"

def ensure_dirs():
    os.makedirs(PROCESSED_PATH, exist_ok=True)
    os.makedirs(REPORTS_PATH, exist_ok=True)

def clean_clientes(df):
    df["nome"] = df["nome"].str.strip().str.replace(r"[^a-zA-ZÀ-ÿ\s]", "", regex=True)
    df["email"] = df["email"].fillna("email_invalido@example.com")
    df["telefone"] = df["telefone"].fillna("00000000000")
    df["cep"] = df["cep"].replace(["XXXXX", "00000"], None)
    return df

def clean_produtos(df):
    df["nome"] = df["nome"].str.strip().str.replace(r"[^a-zA-Z0-9À-ÿ\s]", "", regex=True)
    df["preco"] = pd.to_numeric(df["preco"], errors="coerce")
    df.loc[df["preco"] <= 0, "preco"] = None
    return df

def clean_pedidos(df):
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
    df.loc[df["quantidade"] <= 0, "quantidade"] = None
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    return df

def load_data():
    clientes = pd.read_csv(RAW_PATH + "clientes.csv")
    produtos = pd.read_csv(RAW_PATH + "produtos.csv")
    pedidos = pd.read_csv(RAW_PATH + "pedidos.csv")
    return clientes, produtos, pedidos

def transform_and_save(df, name):
    df.to_csv(PROCESSED_PATH + f"{name}_clean.csv", index=False)

def generate_report(clientes, produtos, pedidos):
    report = f"""
RELATÓRIO DE PROCESSAMENTO - {datetime.now()}

Total Clientes: {len(clientes)}
Total Produtos: {len(produtos)}
Total Pedidos: {len(pedidos)}

Pedidos com quantidade inválida: {len(pedidos[pedidos['quantidade'].isna()])}
Pedidos com data inválida: {len(pedidos[pedidos['data'].isna()])}
Produtos com preço inválido: {len(produtos[produtos['preco'].isna()])}
CEP inválido em clientes: {clientes['cep'].isna().sum()}
"""

    with open(REPORTS_PATH + "relatorio.txt", "w", encoding="utf-8") as f:
        f.write(report)

def main():
    ensure_dirs()

    print("Lendo arquivos...")
    clientes, produtos, pedidos = load_data()

    print("Limpando dados...")
    clientes = clean_clientes(clientes)
    produtos = clean_produtos(produtos)
    pedidos = clean_pedidos(pedidos)

    print("Salvando arquivos limpos...")
    transform_and_save(clientes, "clientes")
    transform_and_save(produtos, "produtos")
    transform_and_save(pedidos, "pedidos")

    print("Gerando relatório...")
    generate_report(clientes, produtos, pedidos)

    print("ETL executado com sucesso! Arquivos gerados em 'saida/' e relatório em 'relatorios/'.")

if __name__ == "__main__":
    main()
