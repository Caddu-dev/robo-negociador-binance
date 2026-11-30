import csv
import os
import time
from datetime import datetime
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

from binance.client import Client

TESTNET = False
PAR = "DOGEUSDT"
MOEDA = "DOGE"
INTERVALO = Client.KLINE_INTERVAL_1MINUTE
MEDIA_CURTA = 9
MEDIA_LONGA = 21
VALOR_COMPRA = 2
PASTA = Path(__file__).parent
ARQUIVO_CSV = PASTA / ("operacoes_teste.csv" if TESTNET else "operacoes_real.csv")
PREFIXO_CHAVE = "BINANCE_TESTNET" if TESTNET else "BINANCE"


def medias(precos: list[float]) -> tuple[float, float]:
    """Média dos últimos 9 e dos últimos 21 preços."""
    return sum(precos[-MEDIA_CURTA:]) / MEDIA_CURTA, sum(precos[-MEDIA_LONGA:]) / MEDIA_LONGA


def decidir(precos: list[float], comprado: bool) -> str:
    """Compara as médias de agora com as da vela anterior: 'compra', 'venda' ou 'nada'."""
    curta_ant, longa_ant = medias(precos[:-1])
    curta, longa = medias(precos)
    if not comprado and curta_ant <= longa_ant and curta > longa:
        return "compra"
    if comprado and curta_ant >= longa_ant and curta < longa:
        return "venda"
    return "nada"


def vender_tudo(client: Client, passo: Decimal) -> None:
    saldo = Decimal(client.get_asset_balance(asset=MOEDA)["free"])
    quantidade = saldo.quantize(passo, rounding=ROUND_DOWN)
    client.order_market_sell(symbol=PAR, quantity=f"{quantidade:f}")


def registrar(acao: str, preco: float) -> None:
    novo = not ARQUIVO_CSV.exists()
    with ARQUIVO_CSV.open("a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        if novo:
            escritor.writerow(["data_hora", "acao", "preco"])
        escritor.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), acao, str(preco).replace(".", ",")])


def main() -> None:
    client = Client(os.environ[f"{PREFIXO_CHAVE}_API_KEY"], os.environ[f"{PREFIXO_CHAVE}_API_SECRET"],
                    testnet=TESTNET, requests_params={"timeout": 20})
    filtros = client.get_symbol_info(PAR)["filters"]
    passo = Decimal(next(f["stepSize"] for f in filtros if f["filterType"] == "LOT_SIZE")).normalize()
    print("Modo:", "TESTE" if TESTNET else "REAL")
    print("Saldo em USDT:", client.get_asset_balance(asset="USDT")["free"])
    comprado = Decimal(client.get_asset_balance(asset=MOEDA)["free"]) >= passo
    ultima_vela = None
    print("Bot iniciado. Feche a janela para parar.")

    while True:
        try:
            velas = client.get_klines(symbol=PAR, interval=INTERVALO, limit=MEDIA_LONGA + 2)[:-1]
            if velas[-1][0] != ultima_vela:
                ultima_vela = velas[-1][0]
                precos = [float(v[4]) for v in velas]
                acao = decidir(precos, comprado)
                if acao == "compra":
                    client.order_market_buy(symbol=PAR, quoteOrderQty=VALOR_COMPRA)
                elif acao == "venda":
                    vender_tudo(client, passo)
                if acao != "nada":
                    comprado = acao == "compra"
                    registrar(acao, precos[-1])
                print(datetime.now().strftime("%H:%M"), acao, precos[-1])
        except Exception as erro:
            print("Erro:", erro)
        time.sleep(20)


if __name__ == "__main__":
    main()