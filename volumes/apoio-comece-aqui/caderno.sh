#!/bin/sh
# caderno.sh: repete a tarde e guarda o que o seu Mac respondeu.
# Uso, dentro da pasta do anexo: sh caderno.sh
# Resultado: caderno-da-tarde.txt, com respostas, tempos e velocidade.
MODELO=${MODELO:-qwen2.5:7b}
REGRA="Responda só com base no texto. Se a resposta não estiver
no texto, diga que não está."
SAIDA=caderno-da-tarde.txt

# O pedido: o regulamento e a pergunta, no mesmo texto.
pedido() { printf '%s\n\nPergunta: a feira abre no domingo?' \
             "$(cat regulamento.txt)"; }

# O tempo de relógio de um comando, em segundos.
segundos() {
  [ -x /usr/bin/time ] || { echo "?"; return; }
  /usr/bin/time -p "$@" 2>&1 >/dev/null | awk '/^real/ { print $2 }'
}

{
  echo "CADERNO DA TARDE"
  echo "data: $(date '+%d/%m/%Y %H:%M')"
  echo "sistema: macOS $(sw_vers -productVersion 2>/dev/null)," \
       "chip $(uname -m)"
  echo

  echo "1. O modelo da Apple"
  if command -v fm >/dev/null 2>&1; then
    fm respond --instructions "$REGRA" "$(pedido)"
    echo "tempo, em segundos:" \
         "$(segundos fm respond --instructions "$REGRA" "$(pedido)")"
    fm schema object --name Resposta \
       --string resposta --string trecho > resposta-esquema.json
    fm respond --instructions "$REGRA" \
       --schema resposta-esquema.json "$(pedido)" > resposta.json
    echo "em formato fixo: $(cat resposta.json)"
    for campo in resposta trecho; do
      if grep -q "\"$campo\"" resposta.json
      then echo "campo $campo: presente"
      else echo "campo $campo: AUSENTE"
      fi
    done
  else
    echo "falta o comando fm: ele vem com o macOS 27"
  fi
  echo

  echo "2. Um modelo aberto, pelo Ollama"
  if command -v ollama >/dev/null 2>&1; then
    ollama run "$MODELO" --verbose "$(pedido)

$REGRA" > velocidade.log 2>&1
    sed -n '1,/^total duration/p' velocidade.log | sed '$d'
    sh velocidade.sh velocidade.log
  else
    echo "falta o comando ollama: instale o aplicativo de ollama.com"
  fi
} > "$SAIDA" 2>&1

cat "$SAIDA"
echo
echo "guardado em $SAIDA"
