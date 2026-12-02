from decimal import Decimal
from functools import wraps
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import MetaData, Table, inspect, select, text

from .admin import verificar_admin
from .database import engine

router = APIRouter(prefix='/admin/produtos', tags=['Produtos administrativos'], dependencies=[Depends(verificar_admin)])
PASTA = Path(__file__).resolve().parents[1] / 'media' / 'produtos'


def migrar():
    colunas = {c['name'] for c in inspect(engine).get_columns('produtos')}
    if 'ativo' not in colunas:
        with engine.begin() as conn:
            conn.execute(text('ALTER TABLE produtos ADD COLUMN ativo BOOLEAN NOT NULL DEFAULT TRUE'))
    print('Tabela produtos: campo ativo disponivel.')


def tabela():
    return Table('produtos', MetaData(), autoload_with=engine)


def somente_ativos(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        produtos = func(*args, **kwargs)
        t = tabela()
        with engine.connect() as conn:
            ids = set(conn.execute(select(t.c.id).where(t.c.ativo == True)).scalars())
        return [p for p in produtos if (p['id'] if isinstance(p, dict) else p.id) in ids]
    return wrapper


def produto_ativo(func):
    @wraps(func)
    def wrapper(produto_id, *args, **kwargs):
        t = tabela()
        with engine.connect() as conn:
            existe = conn.execute(select(t.c.id).where(t.c.id == produto_id, t.c.ativo == True)).first()
        if not existe:
            raise HTTPException(404, 'Produto nao encontrado')
        return func(produto_id, *args, **kwargs)
    return wrapper


@router.get('')
def listar():
    t = tabela()
    with engine.connect() as conn:
        return [dict(p) for p in conn.execute(select(t).order_by(t.c.id.desc())).mappings()]


class StatusProduto(BaseModel):
    ativo: bool


@router.patch('/{produto_id}/ativo')
def alterar_status(produto_id: int, dados: StatusProduto):
    t = tabela()
    with engine.begin() as conn:
        if not conn.execute(select(t.c.id).where(t.c.id == produto_id)).first():
            raise HTTPException(404, 'Produto nao encontrado')
        conn.execute(t.update().where(t.c.id == produto_id).values(ativo=dados.ativo))
    return {'id': produto_id, 'ativo': dados.ativo}


def salvar_imagem(arquivo):
    dados = arquivo.file.read(5 * 1024 * 1024 + 1)
    if len(dados) > 5 * 1024 * 1024:
        raise HTTPException(400, 'Imagem excede 5 MB')
    if dados.startswith(b'\xff\xd8\xff'):
        ext = '.jpg'
    elif dados.startswith(b'\x89PNG\r\n\x1a\n'):
        ext = '.png'
    elif dados[:4] == b'RIFF' and dados[8:12] == b'WEBP':
        ext = '.webp'
    else:
        raise HTTPException(400, 'Use imagens JPG, PNG ou WEBP')
    PASTA.mkdir(parents=True, exist_ok=True)
    destino = PASTA / (uuid4().hex + ext)
    destino.write_bytes(dados)
    return destino


@router.put('/{produto_id}')
def editar(produto_id: int, nome: str = Form(...), descricao: str = Form(...), preco: Decimal = Form(...), imagem1: UploadFile | None = File(None), imagem2: UploadFile | None = File(None), imagem3: UploadFile | None = File(None)):
    if not nome.strip() or not descricao.strip() or not preco.is_finite() or preco < 0:
        raise HTTPException(422, 'Dados do produto invalidos')
    t = tabela()
    valores = {'nome': nome.strip(), 'descricao': descricao.strip(), 'preco': preco}
    novos = []
    try:
        with engine.begin() as conn:
            if not conn.execute(select(t.c.id).where(t.c.id == produto_id)).first():
                raise HTTPException(404, 'Produto nao encontrado')
            for campo, arquivo in [('imagem1', imagem1), ('imagem2', imagem2), ('imagem3', imagem3)]:
                if arquivo and arquivo.filename:
                    destino = salvar_imagem(arquivo)
                    novos.append(destino)
                    valores[campo] = '/media/produtos/' + destino.name
            conn.execute(t.update().where(t.c.id == produto_id).values(**valores))
            produto = dict(conn.execute(select(t).where(t.c.id == produto_id)).mappings().one())
    except Exception:
        for destino in novos:
            destino.unlink(missing_ok=True)
        raise
    return produto


if __name__ == '__main__':
    migrar()
