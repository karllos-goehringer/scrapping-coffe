from fastapi import APIRouter, Request

from app.coleta.service import coletar_e_salvar_cotacoes
from server.config import LIMITE_COLETA_MANUAL
from server.rate_limit import limiter

router = APIRouter(tags=["Coleta"])


# O slowapi exige o parâmetro `request` para identificar o cliente.
@router.api_route("/coletar-cotacoes", methods=["GET", "POST"])
@limiter.limit(LIMITE_COLETA_MANUAL)
def coletar_cotacoes(request: Request):
    return coletar_e_salvar_cotacoes()
