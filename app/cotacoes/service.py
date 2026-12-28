from app.serializacao import serializar_documento
from server.database import colecao


def obter_ultima_cotacao():
    ultimo_registro = colecao.find_one(sort=[("data_coleta", -1)])
    if not ultimo_registro:
        return {
            "data_coleta": None,
            "cooabriel": None,
            "erros": ["Nenhuma cotação encontrada no histórico."],
        }

    return serializar_documento(ultimo_registro)
