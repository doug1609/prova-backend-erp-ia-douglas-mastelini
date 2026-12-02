from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.produto import Produto


def listar(
    db: Session,
    pagina: int = 1,
    limite: int = 10,
    nome: str | None = None,
    preco_min: Decimal | None = None,
    preco_max: Decimal | None = None,
    estoque_baixo: bool = False
):
    consulta = select(Produto)

    if nome:
        consulta = consulta.where(
            Produto.nome.ilike(f"%{nome}%")
        )

    if preco_min is not None:
        consulta = consulta.where(
            Produto.preco >= preco_min
        )

    if preco_max is not None:
        consulta = consulta.where(
            Produto.preco <= preco_max
        )

    if estoque_baixo:
        consulta = consulta.where(
            Produto.quantidade_em_estoque < 10
        )

    inicio = (pagina - 1) * limite

    consulta = consulta.order_by(Produto.id)
    consulta = consulta.offset(inicio).limit(limite)

    return db.scalars(consulta).all()


def buscar(db: Session, produto_id: int):
    return db.get(Produto, produto_id)


def salvar(db: Session, produto: Produto):
    db.add(produto)
    db.commit()
    db.refresh(produto)

    return produto


def excluir(db: Session, produto: Produto):
    db.delete(produto)
    db.commit()


def consultar_estoque_abaixo(db: Session, quantidade: int):

    consulta = select(Produto).where(
        Produto.quantidade_em_estoque < quantidade
    )

    consulta = consulta.order_by(Produto.id)

    return db.scalars(consulta).all()