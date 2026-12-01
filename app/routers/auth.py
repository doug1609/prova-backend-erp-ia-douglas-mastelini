from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.core.security import autenticar_usuario, gerar_token


router = APIRouter(
    prefix="/auth",
    tags=["Autenticacao"]
)


@router.post("/login")
def login(dados: OAuth2PasswordRequestForm = Depends()):

    if not autenticar_usuario(dados.username, dados.password):
        raise HTTPException(
            status_code=401,
            detail="Usuario ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = gerar_token(dados.username)

    return {
        "access_token": token,
        "token_type": "bearer"
    }