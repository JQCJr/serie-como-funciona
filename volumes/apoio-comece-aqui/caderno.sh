#!/bin/sh
# caderno.sh: repete a tarde e guarda o que o seu Mac respondeu.
# Uso, dentro da pasta do anexo: sh caderno.sh
# Resultado: caderno-da-tarde.txt, com respostas, tempos e velocidade.
# Um caderno anterior não se perde: ganha no nome a data e a hora dele.
MODELO=${MODELO:-qwen2.5:7b}
REGRA="Responda só com base no texto. Se a resposta não estiver
no texto, diga que não está."
SAIDA=caderno-da-tarde.txt
for a in "$SAIDA" caderno-resposta.json caderno-velocidade.log; do
  [ -f "$a" ] && mv "$a" "${a%.*}-$(date -r "$a" +%Y%m%d-%H%M).${a##*.}"
done

# O pedido: o regulamento e uma pergunta, no mesmo texto.
pedido() { printf '%s\n\nPergunta: %s' "$(cat regulamento.txt)" "$1"; }
# Para o Ollama, a regra vai entre o texto e a pergunta.
pedido_aberto() { printf '%s\n\n%s\nPergunta: %s' \
                    "$(cat regulamento.txt)" "$REGRA" "$1"; }
HORA="até que horas a feira funciona?"
DOMINGO="a feira abre no domingo?"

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
  if command -v fm >/dev/null 2>&1 &&
     fm respond "Responda só: ok" 2>&1 | grep -q "LEGAL NOTICE"; then
    echo "falta aceitar os termos do fm, uma vez: sudo fm license"
  elif command -v fm >/dev/null 2>&1; then
    fm respond --instructions "$REGRA" "$(pedido "$HORA")"
    t=$(segundos fm respond --instructions "$REGRA" "$(pedido "$HORA")")
    echo "tempo, em segundos: $t"
    fm schema object --name Resposta \
       --string resposta --string trecho > resposta-esquema.json
    fm respond --instructions "$REGRA" \
       --schema resposta-esquema.json \
       "$(pedido "$DOMINGO")" > caderno-resposta.json
    echo "em formato fixo: $(cat caderno-resposta.json)"
    # Três testes: o texto é JSON? Tem os dois campos? O trecho está
    # no regulamento, letra por letra? O plutil, do macOS, lê JSON.
    if plutil -convert json -o /dev/null caderno-resposta.json 2>/dev/null
    then echo "JSON válido: sim"; else echo "JSON válido: NÃO"; fi
    for campo in resposta trecho; do
      if plutil -extract $campo raw -o - caderno-resposta.json >/dev/null 2>&1
      then echo "campo $campo: presente"
      else echo "campo $campo: AUSENTE"
      fi
    done
    trecho=$(plutil -extract trecho raw -o - caderno-resposta.json 2>/dev/null)
    if [ -n "$trecho" ] && tr '\n' ' ' < regulamento.txt | grep -qF -- "$trecho"
    then echo "trecho no regulamento: sim"
    else echo "trecho no regulamento: NÃO; confira à mão"
    fi
  else
    echo "falta o comando fm: ele vem com o macOS 27"
  fi
  echo

  echo "2. Um modelo aberto, pelo Ollama"
  if command -v ollama >/dev/null 2>&1; then
    ollama run "$MODELO" --verbose "$(pedido_aberto "$HORA")" \
      > caderno-velocidade.log 2>&1
    sed -n '1,/^total duration/p' caderno-velocidade.log | sed '$d'
    sh velocidade.sh caderno-velocidade.log
  else
    echo "falta o comando ollama: instale o aplicativo de ollama.com"
  fi
} > "$SAIDA" 2>&1

cat "$SAIDA"
echo
echo "guardado em $SAIDA"
