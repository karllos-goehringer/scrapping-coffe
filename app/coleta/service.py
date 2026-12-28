import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from app.coleta.fontes import cotacao_do_cafe, noticias_agricolas
from app.coleta.fontes.cccv import coletar_cccv
from app.coleta.fontes.cooabriel import coletar_cooabriel
from server.config import FONTES_ATIVAS
from server.database import colecao

logger = logging.getLogger(__name__)

FONTES_DISPONIVEIS = {
    "cooabriel": ("Cooabriel", coletar_cooabriel),
    "cccv": ("CCCV", coletar_cccv),
    "noticias_agricolas_conilon": ("Notícias Agrícolas (Conilon)", noticias_agricolas.coletar_conilon),
    "noticias_agricolas_painel": ("Notícias Agrícolas (Painel)", noticias_agricolas.coletar_painel),
    "cotacao_do_cafe_es": ("Cotação do Café (ES)", cotacao_do_cafe.coletar_espirito_santo),
    "cotacao_do_cafe_sao_gabriel": ("Cotação do Café (São Gabriel)", cotacao_do_cafe.coletar_sao_gabriel),
}
FONTES = {chave: fonte for chave, fonte in FONTES_DISPONIVEIS.items() if chave in FONTES_ATIVAS}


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


def _sem_horario_de_atualizacao(dados):
    if isinstance(dados, dict):
        return {
            chave: _sem_horario_de_atualizacao(valor)
            for chave, valor in dados.items()
            if chave != "atualizado_em"
        }
    if isinstance(dados, list):
        return [_sem_horario_de_atualizacao(item) for item in dados]
    return dados


def _tem_novidade(coleta, anterior):
    """Indica se alguma fonte trouxe dados diferentes dos da coleta anterior.

    Fontes que falharam são ignoradas: ficar fora do ar não é um dado novo.
    """
    return any(
        coleta[chave]
        and _sem_horario_de_atualizacao(coleta[chave])
        != _sem_horario_de_atualizacao(anterior.get(chave))
        for chave in FONTES
    )


def coletar_e_salvar_cotacoes():
    """Coleta as fontes e salva o resultado, exceto se repetir a última coleta."""
    resposta = coletar_cotacoes_dos_sites()
    anterior = colecao.find_one(sort=[("data_coleta", -1)])

    if anterior and not _tem_novidade(resposta, anterior):
        logger.info("Coleta descartada: sem mudanças em relação à %s.", anterior["_id"])
        return {**resposta, "_id": str(anterior["_id"]), "salva": False}

    resultado_insert = colecao.insert_one(resposta)
    logger.info("Cotações coletadas e salvas. ID: %s", resultado_insert.inserted_id)
    return {**resposta, "_id": str(resultado_insert.inserted_id), "salva": True}
