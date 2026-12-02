from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verificar_token
from app.schemas.agente import PerguntaAgente
from app.services.agente import executar_agente


router = APIRouter(
    prefix="/agente",
    tags=["Agente IA"],
    dependencies=[Depends(verificar_token)]
)


@router.post("/perguntar")
def perguntar(
    dados: PerguntaAgente,
    db: Session = Depends(get_db)
):
    resposta = executar_agente(db, dados.pergunta)

    if resposta is None:
        raise HTTPException(
            status_code=422,
            detail="Pergunta nao reconhecida pelo agente"
        )

    return resposta