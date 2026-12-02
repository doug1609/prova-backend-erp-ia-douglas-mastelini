from pydantic import BaseModel, Field


class PerguntaAgente(BaseModel):

    pergunta: str = Field(min_length=1, max_length=300)