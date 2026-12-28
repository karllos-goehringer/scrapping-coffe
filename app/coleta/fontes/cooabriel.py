from io import StringIO

import pandas as pd
import requests
from bs4 import BeautifulSoup

from app.coleta.fontes.navegador import USER_AGENT
from server.config import FONTES_URLS

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "application/json",
}


def coletar_cooabriel():
    """Retorna as linhas da tabela de cotação, ou None se não houver tabela."""
    resposta = requests.get(FONTES_URLS["cooabriel"], headers=HEADERS, timeout=10)
    resposta.raise_for_status()

    tabela = BeautifulSoup(resposta.text, "html.parser").find("table")
    if not tabela:
        return None

    df_cotacao = pd.read_html(StringIO(str(tabela)))[0]
    return df_cotacao.to_dict(orient="records")
