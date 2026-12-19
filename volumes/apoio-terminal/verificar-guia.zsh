#!/bin/zsh
# verificar-guia.zsh — gerado na montagem do PDF "Terminal no Mac" (volume 1).
# Repete, em uma pasta temporária, os comandos do guia cujas saídas foram conferidas
# e compara cada saída com a impressa. Não toca na sua oficina nem na sua pasta pessoal.
# Uso:  zsh ~/Downloads/apoio-terminal/verificar-guia.zsh

command -v zsh > /dev/null || { zsh() { bash "$@"; }; export -f zsh; }
aqui=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$(mktemp -d)" && pwd -P)
export HOME="$base/Users/ana"
unset LC_ALL
export LC_COLLATE=C
mkdir -p "$HOME/Downloads"
cp -R "$aqui" "$HOME/Downloads/apoio-terminal"
cd "$HOME" || exit 1
iguais=0
diferentes=0
__st=0

confere() {
  # $1 rótulo, $2 status esperado; a saída esperada chega pela entrada padrão
  cat > "$base/esperado"
  sed -e "s|$HOME|/Users/ana|g" -e "s|$base||g" -e 's/[[:space:]]*$//' "$base/obtido" \
    | sed -E -e 's/^[[:space:]]+([0-9]+) /   \1 /' -e 's/^[[:space:]]+([0-9]+)$/\1/' > "$base/normal"
  if diff "$base/esperado" "$base/normal" > "$base/dif" && [ "$__st" = "$2" ]; then
    iguais=$((iguais + 1))
    echo "igual      $1"
  else
    diferentes=$((diferentes + 1))
    echo "diferente  $1 (status $__st, esperado $2)"
    sed 's/^/           /' "$base/dif"
  fi
}

