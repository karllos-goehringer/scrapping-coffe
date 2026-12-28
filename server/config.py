import os

from dotenv import load_dotenv

load_dotenv(override=True)

APP_TITLE = "API Cotações de Café Integrada"

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo-db:27017/")
MONGO_DB = "cafe_db"
MONGO_COLECAO = "historico_cotacoes"

INTERVALO_COLETA_MINUTOS = 30
LIMITE_COLETA_MANUAL = "5/minute"
