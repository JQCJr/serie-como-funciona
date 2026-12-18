#!/bin/sh
# perguntas.sh: repete os comandos das páginas do guia e guarda as respostas.
# Uso, dentro da pasta do anexo: sh perguntas.sh
# Resultado: perguntas-medidas.txt, para comparar com os quadros impressos.
M=${MODELO:-qwen2.5:7b}
R1="Responda só com base no texto. Se a resposta não estiver
no texto, diga que não está."
R2="Responda com base no texto. Pode concluir o que decorre dele
diretamente. Se não estiver no texto nem decorrer dele, diga que
não está."
T="$(cat regulamento.txt)"
S=perguntas-medidas.txt
[ -f $S ] && mv $S "perguntas-medidas-$(date -r $S +%Y%m%d-%H%M).txt"
q() { echo; echo "== $1"; }

{
  q "fm: o que é um modelo de linguagem"
  fm respond "Em uma frase: o que é um modelo de linguagem?"
  q "fm: tempo de três frutas"
  /usr/bin/time -p fm respond "Liste três frutas." 2>&1
  for P in "até que horas a feira funciona?" "a feira abre no domingo?" \
           "há estacionamento?"; do
    q "fm, regra estrita: $P"
    fm respond --instructions "$R1" "$T Pergunta: $P"
    q "fm, regra que deixa concluir: $P"
    fm respond --instructions "$R2" "$T Pergunta: $P"
    q "fm, sem regra: $P"
    fm respond "$T Pergunta: $P"
    q "ollama, regra estrita: $P"
    ollama run "$M" "$T
$R1 Pergunta: $P"
    q "ollama, regra que deixa concluir: $P"
    ollama run "$M" "$T
$R2 Pergunta: $P"
  done
  q "fm: formato fixo"
  fm schema object --name Resposta \
     --string resposta --string trecho > resposta-esquema.json
  cat resposta-esquema.json
  fm respond --instructions "Responda só com base no texto." \
     --schema resposta-esquema.json \
     "$T Pergunta: até quando retiro um livro reservado?"
} > $S 2>&1

cat $S
echo
echo "guardado em perguntas-medidas.txt"
