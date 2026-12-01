from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String, Integer, Numeric, DateTime,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Produto(Base):

    __tablename__ = "produtos"

    __table_args__ = (
        CheckConstraint("preco >= 0", name="ck_produto_preco"),
        CheckConstraint(
            "quantidade_em_estoque >= 0",
            name="ck_produto_estoque"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    nome: Mapped[str] = mapped_column(
        String(120), nullable=False
    )

    preco: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    quantidade_em_estoque: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    data_criacao: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    data_atualizacao: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )