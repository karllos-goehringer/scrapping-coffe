from fastapi import APIRouter

router = APIRouter(tags=["Saúde"])


@router.get("/index")
def index_response():
    return {"response": "online"}
