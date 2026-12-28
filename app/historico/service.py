import math
from datetime import datetime, timezone

from app.serializacao import serializar_documento
from server.database import colecao


def limpar_mes(mes: int, ano: int):
    inicio_mes = datetime(ano, mes, 1, tzinfo=timezone.utc)
    if mes == 12:
        inicio_proximo_mes = datetime(ano + 1, 1, 1, tzinfo=timezone.utc)
    else:
        inicio_proximo_mes = datetime(ano, mes + 1, 1, tzinfo=timezone.utc)

    resultado = colecao.delete_many({
        "data_coleta": {
            "$gte": inicio_mes.isoformat(),
            "$lt": inicio_proximo_mes.isoformat(),
        }
    })

    return {
        "mensagem": "Registros do período removidos com sucesso.",
        "mes": mes,
        "ano": ano,
        "registros_removidos": resultado.deleted_count,
    }


def listar(pagina: int, limite: int):
    total_documentos = colecao.count_documents({})
    total_paginas = math.ceil(total_documentos / limite) if total_documentos else 0
    pagina = min(pagina, total_paginas) if total_paginas else 1

    documentos = (
        colecao.find()
        .sort("data_coleta", -1)
        .skip((pagina - 1) * limite)
        .limit(limite)
    )

    return {
        "pagina": pagina,
        "limite": limite,
        "total": total_documentos,
        "total_paginas": total_paginas,
        "itens": [serializar_documento(doc) for doc in documentos],
    }
