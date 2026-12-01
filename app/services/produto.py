from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.produto import Produto
from app.schemas.produto import CadastroProduto
from app.repositories import produto as repositorio


def cadastrar_produto(db: Session, dados: CadastroProduto):

    produto = Produto(
        nome=dados.nome,
        preco=dados.preco,
        quantidade_em_estoque=dados.quantidade_em_estoque
    )

    return repositorio.salvar(db, produto)


def listar_produtos(
    db: Session,
    pagina: int,
    limite: int,
    nome: str | None,
    preco_min: Decimal | None,
    preco_max: Decimal | None,
    estoque_baixo: bool
):
    return repositorio.listar(
        db,
        pagina,
        limite,
        nome,
        preco_min,
        preco_max,
        estoque_baixo
    )


def buscar_produto(db: Session, produto_id: int):
    return repositorio.buscar(db, produto_id)


def atualizar_produto(
    db: Session, produto_id: int, dados: CadastroProduto
):
    produto = repositorio.buscar(db, produto_id)

    if produto is None:
        return None

    produto.nome = dados.nome
    produto.preco = dados.preco
    produto.quantidade_em_estoque = dados.quantidade_em_estoque

    return repositorio.salvar(db, produto)


def excluir_produto(db: Session, produto_id: int):
    produto = repositorio.buscar(db, produto_id)

    if produto is None:
        return False

    repositorio.excluir(db, produto)

    return True