from apscheduler.schedulers.background import BackgroundScheduler

from server.config import FUSO_HORARIO

scheduler = BackgroundScheduler(timezone=FUSO_HORARIO)
