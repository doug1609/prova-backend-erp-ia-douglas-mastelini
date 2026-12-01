import os
import secrets
import jwt

from datetime import datetime, timedelta, timezone
from pathlib import Path
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer


load_dotenv(Path(__file__).resolve().parents[2] / ".env")

CHAVE_SECRETA = os.environ["JWT_SECRET"]
ALGORITMO = "HS256"

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)


def autenticar_usuario(usuario: str, senha: str):
    usuario_valido = secrets.compare_digest(
        usuario.encode(), os.environ["AUTH_USER"].encode()
    )

    senha_valida = secrets.compare_digest(
        senha.encode(), os.environ["AUTH_PASSWORD"].encode()
    )

    return usuario_valido and senha_valida


def gerar_token(usuario: str):
    dados = {
        "sub": usuario,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=60)
    }

    return jwt.encode(
        dados,
        CHAVE_SECRETA,
        algorithm=ALGORITMO
    )


def verificar_token(token: str = Depends(oauth2_scheme)):
    try:
        dados = jwt.decode(
            token,
            CHAVE_SECRETA,
            algorithms=[ALGORITMO],
            options={"require": ["sub", "exp"]}
        )

        if dados["sub"] != os.environ["AUTH_USER"]:
            raise jwt.InvalidTokenError()

        return dados["sub"]

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Token invalido ou expirado",
            headers={"WWW-Authenticate": "Bearer"}
        )