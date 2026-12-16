#!/bin/bash
# Refaz, em uma pasta temporária, o histórico proposto na solução e mostra o resultado.
# Uso: bash historico.sh   (a partir da pasta problemas/bloco-a/solucao)
set -e
aqui=$(cd "$(dirname "$0")" && pwd)
pasta=$(mktemp -d)/relatorio-feira
mkdir -p "$pasta" && cd "$pasta"
export GIT_AUTHOR_NAME="Ana" GIT_AUTHOR_EMAIL="ana@feira.example" GIT_COMMITTER_NAME="Ana" GIT_COMMITTER_EMAIL="ana@feira.example"
git init -q -b main
cp "$aqui/.gitignore" "$aqui/contagem.py" .
git add .gitignore contagem.py && git commit -q -m "Começa o relatório da feira com a contagem por pavilhão"
cp "$aqui/juntar.py" . && git add juntar.py && git commit -q -m "Junta as agendas dos voluntários e recusa linhas inválidas"
cp "$aqui/atualizar.zsh" . && git add atualizar.zsh && git commit -q -m "Acrescenta o script que gera o resumo"
cp "$aqui"/../entrada/agenda-*.txt . && git add agenda-*.txt && git commit -q -m "Acrescenta as agendas recebidas"
git switch -q -c formato-24h
sed -i.bak 's/f"{h}h {local} {atividade}"/f"{h:02d}:00 {local} {atividade}"/' juntar.py && rm juntar.py.bak
git commit -q -am "Escreve os horários no formato 24 horas na agenda final"
git switch -q main
git merge -q --no-ff -m "Funde o formato 24 horas" formato-24h
bash atualizar.zsh > /dev/null 2>&1 || true
echo "histórico:"; git log --graph --format='%s'
echo; echo "git status:"; git status --short
echo; echo "agenda.txt:"; cat agenda.txt
