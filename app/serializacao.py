def serializar_documento(documento):
    documento_serializado = dict(documento)
    documento_serializado.pop("painel_do_cafe", None)
    documento_serializado["_id"] = str(documento_serializado.get("_id"))
    return documento_serializado
