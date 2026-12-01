
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from pydantic import ConfigDict


############################################################################

class CadastroProduto(BaseModel):

    nome: str = Field(min_length=1, max_length=120)
    preco: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    quantidade_em_estoque: int = Field(ge=0, strict=True)

    @field_validator("nome")
    @classmethod
    def verificar_nome(cls, nome: str) -> str:
        nome = nome.strip()

        for letra in nome:
            if letra.isalpha():
                return nome

        raise ValueError("Nome do produto invalido")


#############################################################################


class RetornoProduto(CadastroProduto):

    model_config = ConfigDict(from_attributes=True)

    id: int
    data_criacao: datetime
    data_atualizacao: datetime