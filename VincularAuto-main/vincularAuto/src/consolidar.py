import glob
import os
import pandas as pd
import config


def consolidar() -> str | None:
    """
    Lê todos os arquivos de output/relatorios/, concatena e salva
    em output/relatorio_completo.xlsx com coluna 'sku_origem'.
    Retorna o caminho do arquivo final ou None se não houver dados.
    """
    arquivos = sorted(
        glob.glob(os.path.join(config.REPORTS_DIR, "*.xlsx")) +
        glob.glob(os.path.join(config.REPORTS_DIR, "*.csv"))
    )

    if not arquivos:
        print("⚠️  Nenhum relatório encontrado para consolidar.")
        return None

    partes = []
    for arq in arquivos:
        sku_origem = os.path.splitext(os.path.basename(arq))[0]
        try:
            chunk = (pd.read_excel(arq) if arq.endswith(".xlsx")
                     else pd.read_csv(arq, sep=None, engine="python"))
            chunk.insert(0, "sku_origem", sku_origem)
            partes.append(chunk)
        except Exception as e:
            print(f"  ⚠️  Erro ao ler {os.path.basename(arq)}: {e}")

    if not partes:
        return None

    consolidado = pd.concat(partes, ignore_index=True)
    consolidado.to_excel(config.RELATORIO_FINAL, index=False)

    print(f"✅ Consolidado: {len(partes)} arquivos | {len(consolidado)} linhas")
    print(f"   → {config.RELATORIO_FINAL}")
    return config.RELATORIO_FINAL
