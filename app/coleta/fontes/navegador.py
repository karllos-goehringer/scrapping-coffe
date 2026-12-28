import requests
from bs4 import BeautifulSoup

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
HEADERS_HTML = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9",
}


def baixar_pagina(url):
    resposta = requests.get(url, headers=HEADERS_HTML, timeout=20)
    resposta.raise_for_status()
    return BeautifulSoup(resposta.text, "html.parser")
