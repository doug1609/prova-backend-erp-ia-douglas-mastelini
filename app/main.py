
from fastapi import FastAPI
from app.schemas.produto import CadastroProduto

# Configuracao inicial da API


app = FastAPI(
    title="ERP - Produtos e Estoque",
    description="Desafio ipm",
    version="1.0.0"
)


@app.get("/")
def inicio():
    return {"mensagem": "Sistema online"}


@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/produtos/validar", tags=["Produtos"])
def validar_produto(produto: CadastroProduto):
    return {
        "mensagem": "Produto validado com sucesso",
        "produto": produto
    }