(exit $__st)
{
printf '%s\n' '~ / \ | > < & * ^ $'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 11 · Terminal · teste: a linha deve voltar igual ao que está entre as aspas' 0 <<'FIM_DO_QUADRO'
~ / \ | > < & * ^ $
FIM_DO_QUADRO

(exit $__st)
{
printf '%s\n' 'Oeste' "Autores"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 13 · Terminal · teste as aspas: a resposta deve ser a palavra Oeste, sem acento' 0 <<'FIM_DO_QUADRO'
Oeste
Autores
FIM_DO_QUADRO

(exit $__st)
{
cd ~
pwd
cd ..
pwd
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 14 · Terminal · percurso de ida e volta' 0 <<'FIM_DO_QUADRO'
/Users/ana
/Users
FIM_DO_QUADRO

{ cd ~; } > /dev/null 2>&1

(exit $__st)
{
mkdir ~/oficina-terminal && cd ~/oficina-terminal
} > "$base/obtido" 2>&1
__st=$?

(exit $__st)
{
pwd
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 16 · Terminal · pare aqui e leia a última parte do caminho' 0 <<'FIM_DO_QUADRO'
/Users/ana/oficina-terminal
FIM_DO_QUADRO

(exit $__st)
{
mkdir -p dados rascunhos relatorios
ls -1
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 16 · Terminal · somente dentro da oficina confirmada' 0 <<'FIM_DO_QUADRO'
dados
rascunhos
relatorios
FIM_DO_QUADRO

(exit $__st)
{
touch "rascunhos/Notas da feira.txt"
ls -1 rascunhos
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 17 · Terminal · crie e localize um arquivo cujo nome contém espaço' 0 <<'FIM_DO_QUADRO'
Notas da feira.txt
FIM_DO_QUADRO

(exit $__st)
{
printf '%s\n' '10h Norte Poesia' '10h Sul Troca' > dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?

(exit $__st)
{
printf '%s\n' '14h Norte Autores' '14h Sul Capas' >> dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?

(exit $__st)
{
cat dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 18 · Terminal · confira o arquivo' 0 <<'FIM_DO_QUADRO'
10h Norte Poesia
10h Sul Troca
14h Norte Autores
14h Sul Capas
FIM_DO_QUADRO

(exit $__st)
{
zsh ~/Downloads/apoio-terminal/reiniciar.zsh
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 19 · Terminal · dentro da oficina, reconstrua o ponto de partida e confira' 0 <<'FIM_DO_QUADRO'
Oficina: /Users/ana/oficina-terminal
dados/agenda.txt reconstruída com 4 linhas.
Nenhum arquivo precisou ser guardado.
FIM_DO_QUADRO

(exit $__st)
{
cp -i dados/agenda.txt rascunhos/agenda.txt
ls -1 rascunhos
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 22 · Terminal · copie o arquivo para outra pasta' 0 <<'FIM_DO_QUADRO'
Notas da feira.txt
agenda.txt
FIM_DO_QUADRO

(exit $__st)
{
mv -i rascunhos/agenda.txt rascunhos/revisao.txt
ls -1 rascunhos
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 22 · Terminal · renomeie a cópia mantendo-a em rascunhos' 0 <<'FIM_DO_QUADRO'
Notas da feira.txt
revisao.txt
FIM_DO_QUADRO

(exit $__st)
{
pwd
touch rascunhos/descartar.txt
ls -1 rascunhos
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 23 · Terminal · dentro da oficina, prepare o item e confira o caminho' 0 <<'FIM_DO_QUADRO'
/Users/ana/oficina-terminal
Notas da feira.txt
descartar.txt
revisao.txt
FIM_DO_QUADRO

{ mkdir -p ~/.fora && mv rascunhos/descartar.txt ~/.fora/; } > /dev/null 2>&1

(exit $__st)
{
ls -1 rascunhos
mkdir rascunhos/vazio
rmdir rascunhos/vazio
ls -1 rascunhos
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 23 · Terminal · confira a pasta e experimente remover uma pasta vazia' 0 <<'FIM_DO_QUADRO'
Notas da feira.txt
revisao.txt
Notas da feira.txt
revisao.txt
FIM_DO_QUADRO

(exit $__st)
{
mkdir -p rascunhos/descarte/antigos
touch rascunhos/descarte/a.txt rascunhos/descarte/antigos/b.txt
find rascunhos/descarte | sort
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 24 · Terminal · a tabela é só para ler; treine com uma pasta criada para isso' 0 <<'FIM_DO_QUADRO'
rascunhos/descarte
rascunhos/descarte/a.txt
rascunhos/descarte/antigos
rascunhos/descarte/antigos/b.txt
FIM_DO_QUADRO

{ mkdir -p ~/.fora && mv rascunhos/descarte ~/.fora/; } > /dev/null 2>&1

(exit $__st)
{
touch rascunhos/nota-1.txt rascunhos/nota-2.txt rascunhos/nota-10.txt
printf '%s\n' rascunhos/nota-*.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 26 · Terminal · crie três arquivos e veja o que o padrão alcança' 0 <<'FIM_DO_QUADRO'
rascunhos/nota-1.txt
rascunhos/nota-10.txt
rascunhos/nota-2.txt
FIM_DO_QUADRO

(exit $__st)
{
mkdir rascunhos/notas
mv -i rascunhos/nota-*.txt rascunhos/notas/
ls -1 rascunhos/notas
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 26 · Terminal · mova os três de uma vez para uma pasta nova e confira' 0 <<'FIM_DO_QUADRO'
nota-1.txt
nota-10.txt
nota-2.txt
FIM_DO_QUADRO

(exit $__st)
{
head -n 2 dados/agenda.txt
tail -n 1 dados/agenda.txt
wc -l < dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 30 · Terminal · veja o início, o fim e a quantidade de linhas' 0 <<'FIM_DO_QUADRO'
10h Norte Poesia
10h Sul Troca
14h Sul Capas
4
FIM_DO_QUADRO

{ printf 'Levar cartazes\n' > rascunhos/lembrete.txt; } > /dev/null 2>&1

(exit $__st)
{
cat rascunhos/lembrete.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 30 · Terminal · de volta ao prompt, confira a edição' 0 <<'FIM_DO_QUADRO'
Levar cartazes
FIM_DO_QUADRO

(exit $__st)
{
find dados -type f -name '*.txt'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · localize pelo nome, partindo da pasta dados' 0 <<'FIM_DO_QUADRO'
dados/agenda.txt
FIM_DO_QUADRO

(exit $__st)
{
grep -n ' Sul ' dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · procure a palavra Sul no conteúdo e mostre os números das linhas' 0 <<'FIM_DO_QUADRO'
2:10h Sul Troca
4:14h Sul Capas
FIM_DO_QUADRO

(exit $__st)
{
grep 'Oeste' dados/agenda.txt
echo $?
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · teste uma consulta sem resultado e leia seu status' 0 <<'FIM_DO_QUADRO'
1
FIM_DO_QUADRO

(exit $__st)
{
cut -d ' ' -f 2 dados/agenda.txt | sort | uniq -c
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 33 · Terminal · na pasta da oficina, monte a contagem' 0 <<'FIM_DO_QUADRO'
   2 Norte
   2 Sul
FIM_DO_QUADRO

(exit $__st)
{
grep ' Sul ' dados/agenda.txt > relatorios/sul.txt
cat relatorios/sul.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 33 · Terminal · grave apenas as atividades do Sul e leia o relatório' 0 <<'FIM_DO_QUADRO'
10h Sul Troca
14h Sul Capas
FIM_DO_QUADRO

(exit $__st)
{
cat dados/nao-existe.txt > relatorios/teste.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 35 · Terminal · a mensagem de erro não entra no arquivo' 1 <<'FIM_DO_QUADRO'
cat: dados/nao-existe.txt: No such file or directory
FIM_DO_QUADRO

(exit $__st)
{
wc -l < relatorios/teste.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 35 · Terminal · e o arquivo foi criado vazio' 0 <<'FIM_DO_QUADRO'
0
FIM_DO_QUADRO

{ touch rascunhos/permissoes.txt; } > /dev/null 2>&1

(exit $__st)
{
pavilhao=Sul
echo "Pavilhão escolhido: $pavilhao"
grep " $pavilhao " dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 45 · Terminal · crie a variável e use-a em dois comandos' 0 <<'FIM_DO_QUADRO'
Pavilhão escolhido: Sul
10h Sul Troca
14h Sul Capas
FIM_DO_QUADRO

(exit $__st)
{
pavilhao=Sul
echo "Atividades do $pavilhao"
echo 'Atividades do $pavilhao'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 45 · Terminal · compare os dois tipos de aspas' 0 <<'FIM_DO_QUADRO'
Atividades do Sul
Atividades do $pavilhao
FIM_DO_QUADRO

{ cp ~/Downloads/apoio-terminal/exemplos/boletim.zsh ~/Downloads/apoio-terminal/exemplos/contar.zsh .; } > /dev/null 2>&1

(exit $__st)
{
zsh boletim.zsh Sul
cat relatorios/boletim-Sul.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 51 · Terminal · execute o script com um argumento e leia o relatório' 0 <<'FIM_DO_QUADRO'
relatorios/boletim-Sul.txt: 2 atividades
10h Sul Troca
14h Sul Capas
FIM_DO_QUADRO

(exit $__st)
{
zsh boletim.zsh
echo $?
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 52 · Terminal · execute sem argumento e leia o status' 0 <<'FIM_DO_QUADRO'
Diga o pavilhão: zsh boletim.zsh Norte  ou  zsh boletim.zsh Sul
2
FIM_DO_QUADRO

(exit $__st)
{
zsh contar.zsh
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 54 · Terminal · o arquivo já está na oficina se você seguiu a página anterior' 0 <<'FIM_DO_QUADRO'
4 dados/agenda.txt
2 relatorios/boletim-Sul.txt
2 relatorios/sul.txt
0 relatorios/teste.txt
FIM_DO_QUADRO

{ cp ~/Downloads/apoio-terminal/exemplos/todos.zsh .; } > /dev/null 2>&1

(exit $__st)
{
zsh todos.zsh
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 55 · Terminal · com boletim.zsh e todos.zsh na oficina' 0 <<'FIM_DO_QUADRO'
relatorios/boletim-Norte.txt: 2 atividades
relatorios/boletim-Sul.txt: 2 atividades
FIM_DO_QUADRO

(exit $__st)
{
pwd
head -n 1 dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 68 · Terminal · comece na pasta principal da oficina' 0 <<'FIM_DO_QUADRO'
/Users/ana/oficina-terminal
10h Norte Poesia
FIM_DO_QUADRO

(exit $__st)
{
cd rascunhos
pwd
head -n 1 ../dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 68 · Terminal · mude o ponto de partida e leia novamente' 0 <<'FIM_DO_QUADRO'
/Users/ana/oficina-terminal/rascunhos
10h Norte Poesia
FIM_DO_QUADRO

{ cd ..; } > /dev/null 2>&1

(exit $__st)
{
mkdir -p rascunhos/avisos/arquivo
touch "rascunhos/avisos/aviso Sul.txt"
touch rascunhos/avisos/arquivo/aviso-antigo.txt
touch rascunhos/avisos/lembrete.md
} > "$base/obtido" 2>&1
__st=$?

(exit $__st)
{
printf '%s\n' rascunhos/avisos/*.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 69 · Terminal · veja os nomes que o zsh entrega a printf' 0 <<'FIM_DO_QUADRO'
rascunhos/avisos/aviso Sul.txt
FIM_DO_QUADRO

(exit $__st)
{
find rascunhos/avisos -type f -name '*.txt' | sort
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 69 · Terminal · inclua as subpastas e ordene o resultado' 0 <<'FIM_DO_QUADRO'
rascunhos/avisos/arquivo/aviso-antigo.txt
rascunhos/avisos/aviso Sul.txt
FIM_DO_QUADRO

(exit $__st)
{
grep '^14h ' dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 70 · Terminal · comece lendo somente as linhas das 14h' 0 <<'FIM_DO_QUADRO'
14h Norte Autores
14h Sul Capas
FIM_DO_QUADRO

(exit $__st)
{
grep '^14h ' dados/agenda.txt | cut -d ' ' -f 2
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 70 · Terminal · acrescente uma etapa e observe o que restou' 0 <<'FIM_DO_QUADRO'
Norte
Sul
FIM_DO_QUADRO

(exit $__st)
{
grep '^14h ' dados/agenda.txt | cut -d ' ' -f 2 | sort | uniq -c
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 70 · Terminal · agrupe e conte os nomes que restaram' 0 <<'FIM_DO_QUADRO'
   1 Norte
   1 Sul
FIM_DO_QUADRO

(exit $__st)
{
cat dados/agenda.txt dados/faltante.txt > relatorios/lidas.txt \
 2> relatorios/avisos.txt
echo $?
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 71 · Terminal · peça a cat os dois arquivos e direcione cada saída' 0 <<'FIM_DO_QUADRO'
1
FIM_DO_QUADRO

(exit $__st)
{
wc -l < relatorios/lidas.txt
cat relatorios/avisos.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 71 · Terminal · confira o texto lido e a mensagem capturada' 0 <<'FIM_DO_QUADRO'
4
cat: dados/faltante.txt: No such file or directory
FIM_DO_QUADRO

(exit $__st)
{
sed 's/^14h Sul Capas$/15h Sul Capas/' dados/agenda.txt \
 > rascunhos/agenda-proposta.txt
} > "$base/obtido" 2>&1
__st=$?

(exit $__st)
{
diff dados/agenda.txt rascunhos/agenda-proposta.txt
echo $?
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 72 · Terminal · compare original e proposta, nessa ordem' 0 <<'FIM_DO_QUADRO'
4c4
< 14h Sul Capas
---
> 15h Sul Capas
1
FIM_DO_QUADRO

(exit $__st)
{
diff dados/agenda.txt dados/agenda.txt
echo $?
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 72 · Terminal · compare a agenda com ela mesma' 0 <<'FIM_DO_QUADRO'
0
FIM_DO_QUADRO

(exit $__st)
{
zsh ~/Downloads/apoio-terminal/reiniciar.zsh
wc -l < dados/agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 74 · Terminal · entre na oficina e reconstrua o ponto de partida' 0 <<'FIM_DO_QUADRO'
Oficina: /Users/ana/oficina-terminal
dados/agenda.txt reconstruída com 4 linhas.
Nenhum arquivo precisou ser guardado.
4
FIM_DO_QUADRO

(exit $__st)
{
cp -i dados/agenda.txt rascunhos/programa.txt
printf '%s\n' '16h Sul Cordel' >> rascunhos/programa.txt
grep ' Sul ' rascunhos/programa.txt > relatorios/boletim.txt
} > "$base/obtido" 2>&1
__st=$?

(exit $__st)
{
wc -l < dados/agenda.txt
wc -l < rascunhos/programa.txt
wc -l < relatorios/boletim.txt
cat relatorios/boletim.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 75 · Terminal · confira o original, a cópia e o boletim, nessa ordem' 0 <<'FIM_DO_QUADRO'
4
5
3
10h Sul Troca
14h Sul Capas
16h Sul Cordel
FIM_DO_QUADRO

(exit $__st)
{
zsh ~/Downloads/apoio-terminal/conferir.zsh
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 75 · Terminal · peça a conferência; a entrega das 14h ainda vai faltar' 0 <<'FIM_DO_QUADRO'
certo      dados/agenda.txt
certo      rascunhos/programa.txt
certo      relatorios/boletim.txt
falta      relatorios/sessao-14h.txt
FIM_DO_QUADRO

(exit $__st)
{
printf '%s\n' '14h Sul Gravura' '16h Norte Contos' > rascunhos/extras.txt
} > "$base/obtido" 2>&1
__st=$?

(exit $__st)
{
cat dados/agenda.txt rascunhos/extras.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 77 · Terminal · primeiro, veja o que chega ao filtro' 0 <<'FIM_DO_QUADRO'
10h Norte Poesia
10h Sul Troca
14h Norte Autores
14h Sul Capas
14h Sul Gravura
16h Norte Contos
FIM_DO_QUADRO

(exit $__st)
{
cat dados/agenda.txt rascunhos/extras.txt | grep '^14h ' \
 > relatorios/sessao-14h.txt
wc -l < relatorios/sessao-14h.txt
cat relatorios/sessao-14h.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 77 · Terminal · monte a lista e conte as sessões' 0 <<'FIM_DO_QUADRO'
3
14h Norte Autores
14h Sul Capas
14h Sul Gravura
FIM_DO_QUADRO

(exit $__st)
{
zsh ~/Downloads/apoio-terminal/conferir.zsh
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 77 · Terminal · peça a conferência das quatro entregas' 0 <<'FIM_DO_QUADRO'
certo      dados/agenda.txt
certo      rascunhos/programa.txt
certo      relatorios/boletim.txt
certo      relatorios/sessao-14h.txt
FIM_DO_QUADRO

(exit $__st)
{
tail -n 1 rascunhos/programa.txt > relatorios/ultima.txt
cat relatorios/ultima.txt
cut -d ' ' -f 1 dados/agenda.txt | sort | uniq -c
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 79 · 1 e 2 · última linha gravada, e contagem por horário' 0 <<'FIM_DO_QUADRO'
16h Sul Cordel
   2 10h
   2 14h
FIM_DO_QUADRO

(exit $__st)
{
grep ' Norte ' dados/agenda.txt | cut -d ' ' -f 3 | sort
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 79 · 3 · nomes das atividades do Norte' 0 <<'FIM_DO_QUADRO'
Autores
Poesia
FIM_DO_QUADRO

(exit $__st)
{
printf '%s\n' relatorios/*.txt | wc -l
find relatorios -type f -name '*.txt' | wc -l
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 79 · 4 · padrão do zsh e find' 0 <<'FIM_DO_QUADRO'
9
9
FIM_DO_QUADRO

(exit $__st)
{
diff -q relatorios/sul.txt relatorios/boletim.txt > /dev/null
echo $?
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 80 · 5 · comparação silenciosa' 0 <<'FIM_DO_QUADRO'
1
FIM_DO_QUADRO

{ cp ~/Downloads/apoio-terminal/exemplos/sessao.zsh .; } > /dev/null 2>&1

(exit $__st)
{
grep -n 'horario' sessao.zsh
zsh sessao.zsh 14h
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 80 · 6 · veja as linhas que usam o horário em sessao.zsh e teste' 0 <<'FIM_DO_QUADRO'
5:horario="$1"
6:if [ -z "$horario" ]; then
11:destino="relatorios/horario-$horario.txt"
12:grep "^$horario " dados/agenda.txt > "$destino"
relatorios/horario-14h.txt: 2 atividades
FIM_DO_QUADRO

(exit $__st)
{
cat agenda.txt
ls -1 dados
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 84 · Terminal · partindo da oficina' 0 <<'FIM_DO_QUADRO'
cat: agenda.txt: No such file or directory
agenda.txt
FIM_DO_QUADRO

echo
echo "Quadros iguais: $iguais. Diferentes: $diferentes."
echo "Pasta temporária usada: $base"
