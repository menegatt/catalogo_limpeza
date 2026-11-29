const API = "http://127.0.0.1:8000";
const CHAVE_CARRINHO = "catalogo_limpeza_carrinho";
const moeda = new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL"
});

const statusPagina = document.querySelector("#status");
const avisoCarrinho = document.querySelector("#aviso-carrinho");
const quantidade = document.querySelector("#quantidade");
let produtoAtual;

async function carregarDetalhes() {
    const id = new URLSearchParams(window.location.search).get("id");

    if (!id || !/^[1-9]\d*$/.test(id)) {
        statusPagina.textContent = "Escolha um produto no catálogo.";
        return;
    }

    try {
        const resposta = await fetch(`${API}/produtos/${id}`);

        if (resposta.status === 404) {
            statusPagina.textContent = "Produto não encontrado.";
            return;
        }
        if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);

        produtoAtual = await resposta.json();
        document.title = `${produtoAtual.nome} | Catálogo`;
        document.querySelector("#nome").textContent = produtoAtual.nome;
        document.querySelector("#descricao").textContent = produtoAtual.descricao;
        document.querySelector("#preco").textContent =
            moeda.format(Number(produtoAtual.preco));

        const galeria = document.querySelector("#galeria");
        const fotos = [
            produtoAtual.imagem1,
            produtoAtual.imagem2,
            produtoAtual.imagem3
        ];

        fotos.forEach((caminho, indice) => {
            const imagem = document.createElement("img");
            imagem.src = new URL(caminho, API).href;
            imagem.alt = `${produtoAtual.nome}, foto ${indice + 1} de 3`;
            galeria.append(imagem);
        });

        statusPagina.textContent = "";
        document.querySelector("#detalhes").hidden = false;
    } catch (erro) {
        statusPagina.textContent = "Não foi possível carregar o produto. Confira se a API está ligada.";
        console.error(erro);
    }
}

document.querySelector("#form-carrinho").addEventListener("submit", (evento) => {
    evento.preventDefault();

    const unidades = quantidade.valueAsNumber;
    if (!produtoAtual || !Number.isSafeInteger(unidades) || unidades < 1) {
        avisoCarrinho.textContent = "Informe uma quantidade inteira maior que zero.";
        return;
    }

    try {
        const itens = JSON.parse(localStorage.getItem(CHAVE_CARRINHO) || "[]");
        const existente = itens.find(item => item.produto_id === produtoAtual.id);
        const totalUnidades = (existente?.quantidade || 0) + unidades;

        if (!Number.isSafeInteger(totalUnidades) || totalUnidades > 2147483647) {
            avisoCarrinho.textContent = "A quantidade ultrapassa o limite por produto.";
            return;
        }

        if (existente) {
            existente.quantidade = totalUnidades;
        } else {
            itens.push({ produto_id: produtoAtual.id, quantidade: unidades });
        }

        localStorage.setItem(CHAVE_CARRINHO, JSON.stringify(itens));
        avisoCarrinho.textContent =
            `${produtoAtual.nome} no carrinho. Quantidade total: ${totalUnidades}.`;
    } catch (erro) {
        avisoCarrinho.textContent = "Não foi possível salvar o carrinho neste navegador.";
        console.error(erro);
    }
});

carregarDetalhes();