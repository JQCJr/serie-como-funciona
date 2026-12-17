#!/bin/zsh
# Grava as atividades de um horário em um relatório.
# Uso, de dentro da oficina:  zsh sessao.zsh 14h

horario="$1"
if [ -z "$horario" ]; then
  echo "Diga o horário: zsh sessao.zsh 14h"
  exit 2
fi

destino="relatorios/horario-$horario.txt"
grep "^$horario " dados/agenda.txt > "$destino"
total=$(wc -l < "$destino" | tr -d ' ')
echo "$destino: $total atividades"
