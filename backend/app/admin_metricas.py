from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import MetaData, Table, select, func, extract, inspect, or_
from .admin import verificar_admin
from .database import engine
from .admin_pedidos import esquema, achar, CAMPOS

router = APIRouter(prefix='/admin/metricas', tags=['Metricas administrativas'], dependencies=[Depends(verificar_admin)])


def estrutura():
    p, pk, status = esquema()
    data = achar(p, CAMPOS['data'])
    total = achar(p, CAMPOS['total'])
    nomes = inspect(engine).get_table_names()
    nome = next((n for n in ('itens_pedido','pedido_itens','itens_pedidos','pedido_produtos') if n in nomes), None)
    if nome is None:
        raise RuntimeError('Tabela de itens de pedido nao encontrada.')
    i = Table(nome, MetaData(), autoload_with=engine)
    pedido_id = achar(i, ('pedido_id','id_pedido','pedido'))
    quantidade = achar(i, ('quantidade','qtd','quantity'))
    if any(c is None for c in (data,total,status,pedido_id,quantidade)):
        raise RuntimeError('Campos necessarios ausentes. Pedidos: '+', '.join(p.c.keys())+'; itens: '+', '.join(i.c.keys()))
    return p, pk, status, data, total, i, pedido_id, quantidade


def dinheiro(v):
    return str(Decimal(str(v or 0)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def calcular(ano, mes=None):
    p, pk, status, data, total, i, pedido_id, quantidade = estrutura()
    inicio = datetime(ano, mes or 1, 1)
    fim = datetime(ano+1,1,1) if mes is None or mes == 12 else datetime(ano,mes+1,1)
    valido = or_(status.is_(None), func.lower(func.trim(status)).not_in(['cancelado','cancelada','canceled','cancelled']))
    filtro = (data >= inicio, data < fim, valido)
    mes_sql = extract('month', data)
    with engine.connect() as conn:
        pedidos, faturamento = conn.execute(select(func.count(pk),func.coalesce(func.sum(total),0)).where(*filtro)).one()
        itens = conn.execute(select(func.coalesce(func.sum(quantidade),0)).select_from(i.join(p,pedido_id==pk)).where(*filtro)).scalar_one()
        mensal = dict(conn.execute(select(mes_sql,func.coalesce(func.sum(total),0)).where(data>=datetime(ano,1,1),data<datetime(ano+1,1,1),valido).group_by(mes_sql)).all())
    return {'ano':ano,'mes':mes,'pedidos':int(pedidos),'itens_vendidos':int(itens), 'faturamento':dinheiro(faturamento),'ticket_medio':dinheiro(Decimal(str(faturamento))/pedidos if pedidos else 0), 'faturamento_mensal':[{'mes':m,'valor':dinheiro(mensal.get(m,0))} for m in range(1,13)]}


@router.get('')
def metricas(ano: int = Query(default_factory=lambda: date.today().year,ge=1900,le=9998), mes: int | None = Query(None,ge=1,le=12)):
    try:
        return calcular(ano,mes)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc


if __name__ == '__main__':
    estrutura()
    print('Estrutura de metricas validada. Nenhuma tabela alterada.')
    print(calcular(date.today().year))
