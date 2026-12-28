import logging
from datetime import datetime, timezone

from apscheduler.schedulers.base import BaseScheduler

from app.coleta.service import coletar_e_salvar_cotacoes
from server.config import INTERVALO_COLETA_MINUTOS

logger = logging.getLogger(__name__)


def agendar_coleta(scheduler: BaseScheduler):
    scheduler.add_job(
        coletar_e_salvar_cotacoes,
        trigger="interval",
        minutes=INTERVALO_COLETA_MINUTOS,
        id="coleta-cotacoes",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=datetime.now(timezone.utc),
    )
    logger.info(
        "Coleta automática agendada para executar a cada %s minutos.",
        INTERVALO_COLETA_MINUTOS,
    )
