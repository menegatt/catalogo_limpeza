import re
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.database import engine
from app.models import ItemPedido, Pedido, Produto

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


class ItemEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    produto_id: int = Field(gt=0, strict=True)
    quantidade: int = Field(gt=0, le=2_147_483_647, strict=True)


class PedidoEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nome_cliente: str = Field(min_length=2, max_length=150)
    cpf: str
    email: str = Field(
        max_length=254,
        pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$",
    )
    cep: str
    logradouro: str = Field(min_length=1, max_length=150)
    numero: str = Field(min_length=1, max_length=15)
    complemento: str | None = Field(default=None, max_length=100)
    bairro: str = Field(min_length=1, max_length=100)
    cidade: str = Field(min_length=1, max_length=100)
    uf: str = Field(pattern=r"^[A-Z]{2}$")
    forma_pagamento: Literal["pix", "cartao", "dinheiro"]
    itens: list[ItemEntrada] = Field(min_length=1)

    @field_validator("cep")
    @classmethod
    def validar_cep(cls, valor: str) -> str:
        if not re.fullmatch(r"[0-9]{5}-?[0-9]{3}", valor):
            raise ValueError("Informe um CEP com 8 dígitos.")
        return valor.replace("-", "")

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, valor: str) -> str:
        formato = r"(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})"
        if not re.fullmatch(formato, valor):
            raise ValueError("Informe um CPF com 11 dígitos.")

        cpf = valor.replace(".", "").replace("-", "")
        if len(set(cpf)) == 1:
            raise ValueError("CPF inválido.")

        for posicao in (9, 10):
            soma = sum(
                int(cpf[i]) * (posicao + 1 - i)
                for i in range(posicao)
            )
            resto = soma % 11
            esperado = 0 if resto < 2 else 11 - resto
            if int(cpf[posicao]) != esperado:
                raise ValueError("CPF inválido.")

        return cpf


@router.post("", status_code=201)
def criar_pedido(dados: PedidoEntrada):
    ids = {item.produto_id for item in dados.itens}

    with Session(engine) as sessao, sessao.begin():
        consulta = (
            select(Produto)
            .where(Produto.id.in_(ids))
            .where(text("produtos.ativo = 1"))
            .with_for_update()
        )
        produtos = {p.id: p for p in sessao.scalars(consulta)}

        itens_pedido = []
        total = Decimal("0.00")

        for item in dados.itens:
            produto = produtos.get(item.produto_id)
            if produto is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Produto {item.produto_id} não encontrado.",
                )

            total += produto.preco * item.quantidade
            itens_pedido.append(
                ItemPedido(
                    produto_id=produto.id,
                    quantidade=item.quantidade,
                    preco_unitario=produto.preco,
                )
            )

        if total > Decimal("9999999999.99"):
            raise HTTPException(422, "O total excede o limite do pedido.")

        pedido = Pedido(**dados.model_dump(exclude={"itens"}), total=total)
        sessao.add(pedido)
        sessao.flush()

        for item_pedido in itens_pedido:
            item_pedido.pedido_id = pedido.id
        sessao.add_all(itens_pedido)

        resposta = {
            "mensagem": "Pedido registrado com sucesso.",
            "pedido_id": pedido.id,
            "total": str(total),
        }

    return resposta