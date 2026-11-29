from fastapi import FastAPI
from sqlalchemy import text
from fastapi.staticfiles import StaticFiles
from app.produtos import PASTA_MEDIA, router as produtos_router
from app.database import engine
from app.pedidos import router as pedidos_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Catálogo de Produtos de Limpeza")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(produtos_router)
app.include_router(pedidos_router)
app.mount("/media", StaticFiles(directory=PASTA_MEDIA), name="media")

@app.get("/", tags=["Início"])
def inicio():
    return {"mensagem": "API do catálogo de produtos de limpeza em execução."}

@app.get("/status/banco", tags=["Diagnóstico"])
def verificar_banco():
    with engine.connect() as conexao:
        nome_banco = conexao.execute(text("SELECT DATABASE()")).scalar_one()

    return {"status": "conectado", "banco": nome_banco}