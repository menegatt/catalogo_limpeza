'use strict';
const API='http://127.0.0.1:8000', KEY='catalogo_admin_token';
const $=id=>document.getElementById(id), form=$('form');
let editando=null;
function sair(){sessionStorage.removeItem(KEY);location.replace('login.html');}
async function api(path, options={}){
  const token=sessionStorage.getItem(KEY);if(!token){sair();throw Error('Sessão encerrada');}
  const r=await fetch(API+path,{...options,headers:{...options.headers,Authorization:`Bearer ${token}`},cache:'no-store'});
  if(r.status===401||r.status===403){sair();throw Error('Sessão encerrada');}
  if(!r.ok){let d;try{d=await r.json();}catch{}throw Error(typeof d?.detail==='string'?d.detail:d?.detail?JSON.stringify(d.detail):`HTTP ${r.status}`);}
  return r.json();
}
function msg(t){$('mensagem').textContent=t;}
function elemento(tag,texto,classe){const el=document.createElement(tag);if(texto!==undefined)el.textContent=texto;if(classe)el.className=classe;return el;}
function modo(p=null){editando=p?.id??null;form.reset();$('titulo').textContent=p?'Editar produto #'+p.id:'Cadastrar produto';$('salvar').textContent=p?'Salvar alterações':'Cadastrar';$('cancelar').hidden=!p;for(const n of ['imagem1','imagem2','imagem3'])form.elements[n].required=!p;$('dica').textContent=p?'Envie apenas as imagens que deseja substituir.':'O cadastro original solicita três imagens.';if(p){for(const n of ['nome','descricao','preco'])form.elements[n].value=p[n];form.scrollIntoView({behavior:'smooth'});}}
async function carregar(){const produtos=await api('/admin/produtos');const lista=$('lista');lista.replaceChildren();if(!produtos.length)lista.append(elemento('p','Nenhum produto cadastrado.'));for(const p of produtos){const card=elemento('article',undefined,'product-card');if(p.imagem1){const foto=elemento('img');const url=new URL(p.imagem1,API);if(['http:','https:'].includes(url.protocol))foto.src=url.href;foto.alt=p.nome;card.append(foto);}card.append(elemento('h2',p.nome),elemento('p',Number(p.preco).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})),elemento('p',p.descricao),elemento('p',p.ativo?'Ativo':'Desabilitado',p.ativo?'status-on':'status-off'));const a=elemento('div',undefined,'actions'), e=elemento('button','Editar'), s=elemento('button',p.ativo?'Desabilitar':'Reabilitar',p.ativo?'danger':'secondary');e.onclick=()=>modo(p);s.onclick=async()=>{s.disabled=true;try{await api(`/admin/produtos/${p.id}/ativo`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({ativo:!p.ativo})});await carregar();msg('Status atualizado.');}catch(err){msg(err.message);}finally{s.disabled=false;}};a.append(e,s);card.append(a);lista.append(card);}}
form.addEventListener('submit',async e=>{e.preventDefault();$('salvar').disabled=true;try{const dados=new FormData(form);for(const n of ['imagem1','imagem2','imagem3'])if(!dados.get(n)?.size)dados.delete(n);const id=editando;await api(id===null?'/produtos':`/admin/produtos/${id}`,{method:id===null?'POST':'PUT',body:dados});modo();msg(id===null?'Produto cadastrado.':'Produto atualizado.');await carregar();}catch(err){msg(err.message);}finally{$('salvar').disabled=false;}});
$('cancelar').onclick=()=>modo();$('sair').onclick=sair;
(async()=>{try{const admin=await api('/admin/me');$('usuario').textContent=admin.usuario;$('estado').hidden=true;$('area').hidden=false;await carregar();}catch(err){if($('area').hidden)$('estado').textContent='Não foi possível validar o acesso: '+err.message;else msg(err.message);}})();
