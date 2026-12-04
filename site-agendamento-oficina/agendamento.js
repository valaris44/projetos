const formulario = document.querySelector("#formulario-agendamento");
const statusFormulario = document.querySelector("#status-formulario");
const campoData = formulario.querySelector('[name="data"]');

const hoje = new Date();
const dataLocal = new Date(hoje.getTime() - hoje.getTimezoneOffset() * 60000)
  .toISOString()
  .slice(0, 10);
campoData.min = dataLocal;

formulario.addEventListener("submit", (evento) => {
  evento.preventDefault();
  if (!formulario.reportValidity()) return;

  const dados = Object.fromEntries(new FormData(formulario).entries());
  const pedido = {
    nome: dados.nome.trim(),
    telefone: dados.telefone.trim(),
    servico: dados.servico,
    data: dados.data,
    observacao: dados.observacao.trim(),
    criadoEm: new Date().toISOString(),
  };

  try {
    const pedidos = JSON.parse(localStorage.getItem("oficina-horizonte-pedidos") || "[]");
    pedidos.push(pedido);
    localStorage.setItem("oficina-horizonte-pedidos", JSON.stringify(pedidos));
    statusFormulario.textContent = `Pedido registrado neste navegador para ${pedido.data}. Este exemplo não envia os dados à oficina.`;
    statusFormulario.classList.add("sucesso");
    formulario.reset();
    campoData.min = dataLocal;
  } catch (erro) {
    statusFormulario.textContent = "Não foi possível salvar neste navegador. Entre em contato por telefone.";
    statusFormulario.classList.remove("sucesso");
  }
});
