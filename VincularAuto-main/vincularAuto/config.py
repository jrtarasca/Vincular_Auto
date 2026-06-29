import os
from dotenv import load_dotenv

load_dotenv()

# Diretórios
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Arquivos
PLANILHA_INPUT = os.path.join(DATA_DIR, "skus.xlsx")
LOG_OK         = os.path.join(LOGS_DIR, "ok.txt")
LOG_ERR        = os.path.join(LOGS_DIR, "err.txt")

# URLs Bling
URL_LOGIN    = "https://www.bling.com.br/login"
URL_INICIO   = "https://www.bling.com.br/inicio#/"
URL_PRODUTOS = "https://www.bling.com.br/b/produtos.php#list"

# Planilha
COLUNA_SKU = "SKU"

# Credenciais
EMAIL = os.getenv("BLING_EMAIL")
SENHA = os.getenv("BLING_SENHA")

# Timeouts e delays (segundos)
TIMEOUT           = 15
WAIT_AFTER_SEARCH = 2.0
WAIT_AFTER_SELECT = 0.45
DELAY_ENTRE_SKUS  = 0.60
MAX_RETRIES       = 3

for _dir in (DATA_DIR, LOGS_DIR):
    os.makedirs(_dir, exist_ok=True)
