import logging

from decimal import Decimal
from redis.exceptions import RedisError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.redis import redis_client
from app.models.produto import Produto
from app.schemas.produto import CadastroProduto, RetornoProduto
from app.repositories import produto as repositorio


logger = logging.getLogger(__name__)


def invalidar_cache(produto_id: int):
    try:
        redis_client.delete(f"produto:{produto_id}")
    except RedisError:
        logger.warning("Nao foi possivel invalidar o cache")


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

    chave = f"produto:{produto_id}"

    try:
        cache = redis_client.get(chave)

        if cache is not None:
            return RetornoProduto.model_validate_json(cache)

    except (RedisError, ValidationError):
        logger.warning("Falha na leitura do cache")

    produto = repositorio.buscar(db, produto_id)

    if produto is None:
        return None

    dados = RetornoProduto.model_validate(produto)

    try:
        redis_client.set(
            chave,
            dados.model_dump_json(),
            ex=60
        )
    except RedisError:
        logger.warning("Falha ao armazenar produto no cache")

    return dados


def atualizar_produto(
    db: Session, produto_id: int, dados: CadastroProduto
):
    produto = repositorio.buscar(db, produto_id)

    if produto is None:
        return None

    produto.nome = dados.nome
    produto.preco = dados.preco
    produto.quantidade_em_estoque = dados.quantidade_em_estoque

    produto = repositorio.salvar(db, produto)

    invalidar_cache(produto_id)

    return produto


def excluir_produto(db: Session, produto_id: int):
    produto = repositorio.buscar(db, produto_id)

    if produto is None:
        return False

    repositorio.excluir(db, produto)

    invalidar_cache(produto_id)

    return True