'use strict';

const API = 'http://127.0.0.1:8000';
const TOKEN_KEY = 'catalogo_admin_token';

const loginForm = document.getElementById('login-form');
const painel = document.getElementById('painel');

function voltarLogin() {
  sessionStorage.removeItem(TOKEN_KEY);
  window.location.replace('login.html');
}

if (loginForm) {
  loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const mensagem = document.getElementById('mensagem');
    const botao = document.getElementById('entrar');
    mensagem.textContent = 'Validando credenciais...';
    botao.disabled = true;
    try {
      const resposta = await fetch(`${API}/admin/login`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          usuario: document.getElementById('usuario').value.trim(),
          senha: document.getElementById('senha').value
        })
      });
      if (!resposta.ok) {
        mensagem.textContent = resposta.status === 401
          ? 'Usuário ou senha incorretos.'
          : `Não foi possível entrar (HTTP ${resposta.status}).`;
        return;
      }
      const dados = await resposta.json();
      if (typeof dados.access_token !== 'string' || !dados.access_token) {
        mensagem.textContent = 'A API não retornou um token válido.';
        return;
      }
      sessionStorage.setItem(TOKEN_KEY, dados.access_token);
      window.location.replace('index.html');
    } catch (erro) {
      console.error(erro);
      mensagem.textContent = 'Falha de conexão. Verifique se a API está rodando e se o CORS permite o endereço do front-end.';
    } finally {
      botao.disabled = false;
    }
  });
}

async function carregarPainel() {
  const estado = document.getElementById('estado-acesso');
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (!token) { voltarLogin(); return; }
  try {
    const resposta = await fetch(`${API}/admin/me`, {
      headers: {Authorization: `Bearer ${token}`},
      cache: 'no-store'
    });
    if (resposta.status === 401 || resposta.status === 403) {
      voltarLogin(); return;
    }
    if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
    const admin = await resposta.json();
    document.getElementById('admin-nome').textContent = admin.usuario || 'Administrador';
    estado.hidden = true;
    painel.hidden = false;
  } catch (erro) {
    console.error(erro);
    estado.textContent = 'Não foi possível validar o acesso. Confira a API e recarregue a página.';
  }
}

if (painel) {
  document.getElementById('sair').addEventListener('click', voltarLogin);
  carregarPainel();
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) {
      painel.hidden = true;
      document.getElementById('estado-acesso').hidden = false;
      carregarPainel();
    }
  });
}
