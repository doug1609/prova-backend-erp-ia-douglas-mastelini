def alerta_estoque_baixo(
    produto_id: int,
    nome: str,
    quantidade: int
):
    mensagem = (
        f"ALERTA DE ESTOQUE BAIXO: "
        f"Produto {produto_id} - {nome} "
        f"possui apenas {quantidade} unidades"
    )

    print(mensagem, flush=True)

    return mensagem