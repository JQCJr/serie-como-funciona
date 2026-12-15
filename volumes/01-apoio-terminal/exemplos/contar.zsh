#!/bin/zsh
# Mostra quantas linhas tem cada arquivo de texto de dados e de relatorios.

for arquivo in dados/*.txt relatorios/*.txt; do
  total=$(wc -l < "$arquivo" | tr -d ' ')
  echo "$total $arquivo"
done
