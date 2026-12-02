from datetime import date, datetime
from decimal import Decimal
import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import (MetaData, Table, Column, Integer, String, DateTime, inspect, select, func, cast, or_, Text)
from .admin import verificar_admin
from .database import engine

router = APIRouter(prefix='/admin/pedidos', tags=['Pedidos administrativos'], dependencies=[Depends(verificar_admin)])
PADRAO = ['pendente', 'confirmado', 'em_preparacao', 'enviado', 'entregue', 'cancelado']
CAMPOS = {
    'cliente': ('nome_cliente','cliente_nome','nome_completo','nome','cliente','comprador','destinatario','cliente_nome_completo','nome_destinatario'),
    'data': ('data_pedido','criado_em','data_criacao','created_at','data','dt_pedido','data_compra','data_hora','criado_at','created_on','data_criacao_pedido'),
    'total': ('valor_total','total','preco_total','total_pedido','valor','total_geral'),
    'rua': ('rua','logradouro','endereco','endereco_entrega','entrega_endereco','endereco_rua','entrega_rua','logradouro_entrega','rua_entrega'),
    'numero': ('numero_endereco','numero','endereco_numero','entrega_numero','numero_entrega'),
    'complemento': ('complemento','endereco_complemento','entrega_complemento','complemento_entrega'),
    'bairro': ('bairro','endereco_bairro','entrega_bairro','bairro_entrega'),
    'cidade': ('cidade','municipio','endereco_cidade','entrega_cidade','cidade_entrega'),
    'uf': ('uf','estado','endereco_uf','endereco_estado','entrega_uf','entrega_estado','estado_entrega','uf_entrega'),
    'cep': ('cep','endereco_cep','entrega_cep','cep_entrega'),
}

def achar(t, nomes):
    return next((t.c[n] for n in nomes if n in t.c), None)

def esquema():
    md = MetaData()
    nomes = inspect(engine).get_table_names()
    if 'pedidos' not in nomes:
        raise RuntimeError('Tabela pedidos nao encontrada. Tabelas: '+', '.join(nomes))
    p = Table('pedidos', md, autoload_with=engine)
    pk = achar(p, ('id','pedido_id','id_pedido','numero_pedido','numero'))
    if pk is None:
        raise RuntimeError('Identificador do pedido nao localizado: '+', '.join(p.c.keys()))
    status = achar(p, ('status','situacao','status_pedido'))
    return p, pk, status

def historico(md):
    return Table('backoffice_historico_pedidos', md,
        Column('id', Integer, primary_key=True, autoincrement=True),
        Column('pedido_id', String(100), nullable=False, index=True),
        Column('administrador_id', Integer, nullable=False),
        Column('administrador', String(100), nullable=False),
        Column('status_anterior', String(100)),
        Column('novo_status', String(100), nullable=False),
        Column('alterado_em', DateTime, nullable=False))

def migrar():
    p, pk, status = esquema()
    if status is None:
        from sqlalchemy import text
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE pedidos ADD COLUMN status VARCHAR(50) NOT NULL DEFAULT 'pendente'"))
    p, pk, status = esquema()
    if not isinstance(status.type, String):
        raise RuntimeError('Tipo de status nao suportado: '+str(status.type))
    historico(MetaData()).create(engine, checkfirst=True)
    print('Pedidos: historico e status disponiveis.')
    print('Campos encontrados: '+', '.join(p.c.keys()))

def valor(d, aliases):
    for key in aliases:
        v = d.get(key)
        if v is not None and v != '' and not isinstance(v, (dict,list)) and not (isinstance(v,str) and v.lstrip().startswith('{')):
            return v
    return None

