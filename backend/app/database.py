import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

PASTA_BACKEND = Path(__file__).resolve().parent.parent
load_dotenv(PASTA_BACKEND / ".env", encoding="utf-8-sig")

url_banco = URL.create(
    drivername="mysql+pymysql",
    username=os.environ["DB_USER"],
    password=os.getenv("DB_PASSWORD", ""),
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    database=os.environ["DB_NAME"],
    query={"charset": "utf8mb4"},
)

engine = create_engine(url_banco, pool_pre_ping=True)