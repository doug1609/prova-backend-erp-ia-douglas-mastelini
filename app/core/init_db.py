from app.core.database import Base, engine
from app.models.produto import Produto


def criar_tabelas():
    Base.metadata.create_all(bind=engine)

    print("Banco de dados inicializado com sucesso")


if __name__ == "__main__":
    criar_tabelas()