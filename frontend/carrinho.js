const API = "http://127.0.0.1:8000";
const CHAVE_CARRINHO = "catalogo_limpeza_carrinho";

const lista = document.querySelector("#itens");
const mensagem = document.querySelector("#mensagem");
const resumo = document.querySelector("#resumo");
const total = document.querySelector("#total");

const moeda = new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL"
});

let itens = [];
let produtos = new Map();

function criarBotao(texto, acao, descricao) {
    const botao = document.createElement("button");
    botao.type = "button";
    botao.textContent = texto;
    botao.setAttribute("aria-label", descricao);
    botao.addEventListener("click", acao);
    return botao;
}

function salvarItens(novosItens) {
    try {
        localStorage.setItem(CHAVE_CARRINHO, JSON.stringify(novosItens));
        itens = novosItens;
        mostrarCarrinho();
    } catch {
        mensagem.textContent = "Não foi possível salvar a alteração no navegador.";
    }
}

function alterarQuantidade(id, diferenca) {
    const novosItens = itens.map(item => {
        if (item.produto_id !== id) return item;
        return { ...item, quantidade: item.quantidade + diferenca };
    });

    salvarItens(novosItens);
}

function removerItem(id) {
    salvarItens(itens.filter(item => item.produto_id !== id));
}

function mostrarCarrinho() {
    lista.replaceChildren();
    resumo.hidden = itens.length === 0;
    mensagem.textContent = itens.length ? "" : "Seu carrinho está vazio.";

    let totalCentavos = 0;

    for (const item of itens) {
        const produto = produtos.get(item.produto_id);
        const linha = document.createElement("article");
        linha.className = "produto item-carrinho";

        const nome = document.createElement("h2");
        nome.textContent = produto?.nome || `Produto ${item.produto_id} indisponível`;

        const remover = criarBotao(
            "Remover",
            () => removerItem(item.produto_id),
            `Remover ${nome.textContent} do carrinho`
        );

        linha.append(nome);

        if (produto) {
            const precoCentavos = Math.round(Number(produto.preco) * 100);
            const subtotal = precoCentavos * item.quantidade;
            totalCentavos += subtotal;

            const preco = document.createElement("p");
            preco.textContent = `Preço unitário: ${moeda.format(precoCentavos / 100)}`;

            const controles = document.createElement("div");
            controles.className = "acoes-compra";

            const diminuir = criarBotao(
                "−",
                () => alterarQuantidade(item.produto_id, -1),
                `Diminuir quantidade de ${produto.nome}`
            );
            diminuir.disabled = item.quantidade <= 1;

            const quantidade = document.createElement("span");
            quantidade.textContent = `Quantidade: ${item.quantidade}`;

            const aumentar = criarBotao(
                "+",
                () => alterarQuantidade(item.produto_id, 1),
                `Aumentar quantidade de ${produto.nome}`
            );
            aumentar.disabled = item.quantidade >= 2147483647;

            const valor = document.createElement("p");
            valor.textContent = `Subtotal: ${moeda.format(subtotal / 100)}`;

            controles.append(diminuir, quantidade, aumentar);
            linha.append(preco, controles, valor);
        } else {
            mensagem.textContent =
                "Há um produto indisponível. Remova-o antes de finalizar a compra.";
        }

        linha.append(remover);
        lista.append(linha);
    }

    total.textContent = moeda.format(totalCentavos / 100);
}

async function carregarCarrinho() {
    try {
        itens = JSON.parse(localStorage.getItem(CHAVE_CARRINHO) || "[]");

        if (itens.length > 0) {
            const resposta = await fetch(`${API}/produtos`);
            if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);

            const catalogo = await resposta.json();
            produtos = new Map(catalogo.map(produto => [produto.id, produto]));
        }

        mostrarCarrinho();
    } catch (erro) {
        mensagem.textContent =
            "Não foi possível carregar o carrinho. Confira a API e atualize a página.";
        console.error(erro);
    }
}

carregarCarrinho();