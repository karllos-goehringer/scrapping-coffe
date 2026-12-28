from pymongo import MongoClient

from server.config import MONGO_COLECAO, MONGO_DB, MONGO_URI

cliente_mongo = MongoClient(MONGO_URI)
db = cliente_mongo[MONGO_DB]
colecao = db[MONGO_COLECAO]
