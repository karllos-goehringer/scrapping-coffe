import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from app.coleta.fontes import cotacao_do_cafe, noticias_agricolas
from app.coleta.fontes.cccv import coletar_cccv
from app.coleta.fontes.cooabriel import coletar_cooabriel
from server.database import colecao

logger = logging.getLogger(__name__)

# Chave na resposta da API -> (nome exibido nos erros, função de coleta)
FONTES = {
    "cooabriel": ("Cooabriel", coletar_cooabriel),
    "cccv": ("CCCV", coletar_cccv),
    "noticias_agricolas_conilon": ("Notícias Agrícolas (Conilon)", noticias_agricolas.coletar_conilon),
    "noticias_agricolas_painel": ("Notícias Agrícolas (Painel)", noticias_agricolas.coletar_painel),
    "cotacao_do_cafe_es": ("Cotação do Café (ES)", cotacao_do_cafe.coletar_espirito_santo),
    "cotacao_do_cafe_sao_gabriel": ("Cotação do Café (São Gabriel)", cotacao_do_cafe.coletar_sao_gabriel),
}


def _buscar_ultima_cooabriel():
    ultimo_registro = colecao.find_one(
        {"cooabriel": {"$ne": None}},
        sort=[("data_coleta", -1)],
    )
    return ultimo_registro["cooabriel"] if ultimo_registro else None


def _coletar_fonte(coletor):
    """Executa o coletor e retorna (dados, erro), sem propagar exceções."""
    try:
        return coletor(), None
    except Exception as e:
        return None, e


def coletar_cotacoes_dos_sites():
    resposta = {
        "data_coleta": datetime.now(timezone.utc).isoformat(),
        **{chave: None for chave in FONTES},
        "erros": [],
    }

    with ThreadPoolExecutor(max_workers=len(FONTES)) as executor:
        coletores = [coletor for _, coletor in FONTES.values()]
        resultados = list(executor.map(_coletar_fonte, coletores))

    for (chave, (nome, _)), (dados, erro) in zip(FONTES.items(), resultados):
        resposta[chave] = dados
        if erro:
            resposta["erros"].append(f"{nome} falhou: {erro}")
        elif not dados:
            resposta["erros"].append(f"{nome} indisponível ou sem dados para a cotação.")

        if chave == "cooabriel" and not dados:
            ultima_cooabriel = _buscar_ultima_cooabriel()
            if ultima_cooabriel:
                resposta["cooabriel"] = ultima_cooabriel
                resposta["erros"].append("Cooabriel indisponível. Utilizando o último valor salvo no histórico.")

    return resposta


def coletar_e_salvar_cotacoes():
    resposta = coletar_cotacoes_dos_sites()
    resultado_insert = colecao.insert_one(resposta)
    resposta["_id"] = str(resultado_insert.inserted_id)
    logger.info("Cotações coletadas e salvas. ID: %s", resposta["_id"])
    return resposta
