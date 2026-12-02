from fastapi import FastAPI
from sqlalchemy import text
from fastapi.staticfiles import StaticFiles
from app.produtos import PASTA_MEDIA, router as produtos_router
from app.database import engine
from app.pedidos import router as pedidos_router
from fastapi.middleware.cors import CORSMiddleware
from .admin import router as admin_router

app = FastAPI(title="Catálogo de Produtos de Limpeza")
app.include_router(admin_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
# BACKOFFICE_ETAPA3
from .admin_produtos import router as admin_produtos_router
app.include_router(admin_produtos_router)

# BACKOFFICE_ETAPA4
from .admin_pedidos import router as admin_pedidos_router
app.include_router(admin_pedidos_router)

# BACKOFFICE_ETAPA5
from .admin_metricas import router as admin_metricas_router
app.include_router(admin_metricas_router)
