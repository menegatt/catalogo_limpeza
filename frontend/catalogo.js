const API = "http://127.0.0.1:8000";
const formulario = document.querySelector("#pesquisa");
const busca = document.querySelector("#busca");
const lista = document.querySelector("#produtos");
const mensagem = document.querySelector("#mensagem");

const moeda = new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL"
});

function criarCartao(produto) {
    const cartao = document.createElement("article");
    cartao.className = "produto";

    const foto = document.createElement("img");
    foto.src = new URL(produto.imagem1, API).href;
    foto.alt = produto.nome;

    const nome = document.createElement("h2");
    nome.textContent = produto.nome;

    const preco = document.createElement("strong");
    preco.textContent = moeda.format(Number(produto.preco));

    const detalhes = document.createElement("a");
    detalhes.className = "link-detalhes";
    detalhes.href = `detalhes.html?id=${produto.id}`;
    detalhes.textContent = "Ver detalhes";

    cartao.append(foto, nome, preco, detalhes);
    return cartao;
}

let consultaAtual;

async function carregarProdutos() {
    consultaAtual?.abort();
    consultaAtual = new AbortController();

    const endereco = new URL("/produtos", API);
    const termo = busca.value.trim();
    if (termo) endereco.searchParams.set("busca", termo);

    mensagem.textContent = "Carregando produtos…";
    lista.replaceChildren();

    try {
        const resposta = await fetch(endereco, { signal: consultaAtual.signal });
        if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);

        const produtos = await resposta.json();
        lista.replaceChildren(...produtos.map(criarCartao));
        mensagem.textContent = produtos.length ? "" : "Nenhum produto encontrado.";
    } catch (erro) {
        if (erro.name === "AbortError") return;
        mensagem.textContent = "Não foi possível carregar o catálogo. Confira se a API está ligada.";
        console.error(erro);
    }
}

formulario.addEventListener("submit", (evento) => {
    evento.preventDefault();
    carregarProdutos();
});

carregarProdutos();