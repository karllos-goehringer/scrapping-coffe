import re
from datetime import datetime


def converter_numero(texto):
    """Converte "R$ 1.594,00" ou "+0,75%" em float; None se não for número."""
    valor = re.sub(r"R\$|%|\s", "", texto).replace(".", "").replace(",", ".")
    try:
        return float(valor)
    except ValueError:
        return None


def extrair_data(texto):
    """Extrai "23/12/2026" ou "23/12/2026 18:59" do texto, em formato ISO."""
    encontrado = re.search(r"(\d{2}/\d{2}/\d{4})(?: (\d{2}:\d{2}))?", texto)
    if not encontrado:
        return None
    data, hora = encontrado.groups()
    if hora:
        return datetime.strptime(f"{data} {hora}", "%d/%m/%Y %H:%M").isoformat()
    return datetime.strptime(data, "%d/%m/%Y").date().isoformat()


def textos_das_celulas(linha):
    return [celula.get_text(" ", strip=True) for celula in linha.find_all(["td", "th"])]
