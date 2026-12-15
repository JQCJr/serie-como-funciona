#!/bin/zsh
# Gera o boletim de cada pavilhão que aparece na agenda.
# Uso, de dentro da oficina, com boletim.zsh na mesma pasta:  zsh todos.zsh

for pavilhao in $(cut -d ' ' -f 2 dados/agenda.txt | sort -u); do
  zsh boletim.zsh "$pavilhao"
done
