import re
import unicodedata

from app.coleta.fontes.conversao import converter_numero, extrair_data, textos_das_celulas
from app.coleta.fontes.navegador import baixar_pagina

URL_PAINEL = "https://www.noticiasagricolas.com.br/cotacoes/cafe"
URL_CONILON = f"{URL_PAINEL}/cafe-conillon-disponivel-vitoria-es"


def _nome_da_coluna(cabecalho):
    texto = cabecalho.lower()
    if "variação" in texto:
        return "variacao_pontos" if "pontos" in texto else "variacao_percentual"
    if "/lb" in texto:
        return "preco_centavos_usd_libra"
    if "us$" in texto:
        return "preco_usd_tonelada" if "ton" in texto else "preco_usd_saca"
    if "r$" in texto:
        return "preco_brl_saca"
    if "contrato" in texto:
        return "contrato"
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", sem_acento).strip("_")


def _ler_tabela(tabela):
    """Lê uma tabela `cot-fisicas`. A primeira coluna é texto e as demais, números."""
    resultado = {"cotacoes": []}
    colunas = []
    origem = None

    for linha in tabela.find_all("tr"):
        celulas = textos_das_celulas(linha)
        if not celulas:
            continue
        if not colunas:
            colunas = [_nome_da_coluna(celula) for celula in celulas]
        elif celulas[0].startswith("Atualizado em"):
            resultado["atualizado_em"] = extrair_data(celulas[0])
        elif celulas[0].startswith("Dólar:"):
            resultado["dolar"] = converter_numero(celulas[0].removeprefix("Dólar:"))
        elif len(celulas) != len(colunas):
            continue
        elif all(celula == "***" for celula in celulas[1:]):
            # Linha de subtítulo: identifica a origem das linhas seguintes.
            origem = celulas[0]
        else:
            cotacao = {colunas[0]: celulas[0]}
            if colunas[0] == "data":
                cotacao["data"] = extrair_data(celulas[0])
            if origem:
                cotacao["origem"] = origem
            cotacao.update(
                (coluna, converter_numero(celula))
                for coluna, celula in zip(colunas[1:], celulas[1:])
            )
            resultado["cotacoes"].append(cotacao)

    return resultado


def coletar_painel():
    """Retorna todos os indicadores do painel de café, ou None se não houver."""
    pagina = baixar_pagina(URL_PAINEL)

    indicadores = []
    for bloco in pagina.select("div.cotacao"):
        tabela = bloco.select_one("table.cot-fisicas")
        titulo = bloco.find(["h2", "h3"])
        if not tabela or not titulo:
            continue
        dados = _ler_tabela(tabela)
        if dados["cotacoes"]:
            indicadores.append({"indicador": titulo.get_text(" ", strip=True), **dados})

    if not indicadores:
        return None
    return {"fonte": "noticias_agricolas_painel", "indicadores": indicadores}


def coletar_conilon():
    """Retorna os últimos fechamentos do conilon no ES, do mais recente ao mais antigo."""
    pagina = baixar_pagina(URL_CONILON)

    fechamentos = []
    for bloco in pagina.select("div.cotacao"):
        tabela = bloco.select_one("table.cot-fisicas")
        fechamento = bloco.select_one(".fechamento")
        if not tabela or not fechamento:
            continue
        cotacoes = _ler_tabela(tabela)["cotacoes"]
        if cotacoes:
            fechamentos.append({
                "data": extrair_data(fechamento.get_text(" ", strip=True)),
                "cotacoes": cotacoes,
            })

    if not fechamentos:
        return None
    return {"fonte": "noticias_agricolas_conilon", "fechamentos": fechamentos}
