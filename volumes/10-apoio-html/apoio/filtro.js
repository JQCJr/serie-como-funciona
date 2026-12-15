// Lê a consulta do endereço e oculta as linhas que não combinam.
const consulta = new URLSearchParams(location.search);
const palavra = (consulta.get("q") || "").trim().toLowerCase();
const turno = consulta.get("turno") || "";
const tipos = consulta.getAll("tipo");

let visiveis = 0;
for (const linha of document.querySelectorAll("tbody tr")) {
  const nome = linha.cells[1].textContent.toLowerCase();
  const combina = nome.includes(palavra)
    && (turno === "" || linha.dataset.turno === turno)
    && (tipos.length === 0 || tipos.includes(linha.dataset.tipo));
  linha.hidden = !combina;
  if (combina) visiveis += 1;
}

document.querySelector("#resumo").textContent = visiveis === 0
  ? "Nenhuma atividade para esta consulta."
  : `Atividades exibidas: ${visiveis}.`;
