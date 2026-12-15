#!/bin/zsh
# Reconstrói o ponto de partida da oficina na pasta atual.
# Uso, de dentro da oficina:  zsh ~/Downloads/apoio-terminal/reiniciar.zsh
# Nada é apagado: o que sairia do lugar vai para a pasta guardados/.

case "${PWD##*/}" in
  oficina-terminal*) ;;
  *)
    echo "Esta pasta não é a oficina: $PWD"
    echo "Entre nela com cd ~/oficina-terminal e repita o comando."
    exit 1
    ;;
esac

mkdir -p dados rascunhos relatorios
modelo=$(printf '%s\n' '10h Norte Poesia' '10h Sul Troca' '14h Norte Autores' '14h Sul Capas')
carimbo=$(date +%Y%m%d-%H%M%S)
guardados=0

guardar() {
  mkdir -p "guardados/$carimbo"
  mv "$1" "guardados/$carimbo/"
  guardados=$((guardados + 1))
}

# A agenda só é guardada se estiver diferente do modelo.
if [ -e dados/agenda.txt ] && [ "$(cat dados/agenda.txt)" != "$modelo" ]; then
  guardar dados/agenda.txt
fi
# Entregas e fontes dos desafios: saem do caminho para você recomeçar.
for arquivo in rascunhos/programa.txt rascunhos/extras.txt \
               relatorios/boletim.txt relatorios/sessao-14h.txt; do
  if [ -e "$arquivo" ]; then
    guardar "$arquivo"
  fi
done

printf '%s\n' "$modelo" > dados/agenda.txt
echo "Oficina: $PWD"
echo "dados/agenda.txt reconstruída com 4 linhas."
if [ "$guardados" -gt 0 ]; then
  echo "Arquivos guardados em guardados/$carimbo: $guardados"
else
  echo "Nenhum arquivo precisou ser guardado."
fi
