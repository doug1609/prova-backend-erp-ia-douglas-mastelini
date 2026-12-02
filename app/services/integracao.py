import asyncio
import logging

from time import perf_counter


logger = logging.getLogger(__name__)


async def consultar_estoque():
    await asyncio.sleep(0.5)

    return {
        "produto": "Monitor Samsung",
        "quantidade": 15
    }


async def consultar_financeiro(simular_timeout: bool):
    if simular_timeout:
        await asyncio.sleep(3)
    else:
        await asyncio.sleep(0.8)

    return {
        "saldo": 5000,
        "pagamento_pendente": False
    }


async def consultar_clientes():
    await asyncio.sleep(1)

    return {
        "cliente": "Cliente Exemplo",
        "ativo": True
    }


async def consultar_com_retry(funcao, *args):
    for tentativa in range(1, 3):

        try:
            resultado = await asyncio.wait_for(
                funcao(*args),
                timeout=1.5
            )

            return {
                "status": "ok",
                "tentativas": tentativa,
                "dados": resultado
            }

        except asyncio.TimeoutError:
            motivo = "Tempo limite excedido"

        except ConnectionError:
            motivo = "Falha de conexao"

        except Exception:
            logger.exception("Falha inesperada no servico")

            return {
                "status": "erro",
                "tentativas": tentativa,
                "mensagem": "Falha interna no servico"
            }

        if tentativa < 2:
            await asyncio.sleep(0.2)

    return {
        "status": "erro",
        "tentativas": 2,
        "mensagem": motivo
    }


async def consultar_servicos(simular_timeout: bool):
    inicio = perf_counter()

    estoque, financeiro, clientes = await asyncio.gather(
        consultar_com_retry(consultar_estoque),
        consultar_com_retry(
            consultar_financeiro, simular_timeout
        ),
        consultar_com_retry(consultar_clientes)
    )

    return {
        "estoque": estoque,
        "financeiro": financeiro,
        "clientes": clientes,
        "tempo_segundos": round(perf_counter() - inicio, 2)
    }