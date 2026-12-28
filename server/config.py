import os
from datetime import datetime, time

from dotenv import load_dotenv

load_dotenv(override=True)


def _ler_intervalo_horas(valor: str) -> int:
    if not valor.isdecimal() or not 1 <= int(valor) <= 24:
        raise ValueError(f"COLETA_INTERVALO_HORAS deve ser um inteiro de 1 a 24, recebido: {valor!r}")
    return int(valor)


def _ler_horario(valor: str) -> time:
    try:
        return datetime.strptime(valor, "%H:%M").time()
    except ValueError:
        raise ValueError(f"COLETA_HORARIO_INICIO deve estar no formato HH:MM, recebido: {valor!r}") from None


def _ler_url(variavel: str, padrao: str) -> str:
    url = os.getenv(variavel) or padrao
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"{variavel} deve começar com http:// ou https://, recebido: {url!r}")
    return url


def _ler_fontes_ativas(valor: str) -> set[str]:
    ativas = {nome.strip() for nome in valor.split(",") if nome.strip()}
    if not ativas:
        return set(FONTES_URLS)
    desconhecidas = ativas - set(FONTES_URLS)
    if desconhecidas:
        raise ValueError(
            f"FONTES_ATIVAS contém fontes desconhecidas: {', '.join(sorted(desconhecidas))}. "
            f"Disponíveis: {', '.join(FONTES_URLS)}"
        )
    return ativas


APP_TITLE = "API Cotações de Café Integrada"

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo-db:27017/")
MONGO_DB = "cafe_db"
MONGO_COLECAO = "historico_cotacoes"

FUSO_HORARIO = os.getenv("FUSO_HORARIO") or "America/Sao_Paulo"
COLETA_INTERVALO_HORAS = _ler_intervalo_horas(os.getenv("COLETA_INTERVALO_HORAS") or "2")
COLETA_HORARIO_INICIO = _ler_horario(os.getenv("COLETA_HORARIO_INICIO") or "00:00")
LIMITE_COLETA_MANUAL = "5/minute"

FONTES_URLS = {
    "cooabriel": _ler_url("URL_COOABRIEL", "https://cooabriel.coop.br/cotacao-do-dia"),
    "cccv": _ler_url("URL_CCCV", "https://www.cccv.org.br/cotacao/"),
    "noticias_agricolas_conilon": _ler_url(
        "URL_NOTICIAS_AGRICOLAS_CONILON",
        "https://www.noticiasagricolas.com.br/cotacoes/cafe/cafe-conillon-disponivel-vitoria-es",
    ),
    "noticias_agricolas_painel": _ler_url(
        "URL_NOTICIAS_AGRICOLAS_PAINEL",
        "https://www.noticiasagricolas.com.br/cotacoes/cafe",
    ),
    "cotacao_do_cafe_es": _ler_url(
        "URL_COTACAO_DO_CAFE_ES",
        "https://cotacaodocafe.com/cotacao/cafe-conilon-espirito-santo/",
    ),
    "cotacao_do_cafe_sao_gabriel": _ler_url(
        "URL_COTACAO_DO_CAFE_SAO_GABRIEL",
        "https://cotacaodocafe.com/cotacao/cafe-conilon-sao-gabriel-da-palha-es/",
    ),
}
FONTES_ATIVAS = _ler_fontes_ativas(os.getenv("FONTES_ATIVAS") or "")
