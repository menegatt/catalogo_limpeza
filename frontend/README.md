# Catálogo de Produtos de Limpeza — Front-end

**Autor:** João Vitor Menegatt  
**Disciplina:** Programação II

Interface de uma loja de produtos de limpeza desenvolvida em HTML, CSS e
JavaScript. O catálogo consulta a API FastAPI entregue na primeira parte
do projeto. O carrinho guarda os produtos e as quantidades no navegador.

## Como executar no Windows

1. Extraia o front-end em `C:\catalogo_limpeza\frontend`. O arquivo
   `index.html` deve ficar diretamente dentro dessa pasta.
2. Prepare o back-end conforme o README da primeira entrega, incluindo
   a importação do banco `catalogo_limpeza`. Inicie o MySQL pelo XAMPP.
3. Confira se o back-end permite a origem `http://127.0.0.1:5500` no CORS.
   Caso esteja usando a primeira entrega sem esse ajuste, adicione este
   import em `backend\app\main.py`:

   ```python
   from fastapi.middleware.cors import CORSMiddleware
   ```

   Logo após a criação de `app = FastAPI(...)`, acrescente:

   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
       allow_methods=["GET", "POST"],
       allow_headers=["Content-Type"],
   )
   ```

4. No primeiro terminal PowerShell, inicie a API:

   ```powershell
   cd C:\catalogo_limpeza\backend
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```

5. Em um segundo terminal PowerShell, inicie o front-end:

   ```powershell
   py -3.12 -m http.server 5500 --bind 127.0.0.1 --directory C:\catalogo_limpeza\frontend
   ```

6. Acesse http://127.0.0.1:5500/ e mantenha os dois terminais abertos.

## Funcionalidades

- Catálogo com foto, nome, preço e pesquisa por nome pela API.
- Detalhes do produto com descrição, três imagens e seleção de quantidade.
- Carrinho com alteração de quantidade, remoção, subtotais e total em reais.
- Finalização com dados do cliente, CPF, endereço e forma de pagamento.
- Confirmação com o número do pedido e o total calculado pelo servidor.

## Exemplo para demonstração

Pesquise “detergente”, abra os detalhes e adicione duas unidades do
produto de R$ 3,50. Com frete gratuito, o total esperado é R$ 7,00.

Na finalização, o CPF de teste `111.111.111-11` deve gerar uma mensagem
de erro e preservar o carrinho. Com os demais campos válidos, substitua
o CPF por `529.982.247-25` e confirme. A tela deve exibir o número do
pedido registrado e esvaziar o carrinho.