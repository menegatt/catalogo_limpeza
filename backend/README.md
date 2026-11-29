# Catálogo de Produtos de Limpeza — Back-end

**Autor:** João Vitor Menegatt  
**Disciplina:** Programação II

API para cadastrar e pesquisar produtos de limpeza e registrar pedidos.
Desenvolvida com Python 3.12, FastAPI, SQLAlchemy, PyMySQL e MariaDB no XAMPP.

## Como executar no Windows

1. Extraia o ZIP e abra a pasta que contém `requirements.txt` no VS Code.
2. No XAMPP, inicie Apache e MySQL.
3. Abra http://localhost/phpmyadmin/ e crie o banco `catalogo_limpeza`
   com a colação `utf8mb4_unicode_ci`.
4. Selecione esse banco, clique em **Importar**, escolha o arquivo
   `catalogo_limpeza.sql` incluído na entrega e execute a importação.
5. Abra o PowerShell na pasta do projeto e execute:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

6. Abra `.env` e ajuste o usuário, a senha e a porta conforme o MariaDB local.
7. Inicie a API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

8. Acesse http://127.0.0.1:8000/docs para testar. A rota
   http://127.0.0.1:8000/status/banco confirma a conexão com o banco.

## Rotas

| Método | Rota | Função |
|---|---|---|
| GET | `/` | Exibir a mensagem inicial |
| GET | `/status/banco` | Verificar a conexão com o MariaDB |
| POST | `/produtos` | Cadastrar produto com nome, descrição, preço e três imagens |
| GET | `/produtos` | Listar os produtos |
| GET | `/produtos?busca=detergente` | Pesquisar pelo nome |
| GET | `/produtos/{produto_id}` | Consultar os detalhes e os caminhos das imagens |
| POST | `/pedidos` | Validar os dados, calcular o total e registrar a compra |

## Demonstração

No `/docs`, use GET `/produtos` para localizar o Detergente Neutro.
O produto de exemplo tem ID 1 e preço de R$ 3,50. As três fotos são
servidas em `/media/produtos/`. O cadastro aceita JPG ou PNG de até 5 MB por foto.

Para testar POST `/pedidos`, use o corpo abaixo:

```json
{
  "nome_cliente": "Cliente de Teste",
  "cpf": "529.982.247-25",
  "email": "cliente@example.com",
  "cep": "89580-000",
  "logradouro": "Rua de Teste",
  "numero": "100",
  "bairro": "Centro",
  "cidade": "Fraiburgo",
  "uf": "SC",
  "forma_pagamento": "pix",
  "itens": [{"produto_id": 1, "quantidade": 2}]
}
```

O resultado esperado é HTTP 201, com o ID do novo pedido e total de
R$ 7,00. O servidor usa o preço cadastrado no banco e grava o pedido
e seus itens na mesma transação. Nesta versão, o frete é gratuito.

Ao repetir a requisição com o CPF `111.111.111-11`, o resultado
esperado é HTTP 422 e nenhum novo pedido é gravado.