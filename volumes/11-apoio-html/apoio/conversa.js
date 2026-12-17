// Envia a conversa a um serviço no formato /api/chat do Ollama.
const formulario = document.querySelector("#conversa");
const historico = document.querySelector("#historico");
const mensagens = [];

function mostrar(quem, texto) {
  const item = document.createElement("li");
  item.textContent = `${quem}: ${texto}`;
  historico.append(item);
}

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const pergunta = formulario.pergunta.value.trim();
  if (pergunta === "") return;
  mensagens.push({ role: "user", content: pergunta });
  mostrar("Você", pergunta);
  formulario.pergunta.value = "";
  try {
    const resposta = await fetch(formulario.endereco.value, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model: formulario.modelo.value,
                             messages: mensagens, stream: false }),
    });
    if (!resposta.ok) throw new Error(`status ${resposta.status}`);
    const dados = await resposta.json();
    mensagens.push(dados.message);
    mostrar("Modelo", dados.message.content);
  } catch (erro) {
    mensagens.pop();
    mostrar("Erro", `sem resposta do serviço (${erro.message})`);
  }
});
