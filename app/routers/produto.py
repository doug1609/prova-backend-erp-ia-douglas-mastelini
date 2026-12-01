
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.produto import CadastroProduto, RetornoProduto
from app.services import produto as servico
from app.core.security import verificar_token


router = APIRouter(
    prefix="/produtos",
    tags=["Produtos"],
    dependencies=[Depends(verificar_token)]
)


@router.post("", response_model=RetornoProduto, status_code=201)
def cadastrar(dados: CadastroProduto, db: Session = Depends(get_db)):
    return servico.cadastrar_produto(db, dados)


@router.get("", response_model=list[RetornoProduto])
def listar(db: Session = Depends(get_db)):
    return servico.listar_produtos(db)


@router.get("/{produto_id}", response_model=RetornoProduto)
def buscar(produto_id: int, db: Session = Depends(get_db)):
    produto = servico.buscar_produto(db, produto_id)

    if produto is None:
        raise HTTPException(
            status_code=404,
            detail="Produto nao encontrado"
        )

    return produto


@router.put("/{produto_id}", response_model=RetornoProduto)
def atualizar(
    produto_id: int,
    dados: CadastroProduto,
    db: Session = Depends(get_db)
):
    produto = servico.atualizar_produto(db, produto_id, dados)

    if produto is None:
        raise HTTPException(
            status_code=404,
            detail="Produto nao encontrado"
        )

    return produto


@router.delete("/{produto_id}", status_code=204)
def excluir(produto_id: int, db: Session = Depends(get_db)):
    excluido = servico.excluir_produto(db, produto_id)

    if not excluido:
        raise HTTPException(
            status_code=404,
            detail="Produto nao encontrado"
        )

    return Response(status_code=204)