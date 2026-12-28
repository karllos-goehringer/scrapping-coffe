import re
from datetime import date, timedelta

from app.coleta.fontes.conversao import converter_numero, extrair_data, textos_das_celulas
from app.coleta.fontes.navegador import baixar_pagina

URL_BASE = "https://cotacaodocafe.com/cotacao"
URL_ESPIRITO_SANTO = f"{URL_BASE}/cafe-conilon-espirito-santo/"
URL_SAO_GABRIEL = f"{URL_BASE}/cafe-conilon-sao-gabriel-da-palha-es/"

DIAS_HISTORICO = 30


def _ler_tabela(tabela):
    """Lê uma tabela de três colunas: identificação, preço e variação."""
    linhas = []
    for linha in tabela.select("tbody tr"):
        celulas = textos_das_celulas(linha)
        if len(celulas) == 3:
            linhas.append((celulas[0], {
                "preco_brl_saca": converter_numero(celulas[1]),
                "variacao_percentual": converter_numero(celulas[2]),
            }))
    return linhas


def _ultimos_dias(historico):
    # O site anuncia 30 dias, mas a tabela traz mais do que isso.
    if not historico:
        return []
    mais_recente = date.fromisoformat(max(item["data"] for item in historico))
    limite = (mais_recente - timedelta(days=DIAS_HISTORICO)).isoformat()
    return [item for item in historico if item["data"] >= limite]


def _coletar(url, fonte, coluna):
    pagina = baixar_pagina(url)

    cotacoes = []
    historico = []
    for tabela in pagina.select(".table-scroll table"):
        cabecalho = tabela.find("th")
        titulo = cabecalho.get_text(strip=True).lower() if cabecalho else ""
        if titulo == "data":
            historico = [
                {"data": extrair_data(texto), **valores}
                for texto, valores in _ler_tabela(tabela)
                if extrair_data(texto)
            ]
        elif titulo == coluna:
            cotacoes = [
                # Remove observações como "(R$ 10,00 abaixo do Tipo 7)".
                {coluna: re.sub(r"\s*\(R\$.*\)$", "", texto), **valores}
                for texto, valores in _ler_tabela(tabela)
            ]

    if not cotacoes:
        return None

    # A página só exibe "Hoje às 13:00"; a data completa fica nos metadados.
    atualizacao = re.search(r'"dateModified":\s*"([^"]+)"', str(pagina))
    return {
        "fonte": fonte,
        "atualizado_em": atualizacao.group(1) if atualizacao else None,
        "cotacoes": cotacoes,
        "historico": _ultimos_dias(historico),
    }


def coletar_espirito_santo():
    """Retorna os preços do conilon por município do ES e o histórico de Vitória."""
    return _coletar(URL_ESPIRITO_SANTO, "cotacao_do_cafe_es", "local")


def coletar_sao_gabriel():
    """Retorna os preços dos tipos 7 e 8 na Cooabriel e o histórico do tipo 7."""
    return _coletar(URL_SAO_GABRIEL, "cotacao_do_cafe_sao_gabriel", "tipo")