def dados_relacionados(conn, p, d):
    # Resolve FKs for customer/address when present; never return arbitrary row data to browser.
    extras = []
    for fk in p.foreign_keys:
        if not any(k in fk.parent.name.lower() for k in ('cliente','usuario','endereco','entrega','customer','address','comprador')):
            continue
        v = d.get(fk.parent.name)
        if v is not None:
            row = conn.execute(select(fk.column.table).where(fk.column == v)).mappings().first()
            if row:
                extras.append(dict(row))
    for key, v in d.items():
        if any(k in key.lower() for k in ('cliente','endereco','entrega','comprador','dados')):
            if isinstance(v, str) and v.lstrip().startswith('{'):
                try: v = json.loads(v)
                except ValueError: pass
            if isinstance(v, dict): extras.append(v)
    return extras

def resumo(conn, p, pk, status, d):
    extra = dados_relacionados(conn, p, d)
    def obter(campo):
        for origem in [d]+extra:
            v = valor(origem, CAMPOS[campo])
            if v is not None: return v
        return None
    endereco = {k: obter(k) for k in ('rua','numero','complemento','bairro','cidade','uf','cep')}
    # A column called numero_pedido is never used as the address number.
    if 'numero' in p.c and pk.name == 'numero': endereco['numero'] = None
    return {'id': str(d[pk.name]), 'numero': str(d.get('numero_pedido') or d[pk.name]),
            'cliente': obter('cliente'), 'data': obter('data'), 'total': obter('total'),
            'status': d.get(status.name), 'endereco': endereco}

def opcoes(conn, p, status):
    enum = getattr(status.type, 'enums', None)
    if enum: return list(enum)
    existentes = [str(x) for x in conn.execute(select(status).distinct()).scalars() if x is not None and x != '']
    # Preserve existing casing/values when possible.
    normalizados = {s.casefold().replace(' ', '_'):s for s in existentes}
    resultado = list(dict.fromkeys(existentes + [normalizados.get(s,s) for s in PADRAO]))
    limite = getattr(status.type,'length',None)
    return [s for s in resultado if not limite or len(s) <= limite]

@router.get('')
def listar(busca: str = '', data: date | None = None):
    p, pk, status = esquema()
    with engine.connect() as conn:
        rows = conn.execute(select(p).order_by(pk.desc())).mappings()
        pedidos = []
        q = busca.strip().casefold()
        for d in rows:
            r = resumo(conn,p,pk,status,d)
            if q and q not in r['numero'].casefold() and q not in str(r['cliente'] or '').casefold(): continue
            if data and str(r['data'] or '')[:10] != data.isoformat(): continue
            pedidos.append(r)
        return {'pedidos': pedidos, 'status_disponiveis': opcoes(conn,p,status)}

class Alteracao(BaseModel):
    status: str

@router.patch('/{pedido_id}/status')
def alterar(pedido_id: str, dados: Alteracao, admin: dict = Depends(verificar_admin)):
    p, pk, status = esquema()
    h = historico(MetaData())
    with engine.begin() as conn:
        d = conn.execute(select(p).where(pk == pedido_id).with_for_update()).mappings().first()
        if d is None or str(d[pk.name]) != pedido_id: raise HTTPException(404,'Pedido nao encontrado')
        if dados.status not in opcoes(conn,p,status): raise HTTPException(422,'Status invalido')
        anterior = d.get(status.name)
        if anterior != dados.status:
            conn.execute(p.update().where(pk == pedido_id).values({status.name:dados.status}))
            conn.execute(h.insert().values(pedido_id=str(d[pk.name]), administrador_id=admin['id'], administrador=admin['usuario'], status_anterior=anterior, novo_status=dados.status, alterado_em=datetime.now()))
        return {'id':pedido_id,'status':dados.status}

@router.get('/{pedido_id}/historico')
def listar_historico(pedido_id: str):
    p, pk, _ = esquema()
    h = historico(MetaData())
    with engine.connect() as conn:
        identificador = conn.execute(select(pk).where(pk == pedido_id)).scalar_one_or_none()
        if identificador is None or str(identificador) != pedido_id: raise HTTPException(404,'Pedido nao encontrado')
        return [dict(r) for r in conn.execute(select(h).where(h.c.pedido_id == pedido_id).order_by(h.c.id.desc())).mappings()]

if __name__ == '__main__': migrar()
