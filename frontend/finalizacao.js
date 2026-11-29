const secaoFinalizacao = document.querySelector("#finalizacao");
const formPedido = document.querySelector("#form-pedido");
const botaoPedido = document.querySelector("#confirmar-pedido");
const resultadoPedido = document.querySelector("#resultado-pedido");

let enviandoPedido = false;

function atualizarFinalizacao() {
    const podeComprar = itens.length > 0 &&
        itens.every(item => produtos.has(item.produto_id));

    secaoFinalizacao.hidden = !podeComprar;
}

// O carrinho muda quando os produtos carregam ou o cliente remove um item.
const observadorCarrinho = new MutationObserver(atualizarFinalizacao);
observadorCarrinho.observe(lista, { childList: true });
atualizarFinalizacao();

function mensagemDaApi(detalhe) {
    if (typeof detalhe === "string") return detalhe;

    if (Array.isArray(detalhe)) {
        return detalhe.map(erro => {
            const campo = erro.loc?.slice(1).join(".") || "pedido";
            if (campo === "cpf") return "CPF inválido. Confira os dígitos.";
            if (campo === "cep") return "CEP inválido. Informe os oito dígitos.";
            return `Confira o campo ${campo}.`;
        }).join(" ");
    }

    return "Confira os dados do pedido.";
}

formPedido.addEventListener("submit", async evento => {
    evento.preventDefault();
    if (enviandoPedido || secaoFinalizacao.hidden) return;

    const dados = Object.fromEntries(new FormData(formPedido));
    dados.uf = dados.uf.trim().toUpperCase();
    dados.complemento = dados.complemento.trim() || null;
    dados.itens = itens.map(item => ({
        produto_id: item.produto_id,
        quantidade: item.quantidade
    }));

    enviandoPedido = true;
    botaoPedido.disabled = true;
    lista.inert = true;
    resultadoPedido.textContent = "Enviando pedido…";

    try {
        const resposta = await fetch(`${API}/pedidos`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dados)
        });

        if (!resposta.ok) {
            const erro = await resposta.json().catch(() => ({}));
            resultadoPedido.textContent = mensagemDaApi(erro.detail);
            return;
        }

        const pedido = await resposta.json();
        const totalConfirmado = moeda.format(Number(pedido.total));

        formPedido.reset();
        salvarItens([]);
        secaoFinalizacao.hidden = true;
        resultadoPedido.textContent =
            `Pedido nº ${pedido.pedido_id} confirmado! Total: ${totalConfirmado}.`;
    } catch {
        resultadoPedido.textContent =
            "A conexão foi interrompida. Confira no banco se o pedido foi registrado antes de tentar novamente.";
    } finally {
        enviandoPedido = false;
        botaoPedido.disabled = false;
        lista.inert = false;
    }
});