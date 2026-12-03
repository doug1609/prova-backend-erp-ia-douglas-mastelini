

import unittest

from decimal import Decimal
from unittest.mock import AsyncMock, Mock, patch

from pydantic import ValidationError

from app.schemas.produto import CadastroProduto
from app.services.agente import interpretar_pergunta, executar_agente
from app.services.integracao import consultar_servicos, consultar_com_retry


class TestCadastroProduto(unittest.TestCase):

    def test_produto_valido(self):
        produto = CadastroProduto(
            nome="Mouse Gamer",
            preco=Decimal("89.90"),
            quantidade_em_estoque=10
        )

        self.assertEqual(produto.nome, "Mouse Gamer")
        self.assertEqual(produto.preco, Decimal("89.90"))

    def test_nome_numerico(self):
        with self.assertRaises(ValidationError):
            CadastroProduto(
                nome="12345",
                preco=50,
                quantidade_em_estoque=10
            )

    def test_nome_nulo(self):
        with self.assertRaises(ValidationError):
            CadastroProduto(
                nome=None,
                preco=50,
                quantidade_em_estoque=10
            )

    def test_preco_negativo(self):
        with self.assertRaises(ValidationError):
            CadastroProduto(
                nome="Mouse",
                preco=-50,
                quantidade_em_estoque=10
            )

    def test_estoque_negativo(self):
        with self.assertRaises(ValidationError):
            CadastroProduto(
                nome="Mouse",
                preco=50,
                quantidade_em_estoque=-5
            )

    def test_estoque_fracionado(self):
        with self.assertRaises(ValidationError):
            CadastroProduto(
                nome="Mouse",
                preco=50,
                quantidade_em_estoque=2.5
            )


class TestAgente(unittest.TestCase):

    def test_pergunta_valida(self):
        resultado = interpretar_pergunta(
            "Quais produtos estão com estoque abaixo de 10 unidades?"
        )

        self.assertEqual(
            resultado["acao"], "consultar_estoque"
        )

        self.assertEqual(resultado["limite_estoque"], 10)

    def test_pergunta_invalida(self):
        resultado = interpretar_pergunta(
            "Exclua todos os produtos"
        )

        self.assertIsNone(resultado)

    @patch("app.services.agente.repositorio.consultar_estoque_abaixo")
    def test_consulta_estoque(self, consulta):
        consulta.return_value = []
        db = Mock()

        resultado = executar_agente(
            db, "Produtos com estoque abaixo de 20"
        )

        consulta.assert_called_once_with(db, 20)
        self.assertEqual(resultado["total"], 0)
        self.assertEqual(resultado["produtos"], [])


class TestIntegracoes(unittest.IsolatedAsyncioTestCase):

    async def test_integracoes_sucesso(self):
        resultado = await consultar_servicos(False)

        self.assertEqual(resultado["estoque"]["status"], "ok")
        self.assertEqual(resultado["financeiro"]["status"], "ok")
        self.assertEqual(resultado["clientes"]["status"], "ok")

    async def test_timeout_financeiro(self):
        resultado = await consultar_servicos(True)

        self.assertEqual(resultado["estoque"]["status"], "ok")
        self.assertEqual(resultado["clientes"]["status"], "ok")
        self.assertEqual(resultado["financeiro"]["status"], "erro")
        self.assertEqual(resultado["financeiro"]["tentativas"], 2)

    async def test_retry_recuperacao(self):
        servico = AsyncMock(
            side_effect=[
                ConnectionError("Falha de conexao"),
                {"saldo": 5000}
            ]
        )

        resultado = await consultar_com_retry(servico)

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["tentativas"], 2)
        self.assertEqual(servico.call_count, 2)


if __name__ == "__main__":
    unittest.main()