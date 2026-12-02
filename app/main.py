from fastapi import FastAPI

from app.routers.produto import router as produtos_router
from app.routers.auth import router as auth_router
from app.routers.integracao import router as integracao_router
from app.routers.agente import router as agente_router


# Configuracao inicial da API

app = FastAPI(
    title="ERP - Produtos e Estoque",
    description="Desafio ipm",
    version="1.0.0"
)

app.include_router(produtos_router)
app.include_router(auth_router)
app.include_router(integracao_router)
app.include_router(agente_router)


@app.get("/")
def inicio():
    return {"mensagem": "Sistema online"}


@app.get("/health")
def health_check():
    return {"status": "ok"}