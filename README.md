# Robô de negociação de criptomoedas com médias móveis

Robô em Python que negocia o par DOGEUSDT na Binance com base no cruzamento
das médias móveis simples de 9 e 21 períodos, em velas de 1 minuto.
Projeto desenvolvido para TCC da UNIFACCAMP.

## Requisitos
- Python 3.14
- Chave de API da Binance com permissão apenas para negociação à vista, sem permissão de saque

## Instalação
```
py -m pip install -r requirements.txt
```

## Configuração
Cadastre nas variáveis de ambiente do Windows:
- BINANCE_TESTNET_API_KEY e BINANCE_TESTNET_API_SECRET (ambiente de testes)
- BINANCE_API_KEY e BINANCE_API_SECRET (conta real)

Escolha o modo na variável TESTNET do bot.py (True = testes, False = conta real).

## Execução
py bot.py

As operações são gravadas em operacoes_real.csv ou operacoes_teste.csv.
