import re

from sqlalchemy.orm import Session

from app.repositories import produto as repositorio
from app.schemas.produto import RetornoProduto


def interpretar_pergunta(pergunta: str):

    pergunta = pergunta.lower().strip().rstrip("?")

    padrao = (
        r"(?:quais produtos (?:estão|estao|possuem|estão com|estao com) "
        r"|produtos com )?"
        r"estoque abaixo de (\d{1,9})(?: unidades)?"
    )

    resultado = re.fullmatch(padrao, pergunta)

    if resultado is None:
        return None

    quantidade = int(resultado.group(1))

    return {
        "acao": "consultar_estoque",
        "limite_estoque": quantidade
    }


def executar_agente(db: Session, pergunta: str):

    acao = interpretar_pergunta(pergunta)

    if acao is None:
        return None

    produtos = repositorio.consultar_estoque_abaixo(
        db,
        acao["limite_estoque"]
    )

    resultado = []

    for produto in produtos:

        dados = RetornoProduto.model_validate(produto)

        resultado.append(
            dados.model_dump(mode="json")
        )

    return {
        "pergunta": pergunta,
        "acao": acao,
        "total": len(resultado),
        "produtos": resultado
    }