from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.coleta.agendamento import agendar_coleta
from app.coleta.router import router as coleta_router
from app.cotacoes.router import router as cotacoes_router
from app.historico.router import router as historico_router
from app.saude.router import router as saude_router
from server.config import APP_TITLE
from server.rate_limit import configurar_rate_limit
from server.scheduler import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    agendar_coleta(scheduler)
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)


def criar_app() -> FastAPI:
    app = FastAPI(title=APP_TITLE, lifespan=lifespan)
    configurar_rate_limit(app)

    app.include_router(saude_router)
    app.include_router(coleta_router)
    app.include_router(cotacoes_router)
    app.include_router(historico_router)
    return app


app = criar_app()
