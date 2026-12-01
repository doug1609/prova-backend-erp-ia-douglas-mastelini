from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.produto import Produto


def listar(db: Session):
    return db.scalars(
        select(Produto).order_by(Produto.id)
    ).all()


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