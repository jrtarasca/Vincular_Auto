# vincularAuto

Automação para extração de relatórios de produtos no Bling ERP via Selenium.

Para cada SKU informado, o script faz login, busca o produto, seleciona os
resultados e exporta a planilha de vínculo multiloja. Ao final, todos os
relatórios são consolidados num único arquivo Excel.

---

## Estrutura do projeto

```
vincularAuto/
├── main.py               # ponto de entrada
├── config.py             # todas as configurações e constantes
├── requirements.txt
├── .env                  # credenciais (não versionar)
├── .env.example
│
├── src/
│   ├── browser.py        # criação do driver Chrome
│   ├── auth.py           # login no Bling
│   ├── produtos.py       # busca, seleção e exportação
│   └── consolidar.py     # mesclagem dos relatórios
│
├── data/
│   └── skus.xlsx         # planilha de entrada com coluna "SKU"
│
├── output/
│   ├── downloads/        # downloads brutos do Chrome (temporário)
│   ├── relatorios/       # um arquivo por SKU, renomeado
│   └── relatorio_completo.xlsx  # saída final consolidada
│
└── logs/
    ├── ok.txt            # SKUs processados com sucesso
    └── err.txt           # SKUs com erro
```

---

## Pré-requisitos

- Python 3.11+
- Google Chrome instalado
- ChromeDriver compatível com sua versão do Chrome

---

## Instalação

```bash
# 1. Clone ou copie o projeto
cd vincularAuto

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure as credenciais
cp .env.example .env
# edite .env com seu e-mail e senha do Bling
```

---

## Configuração

### `.env`

```
BLING_EMAIL=seu@email.com
BLING_SENHA=suasenha
```

### `data/skus.xlsx`

A planilha deve ter obrigatoriamente uma coluna chamada **`SKU`**.
Linhas vazias e `NaN` são ignoradas automaticamente.

| SKU        |
|------------|
| ABC-001    |
| XYZ-999    |

---

## Uso

```bash
python main.py
```

O script abre o Chrome, faz login, processa cada SKU e fecha o navegador ao final.

---

## Saída

| Arquivo/Pasta                       | Conteúdo                                          |
|-------------------------------------|---------------------------------------------------|
| `output/relatorios/<sku>.xlsx`      | Relatório individual de cada SKU                  |
| `output/relatorio_completo.xlsx`    | Todos os relatórios consolidados, com `sku_origem`|
| `logs/ok.txt`                       | SKUs processados: índice, SKU, timestamp, caminho |
| `logs/err.txt`                      | SKUs com erro: índice, SKU, timestamp, mensagem   |

---

## Ajustes de velocidade

Todos os delays estão em `config.py`:

| Variável            | Padrão | Descrição                                  |
|---------------------|--------|--------------------------------------------|
| `WAIT_AFTER_SEARCH` | 2.0 s  | Aguarda o grid carregar após a busca       |
| `WAIT_AFTER_SELECT` | 0.45 s | Pausa após clicar em "Selecionar todos"    |
| `DELAY_ENTRE_SKUS`  | 0.60 s | Intervalo entre um SKU e o próximo         |
| `TIMEOUT_DOWNLOAD`  | 30 s   | Tempo máximo aguardando o arquivo baixar   |
| `MAX_RETRIES`       | 3      | Tentativas para garantir todos selecionados|

---

## Solução de problemas

**Botão Exportar não encontrado**
O Bling pode ter atualizado o HTML. Inspecione o botão no DevTools e ajuste
os seletores em `src/produtos.py` na função `_clicar_exportar`.

**Timeout de download**
Aumente `TIMEOUT_DOWNLOAD` em `config.py` ou verifique sua conexão.

**Login falha**
Confirme as credenciais no `.env` e se o Bling não solicitou verificação
de dois fatores (o script não suporta 2FA).

---

## Adicionando novas ações pós-seleção

O projeto foi desenhado para ser extensível. Para adicionar uma ação diferente
do export (ex: edição em massa, exclusão), implemente uma função em
`src/produtos.py` e chame-a em `main.py` no lugar de `exportar_relatorio`.
