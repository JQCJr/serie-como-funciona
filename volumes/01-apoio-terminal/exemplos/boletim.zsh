#!/bin/zsh
# Grava as atividades de um pavilhão em um relatório.
# Uso, de dentro da oficina:  zsh boletim.zsh Sul

pavilhao="$1"
if [ -z "$pavilhao" ]; then
  echo "Diga o pavilhão: zsh boletim.zsh Norte  ou  zsh boletim.zsh Sul"
  exit 2
fi

destino="relatorios/boletim-$pavilhao.txt"
grep " $pavilhao " dados/agenda.txt > "$destino"
total=$(wc -l < "$destino" | tr -d ' ')
echo "$destino: $total atividades"
