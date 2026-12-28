from fastapi import APIRouter, Query

from app.historico import service

router = APIRouter(prefix="/historico", tags=["Histórico"])


@router.delete("/limpar")
def limpar_historico_mes(
    mes: int = Query(..., ge=1, le=12),
    ano: int = Query(..., ge=2000, le=2100),
):
    return service.limpar_mes(mes, ano)


# `pagina`, `limite` e `limit` são nomes alternativos de `page` e `per_page`.
@router.get("")
def ver_historico(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    pagina: int | None = Query(None, ge=1),
    limite: int | None = Query(None, ge=1, le=100),
    limit: int | None = Query(None, ge=1, le=100),
):
    # Todos os valores são >= 1, então `or` só descarta os ausentes.
    return service.listar(pagina or page, limite or limit or per_page)
