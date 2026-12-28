import requests
from bs4 import BeautifulSoup

from app.coleta.fontes.conversao import converter_numero
from app.coleta.fontes.navegador import USER_AGENT
from server.config import FONTES_URLS

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://www.google.com/",
    "Upgrade-Insecure-Requests": "1",
}


def coletar_cccv():
    """Retorna a cotação do dia e a média mensal, ou None se não houver dados."""
    resposta = requests.get(FONTES_URLS["cccv"], headers=HEADERS, timeout=20)
    resposta.raise_for_status()

    soup = BeautifulSoup(resposta.text, "html.parser")
    tabela = soup.find("table")
    if not tabela:
        return None

    linhas_preenchidas = []
    for linha in tabela.select("tr"):
        celulas = linha.find_all("td")
        if len(celulas) != 4:
            continue

        valores = [
            converter_numero(celula.get_text(" ", strip=True))
            for celula in celulas[1:4]
        ]

        if any(valor is not None for valor in valores):
            linhas_preenchidas.append({
                "identificador": celulas[0].get_text(" ", strip=True),
                "valores": valores,
            })

    if len(linhas_preenchidas) < 2:
        return None

    linha_dia = linhas_preenchidas[-2]
    linha_media = linhas_preenchidas[-1]
    identificador_dia = linha_dia["identificador"]
    try:
        identificador_dia = int(identificador_dia)
    except ValueError:
        pass

    return {
        "fonte": "cccv",
        "cotacao_dia": {
            "dia": identificador_dia,
            "arabica_dura": linha_dia["valores"][0],
            "arabica_rio": linha_dia["valores"][1],
            "conilon": linha_dia["valores"][2],
        },
        "media_mensal": {
            "arabica_dura": linha_media["valores"][0],
            "arabica_rio": linha_media["valores"][1],
            "conilon": linha_media["valores"][2],
        },
    }
