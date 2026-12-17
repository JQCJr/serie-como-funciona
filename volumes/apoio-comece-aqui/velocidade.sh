#!/bin/sh
# velocidade.sh: resume as medidas do ollama run --verbose.
# Uso: sh velocidade.sh velocidade.log
[ -f "$1" ] || { echo "uso: sh velocidade.sh arquivo.log"; exit 1; }
awk '
  # Cada linha útil tem nome, dois-pontos e valor.
  # Exemplo: "eval rate: 84.26 tokens/s".
  /^load duration:/        { carga = $3 }
  /^prompt eval count:/    { lidos = $4 }
  /^prompt eval rate:/     { leitura = $4 }
  /^eval count:/           { gerados = $3 }
  /^eval duration:/        { tempo = $3 }
  /^eval rate:/            { geracao = $3 }
  END {
    if (geracao == "") {
      print "falta a linha eval rate: rode o ollama com --verbose"
      exit 1
    }
    printf "carga do modelo      %s\n", carga
    printf "tokens do pedido     %s, a %s tokens/s\n", lidos, leitura
    printf "tokens gerados       %s, em %s\n", gerados, tempo
    printf "velocidade           %.0f tokens/s\n", geracao
    printf "uma página de texto  cerca de %.0f s\n", 500 / geracao
  }' "$1"
