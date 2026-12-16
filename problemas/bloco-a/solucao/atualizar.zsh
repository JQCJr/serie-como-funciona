#!/bin/zsh
# Junta as agendas, conta as atividades por pavilhão e grava resumo.txt.
# Uso, na pasta do projeto: zsh atualizar.zsh
cd "$(dirname "$0")" || exit 1
python3 juntar.py .
estado=$?
{
  echo "Resumo da agenda"
  python3 contagem.py
  [ $estado -ne 0 ] && echo "Atenção: houve linhas recusadas. Veja as mensagens acima."
} > resumo.txt
cat resumo.txt
exit $estado
