#!/bin/zsh
# Confere as entregas dos desafios comparando cada arquivo, linha por linha,
# com o conteúdo esperado. Não altera nada.
# Uso, de dentro da oficina:  zsh ~/Downloads/apoio-terminal/conferir.zsh

conferir() {
  # $1 é o arquivo. O conteúdo esperado chega pela entrada padrão.
  esperado=$(cat)
  if [ ! -e "$1" ]; then
    echo "falta      $1"
  elif printf '%s\n' "$esperado" | diff - "$1" > /dev/null; then
    echo "certo      $1"
  else
    echo "diferente  $1   (< esperado, > encontrado)"
    printf '%s\n' "$esperado" | diff - "$1" | grep '^[<>]' | sed 's/^/             /'
  fi
}

conferir dados/agenda.txt <<'FIM'
10h Norte Poesia
10h Sul Troca
14h Norte Autores
14h Sul Capas
FIM

conferir rascunhos/programa.txt <<'FIM'
10h Norte Poesia
10h Sul Troca
14h Norte Autores
14h Sul Capas
16h Sul Cordel
FIM

conferir relatorios/boletim.txt <<'FIM'
10h Sul Troca
14h Sul Capas
16h Sul Cordel
FIM

conferir relatorios/sessao-14h.txt <<'FIM'
14h Norte Autores
14h Sul Capas
14h Sul Gravura
FIM
