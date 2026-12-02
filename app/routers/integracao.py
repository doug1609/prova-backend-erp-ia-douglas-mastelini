from fastapi import APIRouter, Depends

from app.core.security import verificar_token
from app.services.integracao import consultar_servicos


router = APIRouter(
    prefix="/integracoes",
    tags=["Integracoes"],
    dependencies=[Depends(verificar_token)]
)


@router.get("/resumo")
async def resumo(simular_timeout: bool = False):
    return await consultar_servicos(simular_timeout)