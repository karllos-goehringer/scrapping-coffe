from fastapi import APIRouter

from app.cotacoes.service import obter_ultima_cotacao

router = APIRouter(tags=["Cotações"])


@router.get("/cotacoes")
def obter_cotacoes():
    return obter_ultima_cotacao()
