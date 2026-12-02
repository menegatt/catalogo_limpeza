
import os
from pathlib import Path
from datetime import datetime, timedelta, timezone
from getpass import getpass

import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from pwdlib import PasswordHash
from sqlalchemy import text

from .database import engine

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

router = APIRouter(prefix="/admin", tags=["Administracao"])

password_hash = PasswordHash.recommended()
security = HTTPBearer()
ALGORITHM = "HS256"


class LoginAdmin(BaseModel):
    usuario: str
    senha: str


def obter_segredo():
    segredo = os.getenv("JWT_SECRET")

    if not segredo:
        raise RuntimeError("JWT_SECRET nao configurado")

    return segredo


def criar_tabela():
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS administradores (
                id INT AUTO_INCREMENT PRIMARY KEY,
                usuario VARCHAR(100) NOT NULL UNIQUE,
                senha_hash VARCHAR(255) NOT NULL,
                ativo BOOLEAN NOT NULL DEFAULT TRUE
            )
        """))


def criar_master():
    criar_tabela()

    senha = getpass("Defina a senha do administrador: ")
    confirmar = getpass("Confirme a senha: ")

    if senha != confirmar or len(senha) < 8:
        print("Senhas diferentes ou com menos de 8 caracteres.")
        return

    with engine.begin() as conn:
        existe = conn.execute(
            text("SELECT id FROM administradores WHERE usuario = :usuario"),
            {"usuario": "master"}
        ).first()

        if existe:
            print("Administrador master ja cadastrado.")
            return

        conn.execute(
            text("""
                INSERT INTO administradores
                (usuario, senha_hash)
                VALUES (:usuario, :senha)
            """),
            {
                "usuario": "master",
                "senha": password_hash.hash(senha)
            }
        )

    print("Administrador master criado com sucesso!")


@router.post("/login")
def login(dados: LoginAdmin):

    with engine.connect() as conn:
        admin = conn.execute(
            text("""
                SELECT id, usuario, senha_hash
                FROM administradores
                WHERE usuario = :usuario AND ativo = TRUE
            """),
            {"usuario": dados.usuario}
        ).mappings().first()

    if not admin or not password_hash.verify(
        dados.senha, admin["senha_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Usuario ou senha incorretos"
        )

    token = jwt.encode(
        {
            "sub": str(admin["id"]),
            "usuario": admin["usuario"],
            "exp": datetime.now(timezone.utc) + timedelta(hours=8)
        },
        obter_segredo(),
        algorithm=ALGORITHM
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": admin["usuario"]
    }


def verificar_admin(
    credenciais: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        dados = jwt.decode(
            credenciais.credentials,
            obter_segredo(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]}
        )

        with engine.connect() as conn:
            admin = conn.execute(
                text("""
                    SELECT id, usuario
                    FROM administradores
                    WHERE id = :id AND ativo = TRUE
                """),
                {"id": int(dados["sub"])}
            ).mappings().first()

        if not admin:
            raise HTTPException(
                status_code=401,
                detail="Administrador invalido"
            )

        return dict(admin)

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Token invalido ou expirado"
        )


@router.get("/me")
def perfil(admin: dict = Depends(verificar_admin)):
    return admin


if __name__ == "__main__":
    criar_master()