from decimal import Decimal
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.models import Produto

router = APIRouter(prefix="/produtos", tags=["Produtos"])

PASTA_MEDIA = Path(__file__).resolve().parent.parent / "media"
PASTA_PRODUTOS = PASTA_MEDIA / "produtos"
PASTA_PRODUTOS.mkdir(parents=True, exist_ok=True)

LIMITE_BYTES = 5 * 1024 * 1024
EXTENSOES = {"JPEG": ".jpg", "PNG": ".png"}


class ProdutoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    descricao: str
    preco: Decimal
    imagem1: str
    imagem2: str
    imagem3: str


def ler_imagem(arquivo: UploadFile) -> tuple[bytes, str]:
    conteudo = arquivo.file.read(LIMITE_BYTES + 1)
    if len(conteudo) > LIMITE_BYTES:
        raise HTTPException(413, "Cada imagem pode ter até 5 MB.")

    try:
        with Image.open(BytesIO(conteudo)) as imagem:
            extensao = EXTENSOES.get(imagem.format)
            if extensao is None:
                raise HTTPException(422, "Envie as imagens em JPG ou PNG.")
            imagem.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(422, "Um dos arquivos contém uma imagem inválida.")

    return conteudo, extensao


# BACKOFFICE_ETAPA3
from fastapi import Depends as _AdminDepends
from .admin import verificar_admin as _verificar_admin
from .admin_produtos import somente_ativos as _somente_ativos, produto_ativo as _produto_ativo

@router.post('', response_model=ProdutoResposta, status_code=201, dependencies=[_AdminDepends(_verificar_admin)])
def cadastrar_produto(
    nome: str = Form(..., min_length=1, max_length=150),
    descricao: str = Form(..., min_length=1, max_length=5000),
    preco: Decimal = Form(..., ge=0, max_digits=10, decimal_places=2),
    imagem1: UploadFile = File(...),
    imagem2: UploadFile = File(...),
    imagem3: UploadFile = File(...),
):
    nome = nome.strip()
    descricao = descricao.strip()
    if not nome or not descricao:
        raise HTTPException(422, "Preencha o nome e a descrição do produto.")

    imagens = [ler_imagem(arquivo) for arquivo in (imagem1, imagem2, imagem3)]
    arquivos_criados = []
    caminhos = []

    try:
        for conteudo, extensao in imagens:
            destino = PASTA_PRODUTOS / f"{uuid4().hex}{extensao}"
            arquivos_criados.append(destino)
            destino.write_bytes(conteudo)
            caminhos.append(f"/media/produtos/{destino.name}")

        produto = Produto(
            nome=nome,
            descricao=descricao,
            preco=preco,
            imagem1=caminhos[0],
            imagem2=caminhos[1],
            imagem3=caminhos[2],
        )

        with Session(engine) as sessao, sessao.begin():
            sessao.add(produto)
            sessao.flush()
            resposta = ProdutoResposta.model_validate(produto)

    except Exception:
        for arquivo in arquivos_criados:
            arquivo.unlink(missing_ok=True)
        raise

    return resposta


@router.get("", response_model=list[ProdutoResposta])
@_somente_ativos
def listar_produtos(busca: str = ""):
    consulta = select(Produto).order_by(Produto.nome, Produto.id)
    termo = busca.strip()

    if termo:
        consulta = consulta.where(Produto.nome.contains(termo, autoescape=True))

    with Session(engine) as sessao:
        return sessao.scalars(consulta).all()


@router.get("/{produto_id}", response_model=ProdutoResposta)
@_produto_ativo
def detalhar_produto(produto_id: int):
    with Session(engine) as sessao:
        produto = sessao.get(Produto, produto_id)
        if produto is None:
            raise HTTPException(404, "Produto não encontrado.")
        return produto