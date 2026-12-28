import logging

from apscheduler.schedulers.base import BaseScheduler

from app.coleta.service import coletar_e_salvar_cotacoes
from server.config import COLETA_HORARIO_INICIO, COLETA_INTERVALO_HORAS

logger = logging.getLogger(__name__)


def agendar_coleta(scheduler: BaseScheduler):
    horas = sorted(
        (COLETA_HORARIO_INICIO.hour + deslocamento) % 24
        for deslocamento in range(0, 24, COLETA_INTERVALO_HORAS)
    )
    scheduler.add_job(
        coletar_e_salvar_cotacoes,
        trigger="cron",
        hour=",".join(map(str, horas)),
        minute=COLETA_HORARIO_INICIO.minute,
        id="coleta-cotacoes",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=300,
    )
    logger.info(
        "Coleta automática agendada para executar a cada %s hora(s), a partir de %s.",
        COLETA_INTERVALO_HORAS,
        COLETA_HORARIO_INICIO.strftime("%H:%M"),
    )
