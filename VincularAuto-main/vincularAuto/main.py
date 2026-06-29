"""
vincularAuto — busca e seleção de produtos no Bling.

Fluxo:
  1. Lê SKUs de data/skus.xlsx
  2. Faz login no Bling
  3. Para cada SKU: busca → seleciona os resultados
  4. Aguarda ação manual do usuário
"""

import os
import time
from datetime import datetime

import pandas as pd

import config
from src.browser import criar_driver
from src.auth import fazer_login
from src.produtos import abrir_pagina_produtos, buscar_sku, selecionar_todos, fechar_overlays, sincronizar_estoque_lojas


def _validar_config():
    if not config.EMAIL or not config.SENHA:
        raise SystemExit("❌ Configure BLING_EMAIL e BLING_SENHA no arquivo .env")
    if not os.path.exists(config.PLANILHA_INPUT):
        raise SystemExit(f"❌ Planilha não encontrada: {config.PLANILHA_INPUT}")


def _carregar_skus() -> list[str]:
    df = pd.read_excel(config.PLANILHA_INPUT)
    if config.COLUNA_SKU not in df.columns:
        raise SystemExit(
            f"❌ Coluna '{config.COLUNA_SKU}' não encontrada. "
            f"Colunas disponíveis: {list(df.columns)}"
        )
    df[config.COLUNA_SKU] = df[config.COLUNA_SKU].astype(str).str.strip()
    skus = df.loc[
        (df[config.COLUNA_SKU].str.len() > 0) &
        (df[config.COLUNA_SKU].str.lower() != "nan"),
        config.COLUNA_SKU,
    ].tolist()
    if not skus:
        raise SystemExit("❌ Nenhum SKU válido encontrado na planilha.")
    return skus


def _log(path: str, linha: str):
    with open(path, "a", encoding="utf-8") as f:
        f.write(linha + "\n")


def main():
    _validar_config()
    skus = _carregar_skus()
    print(f"📋 {len(skus)} SKUs carregados\n")

    driver, wait, _ = criar_driver()

    fazer_login(driver, wait)
    abrir_pagina_produtos(driver, wait)

    for i, sku in enumerate(skus, 1):
        print(f"🔎 ({i}/{len(skus)}) {sku}")
        try:
            buscar_sku(driver, wait, sku)
            tem_resultados = selecionar_todos(driver, wait)

            if not tem_resultados:
                print("  ℹ️  Sem resultados.")
                _log(config.LOG_OK, f"{i}\t{sku}\t{datetime.now().isoformat()}\tSEM_RESULTADOS")
                continue

            _log(config.LOG_OK, f"{i}\t{sku}\t{datetime.now().isoformat()}\tSELECIONADO")
            time.sleep(config.DELAY_ENTRE_SKUS)

        except Exception as e:
            print(f"  ⚠️  Erro: {e}")
            _log(config.LOG_ERR, f"{i}\t{sku}\t{datetime.now().isoformat()}\t{e}")
            fechar_overlays(driver)
            time.sleep(0.3)

    print("\n✅ Todos os SKUs selecionados.")

    try:
        sincronizar_estoque_lojas(driver, wait)
        _log(config.LOG_OK, f"SYNC\t-\t{datetime.now().isoformat()}\tSINCRONIZADO")
    except Exception as e:
        print(f"⚠️  Erro na sincronização: {e}")
        _log(config.LOG_ERR, f"SYNC\t-\t{datetime.now().isoformat()}\t{e}")

    print("\nO navegador permanece aberto para sua ação.")
    input("🔒 Pressione ENTER para encerrar o navegador...")
    driver.quit()


if __name__ == "__main__":
    main()
