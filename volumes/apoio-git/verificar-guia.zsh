#!/bin/zsh
# verificar-guia.zsh — gerado na montagem do PDF "Git" (Série Como funciona).
# Repete, em uma pasta temporária, os comandos do guia cujas saídas foram conferidas
# e compara cada saída com a impressa. Não toca na sua oficina nem na sua pasta pessoal.
# Uso:  zsh ~/Downloads/apoio-git/verificar-guia.zsh

command -v zsh > /dev/null || { zsh() { bash "$@"; }; export -f zsh; }
aqui=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$(mktemp -d)" && pwd -P)
export HOME="$base/Users/ana"
export XDG_CONFIG_HOME="$HOME/.config"
unset GIT_DIR GIT_WORK_TREE GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL
unset LC_ALL
export LC_COLLATE=C GIT_CONFIG_NOSYSTEM=1 GIT_PAGER=cat GIT_TERMINAL_PROMPT=0
mkdir -p "$HOME/Downloads"
cp -R "$aqui" "$HOME/Downloads/apoio-git"
cd "$HOME" || exit 1
iguais=0
diferentes=0
__st=0

confere() {
  # $1 rótulo, $2 status esperado; a saída esperada chega pela entrada padrão
  cat > "$base/esperado"
  sed -e "s|$HOME|/Users/ana|g" -e "s|$base||g" -e 's/[[:space:]]*$//' "$base/obtido" \
    | sed -E -e 's/^[[:space:]]+([0-9]+)$/\1/' > "$base/normal"
  if diff "$base/esperado" "$base/normal" > "$base/dif" && [ "$__st" = "$2" ]; then
    iguais=$((iguais + 1))
    echo "igual      $1"
  else
    diferentes=$((diferentes + 1))
    echo "diferente  $1 (status $__st, esperado $2)"
    sed 's/^/           /' "$base/dif"
  fi
}

export GIT_AUTHOR_DATE="2026-06-01T09:01:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:01:00-03:00"
(exit $__st)
{
git config --global user.name "Ana Souza"
git config --global user.email "ana@feira.example"
git config --global init.defaultBranch main
git config --global --list
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 8 · Terminal · diga quem você é e como o primeiro branch deve se chamar' 0 <<'FIM_DO_QUADRO'
user.name=Ana Souza
user.email=ana@feira.example
init.defaultbranch=main
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:02:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:02:00-03:00"
(exit $__st)
{
mkdir ~/feira && cd ~/feira
printf '%s\n' '10h Norte Poesia' '10h Sul Troca' > agenda.txt
printf '%s\n' '14h Norte Autores' '14h Sul Capas' >> agenda.txt
} > "$base/obtido" 2>&1
__st=$?

export GIT_AUTHOR_DATE="2026-06-01T09:03:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:03:00-03:00"
(exit $__st)
{
cp ~/Downloads/apoio-git/exemplos/boletim.py .
python3 boletim.py Sul
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 9 · Terminal · copie o programa do anexo e teste' 0 <<'FIM_DO_QUADRO'
10h Troca
14h Capas
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:04:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:04:00-03:00"
(exit $__st)
{
git init
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 9 · Terminal · crie o repositório' 0 <<'FIM_DO_QUADRO'
Initialized empty Git repository in /Users/ana/feira/.git/
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:05:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:05:00-03:00"
(exit $__st)
{
git status
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 10 · Terminal · a primeira pergunta' 0 <<'FIM_DO_QUADRO'
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	agenda.txt
	boletim.py

nothing added to commit but untracked files present (use "git add" to track)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:06:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:06:00-03:00"
(exit $__st)
{
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 10 · Terminal · a mesma pergunta, em formato curto' 0 <<'FIM_DO_QUADRO'
?? agenda.txt
?? boletim.py
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:07:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:07:00-03:00"
(exit $__st)
{
git add agenda.txt boletim.py
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 11 · Terminal · escolha os dois arquivos e veja a situação' 0 <<'FIM_DO_QUADRO'
A  agenda.txt
A  boletim.py
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:08:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:08:00-03:00"
(exit $__st)
{
git commit -m "Agenda inicial e boletim por pavilhão"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 11 · Terminal · grave, com a frase que descreve a versão' 0 <<'FIM_DO_QUADRO'
[main (root-commit) a1d100b] Agenda inicial e boletim por pavilhão
 2 files changed, 18 insertions(+)
 create mode 100644 agenda.txt
 create mode 100644 boletim.py
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:09:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:09:00-03:00"
(exit $__st)
{
git log
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 12 · Terminal · leia a história' 0 <<'FIM_DO_QUADRO'
commit a1d100b82975800f661b1b3e7f8f034311e98ff5
Author: Ana Souza <ana@feira.example>
Date:   Mon Jun 1 09:08:00 2026 -0300

    Agenda inicial e boletim por pavilhão
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:10:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:10:00-03:00"
(exit $__st)
{
printf '%s\n' '16h Sul Cordel' >> agenda.txt
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 14 · Terminal · acrescente a quinta linha e pergunte a situação' 0 <<'FIM_DO_QUADRO'
 M agenda.txt
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:11:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:11:00-03:00"
(exit $__st)
{
git diff
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 14 · Terminal · peça a diferença' 0 <<'FIM_DO_QUADRO'
diff --git a/agenda.txt b/agenda.txt
index c77e2fc..50cb2b8 100644
--- a/agenda.txt
+++ b/agenda.txt
@@ -2,3 +2,4 @@
 10h Sul Troca
 14h Norte Autores
 14h Sul Capas
+16h Sul Cordel
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:12:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:12:00-03:00"
(exit $__st)
{
git add agenda.txt
git commit -m "Acrescenta o cordel das 16h"
git log --oneline
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 15 · Terminal · prepare, grave e leia a história resumida' 0 <<'FIM_DO_QUADRO'
[main 840d858] Acrescenta o cordel das 16h
 1 file changed, 1 insertion(+)
840d858 Acrescenta o cordel das 16h
a1d100b Agenda inicial e boletim por pavilhão
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:13:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:13:00-03:00"
(exit $__st)
{
git status
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 15 · Terminal · depois de gravar, a pasta está limpa' 0 <<'FIM_DO_QUADRO'
On branch main
nothing to commit, working tree clean
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:14:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:14:00-03:00"
(exit $__st)
{
printf '%s\n' '16h Norte Contos' >> agenda.txt
printf '%s\n' 'Ligar para a gráfica' > notas.txt
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 16 · Terminal · faça duas mudanças: uma atividade nova e um arquivo de rascunho' 0 <<'FIM_DO_QUADRO'
 M agenda.txt
?? notas.txt
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:15:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:15:00-03:00"
(exit $__st)
{
git add agenda.txt
git status -s
git diff --staged
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 16 · Terminal · prepare só a agenda e veja o que está preparado' 0 <<'FIM_DO_QUADRO'
M  agenda.txt
?? notas.txt
diff --git a/agenda.txt b/agenda.txt
index 50cb2b8..4da82f0 100644
--- a/agenda.txt
+++ b/agenda.txt
@@ -3,3 +3,4 @@
 14h Norte Autores
 14h Sul Capas
 16h Sul Cordel
+16h Norte Contos
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:16:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:16:00-03:00"
(exit $__st)
{
git commit -m "Acrescenta os contos das 16h"
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 17 · Terminal · grave o que foi preparado' 0 <<'FIM_DO_QUADRO'
[main 784d5da] Acrescenta os contos das 16h
 1 file changed, 1 insertion(+)
?? notas.txt
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:17:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:17:00-03:00"
(exit $__st)
{
mkdir relatorios
python3 boletim.py Sul > relatorios/sul.txt
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 19 · Terminal · gere um relatório e veja a situação' 0 <<'FIM_DO_QUADRO'
?? notas.txt
?? relatorios/
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:18:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:18:00-03:00"
(exit $__st)
{
printf '%s\n' 'relatorios/' 'notas.txt' '__pycache__/' > .gitignore
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 19 · Terminal · escreva as regras e pergunte de novo' 0 <<'FIM_DO_QUADRO'
?? .gitignore
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:19:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:19:00-03:00"
(exit $__st)
{
git add .gitignore
git commit -m "Ignora relatórios, notas e cache do Python"
git log --oneline
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 20 · Terminal · o arquivo de regras faz parte do projeto: grave-o' 0 <<'FIM_DO_QUADRO'
[main 0665ca9] Ignora relatórios, notas e cache do Python
 1 file changed, 3 insertions(+)
 create mode 100644 .gitignore
0665ca9 Ignora relatórios, notas e cache do Python
784d5da Acrescenta os contos das 16h
840d858 Acrescenta o cordel das 16h
a1d100b Agenda inicial e boletim por pavilhão
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:20:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:20:00-03:00"
(exit $__st)
{
git show --stat HEAD
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 21 · Terminal · o que o último commit alterou' 0 <<'FIM_DO_QUADRO'
commit 0665ca98457c0ecf3e83d96eefdb20b08998213d
Author: Ana Souza <ana@feira.example>
Date:   Mon Jun 1 09:19:00 2026 -0300

    Ignora relatórios, notas e cache do Python

 .gitignore | 3 +++
 1 file changed, 3 insertions(+)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:21:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:21:00-03:00"
(exit $__st)
{
git log --oneline -- agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 21 · Terminal · só os commits que tocaram na agenda' 0 <<'FIM_DO_QUADRO'
784d5da Acrescenta os contos das 16h
840d858 Acrescenta o cordel das 16h
a1d100b Agenda inicial e boletim por pavilhão
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:22:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:22:00-03:00"
(exit $__st)
{
git log --oneline -2
git log --oneline --grep=cordel
git log --oneline --author=Ana -1
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 21 · Terminal · outras formas de pedir a história' 0 <<'FIM_DO_QUADRO'
0665ca9 Ignora relatórios, notas e cache do Python
784d5da Acrescenta os contos das 16h
840d858 Acrescenta o cordel das 16h
0665ca9 Ignora relatórios, notas e cache do Python
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:23:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:23:00-03:00"
(exit $__st)
{
git show HEAD~2:agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 22 · Terminal · a agenda como estava dois commits atrás' 0 <<'FIM_DO_QUADRO'
10h Norte Poesia
10h Sul Troca
14h Norte Autores
14h Sul Capas
16h Sul Cordel
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:24:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:24:00-03:00"
(exit $__st)
{
git diff --stat HEAD~2 HEAD
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 22 · Terminal · o que mudou entre dois commits' 0 <<'FIM_DO_QUADRO'
 .gitignore | 3 +++
 agenda.txt | 1 +
 2 files changed, 4 insertions(+)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:25:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:25:00-03:00"
(exit $__st)
{
git cat-file -p HEAD
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 23 · Terminal · peça ao Git que mostre o registro do commit atual' 0 <<'FIM_DO_QUADRO'
tree fa67946674805ca6d144750b3f97e2a7675e03c7
parent 784d5da9b4c26fc4b3e817929b3c09738bd21881
author Ana Souza <ana@feira.example> 1780316340 -0300
committer Ana Souza <ana@feira.example> 1780316340 -0300

Ignora relatórios, notas e cache do Python
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:26:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:26:00-03:00"
(exit $__st)
{
printf '%s\n' 'linha errada' > agenda.txt
git status -s
wc -l < agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 25 · Terminal · estrague a agenda de propósito' 0 <<'FIM_DO_QUADRO'
 M agenda.txt
1
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:27:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:27:00-03:00"
(exit $__st)
{
git restore agenda.txt
git status -s
wc -l < agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 25 · Terminal · traga de volta a versão gravada' 0 <<'FIM_DO_QUADRO'
6
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:28:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:28:00-03:00"
(exit $__st)
{
printf '%s\n' '18h Sul Sarau' >> agenda.txt
git add agenda.txt
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 26 · Terminal · acrescente uma atividade e prepare' 0 <<'FIM_DO_QUADRO'
M  agenda.txt
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:29:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:29:00-03:00"
(exit $__st)
{
git restore --staged agenda.txt
git status -s
tail -n 1 agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 26 · Terminal · desfaça o add' 0 <<'FIM_DO_QUADRO'
 M agenda.txt
18h Sul Sarau
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:30:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:30:00-03:00"
(exit $__st)
{
git add agenda.txt
git commit -m "Acresenta o sarau"
} > "$base/obtido" 2>&1
__st=$?

export GIT_AUTHOR_DATE="2026-06-01T09:31:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:31:00-03:00"
(exit $__st)
{
git commit --amend -m "Acrescenta o sarau das 18h"
git log --oneline -3
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 27 · Terminal · refaça o commit com a mensagem certa' 0 <<'FIM_DO_QUADRO'
[main 9595ea2] Acrescenta o sarau das 18h
 Date: Mon Jun 1 09:30:00 2026 -0300
 1 file changed, 1 insertion(+)
9595ea2 Acrescenta o sarau das 18h
0665ca9 Ignora relatórios, notas e cache do Python
784d5da Acrescenta os contos das 16h
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:32:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:32:00-03:00"
(exit $__st)
{
git revert --no-edit HEAD
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 28 · Terminal · anule o último commit' 0 <<'FIM_DO_QUADRO'
[main 45bbaaf] Revert "Acrescenta o sarau das 18h"
 Date: Mon Jun 1 09:32:00 2026 -0300
 1 file changed, 1 deletion(-)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:33:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:33:00-03:00"
(exit $__st)
{
git log --oneline -3
tail -n 1 agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 28 · Terminal · leia a história e o fim da agenda' 0 <<'FIM_DO_QUADRO'
45bbaaf Revert "Acrescenta o sarau das 18h"
9595ea2 Acrescenta o sarau das 18h
0665ca9 Ignora relatórios, notas e cache do Python
16h Norte Contos
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:34:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:34:00-03:00"
(exit $__st)
{
git restore --source=HEAD~4 agenda.txt
wc -l < agenda.txt
git status -s
git restore agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 29 · Terminal · traga para a pasta a agenda de quatro commits atrás, olhe e devolva' 0 <<'FIM_DO_QUADRO'
5
 M agenda.txt
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:35:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:35:00-03:00"
(exit $__st)
{
git switch -c contagem
git branch
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 31 · Terminal · crie o branch contagem e passe para ele' 0 <<'FIM_DO_QUADRO'
Switched to a new branch 'contagem'
* contagem
  main
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:36:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:36:00-03:00"
(exit $__st)
{
cp ~/Downloads/apoio-git/exemplos/contagem.py .
python3 contagem.py
git add contagem.py
git commit -m "Acrescenta a contagem por pavilhão"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 31 · Terminal · copie o programa do anexo, teste e grave' 0 <<'FIM_DO_QUADRO'
Norte 3
Sul 3
[contagem 14f9ec1] Acrescenta a contagem por pavilhão
 1 file changed, 12 insertions(+)
 create mode 100644 contagem.py
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:37:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:37:00-03:00"
(exit $__st)
{
git switch main
ls
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · volte para main e liste a pasta' 0 <<'FIM_DO_QUADRO'
Switched to branch 'main'
agenda.txt
boletim.py
notas.txt
relatorios
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:38:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:38:00-03:00"
(exit $__st)
{
git switch contagem
ls
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · vá para contagem e liste de novo' 0 <<'FIM_DO_QUADRO'
Switched to branch 'contagem'
agenda.txt
boletim.py
contagem.py
notas.txt
relatorios
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:39:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:39:00-03:00"
(exit $__st)
{
git log --oneline --graph --all --decorate -3
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · a história dos dois branches, em um desenho' 0 <<'FIM_DO_QUADRO'
* 14f9ec1 (HEAD -> contagem) Acrescenta a contagem por pavilhão
* 45bbaaf (main) Revert "Acrescenta o sarau das 18h"
* 9595ea2 Acrescenta o sarau das 18h
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:40:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:40:00-03:00"
(exit $__st)
{
git switch main
git merge contagem
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 33 · Terminal · volte para main e junte contagem' 0 <<'FIM_DO_QUADRO'
Switched to branch 'main'
Updating 45bbaaf..14f9ec1
Fast-forward
 contagem.py | 12 ++++++++++++
 1 file changed, 12 insertions(+)
 create mode 100644 contagem.py
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:41:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:41:00-03:00"
(exit $__st)
{
git log --oneline -1
git branch -d contagem
git branch
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 33 · Terminal · os dois nomes apontam para o mesmo commit; apague o que não serve mais' 0 <<'FIM_DO_QUADRO'
14f9ec1 Acrescenta a contagem por pavilhão
Deleted branch contagem (was 14f9ec1).
* main
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:42:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:42:00-03:00"
(exit $__st)
{
git switch -c horarios
sed 's/14h Sul Capas/15h Sul Capas/' agenda.txt > nova.txt
mv nova.txt agenda.txt
git commit -am "Passa Capas das 14h para as 15h"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 34 · Terminal · no branch horarios, passe Capas para as 15h' 0 <<'FIM_DO_QUADRO'
Switched to a new branch 'horarios'
[horarios 2313876] Passa Capas das 14h para as 15h
 1 file changed, 1 insertion(+), 1 deletion(-)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:43:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:43:00-03:00"
(exit $__st)
{
git switch main
printf '%s\n' '17h Norte Debate' >> agenda.txt
git commit -am "Acrescenta o debate das 17h"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 34 · Terminal · em main, acrescente o debate' 0 <<'FIM_DO_QUADRO'
Switched to branch 'main'
[main 9451bba] Acrescenta o debate das 17h
 1 file changed, 1 insertion(+)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:44:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:44:00-03:00"
(exit $__st)
{
git merge --no-edit horarios
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 35 · Terminal · junte horarios' 0 <<'FIM_DO_QUADRO'
Auto-merging agenda.txt
Merge made by the 'ort' strategy.
 agenda.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:45:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:45:00-03:00"
(exit $__st)
{
git log --oneline --graph -4
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 35 · Terminal · o desenho da história' 0 <<'FIM_DO_QUADRO'
*   7b380e8 Merge branch 'horarios'
|\
| * 2313876 Passa Capas das 14h para as 15h
* | 9451bba Acrescenta o debate das 17h
|/
* 14f9ec1 Acrescenta a contagem por pavilhão
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:46:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:46:00-03:00"
(exit $__st)
{
git switch -c sala
sed 's/10h Sul Troca/10h Norte Troca/' agenda.txt > nova.txt
mv nova.txt agenda.txt
git commit -am "Leva a Troca para o pavilhão Norte"
} > "$base/obtido" 2>&1
__st=$?

export GIT_AUTHOR_DATE="2026-06-01T09:47:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:47:00-03:00"
(exit $__st)
{
git switch main
sed 's/10h Sul Troca/11h Sul Troca/' agenda.txt > nova.txt
mv nova.txt agenda.txt
git commit -am "Passa a Troca para as 11h"
} > "$base/obtido" 2>&1
__st=$?

export GIT_AUTHOR_DATE="2026-06-01T09:48:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:48:00-03:00"
(exit $__st)
{
git merge sala
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 37 · Terminal · tente juntar' 1 <<'FIM_DO_QUADRO'
Auto-merging agenda.txt
CONFLICT (content): Merge conflict in agenda.txt
Automatic merge failed; fix conflicts and then commit the result.
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:49:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:49:00-03:00"
(exit $__st)
{
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 37 · Terminal · o que o Git diz da situação' 0 <<'FIM_DO_QUADRO'
UU agenda.txt
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:50:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:50:00-03:00"
(exit $__st)
{
head -n 6 agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 38 · Terminal · veja o começo do arquivo' 0 <<'FIM_DO_QUADRO'
10h Norte Poesia
<<<<<<< HEAD
11h Sul Troca
=======
10h Norte Troca
>>>>>>> sala
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:51:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:51:00-03:00"
(exit $__st)
{
sed -e '/^<<<<<<< /d' -e '/^=======$/d' -e '/^>>>>>>> /d' \
    -e '/^10h Norte Troca$/d' \
    -e 's/^11h Sul Troca$/11h Norte Troca/' agenda.txt > nova.txt
mv nova.txt agenda.txt
head -n 3 agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 38 · Terminal · a mesma edição, em um comando' 0 <<'FIM_DO_QUADRO'
10h Norte Poesia
11h Norte Troca
14h Norte Autores
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:52:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:52:00-03:00"
(exit $__st)
{
git add agenda.txt
git commit --no-edit
git log --oneline --graph -3
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 39 · Terminal · diga ao Git que está resolvido e conclua o merge' 0 <<'FIM_DO_QUADRO'
[main 8541f39] Merge branch 'sala'
*   8541f39 Merge branch 'sala'
|\
| * 0adea78 Leva a Troca para o pavilhão Norte
* | ad6eeab Passa a Troca para as 11h
|/
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:53:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:53:00-03:00"
(exit $__st)
{
git branch -d horarios sala
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 40 · Terminal · apague os branches já juntados' 0 <<'FIM_DO_QUADRO'
Deleted branch horarios (was 2313876).
Deleted branch sala (was 0adea78).
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:54:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:54:00-03:00"
(exit $__st)
{
git tag -a v1.0 -m "Agenda enviada à gráfica"
git tag
git log --oneline -1
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 40 · Terminal · marque a versão 1.0' 0 <<'FIM_DO_QUADRO'
v1.0
8541f39 Merge branch 'sala'
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:55:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:55:00-03:00"
(exit $__st)
{
git show -s v1.0
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 40 · Terminal · o registro da tag e o commit marcado' 0 <<'FIM_DO_QUADRO'
tag v1.0
Tagger: Ana Souza <ana@feira.example>
Date:   Mon Jun 1 09:54:00 2026 -0300

Agenda enviada à gráfica

commit 8541f39ae2df2c95285f9e32483c628a9b0df176
Merge: ad6eeab 0adea78
Author: Ana Souza <ana@feira.example>
Date:   Mon Jun 1 09:52:00 2026 -0300

    Merge branch 'sala'

    # Conflicts:
    #       agenda.txt
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:56:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:56:00-03:00"
(exit $__st)
{
git show v1.0:agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 41 · Terminal · a agenda como foi para a gráfica, a qualquer momento' 0 <<'FIM_DO_QUADRO'
10h Norte Poesia
11h Norte Troca
14h Norte Autores
15h Sul Capas
16h Sul Cordel
16h Norte Contos
17h Norte Debate
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:56:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:56:00-03:00"
(exit $__st)
{
echo "18h Sul Encerramento" >> agenda.txt
git status -s
git stash
git status -s
git stash list
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 42 · Terminal · uma mudança pela metade, guardada' 0 <<'FIM_DO_QUADRO'
 M agenda.txt
Saved working directory and index state WIP on main: 8541f39 Merge branch 'sala'
stash@{0}: WIP on main: 8541f39 Merge branch 'sala'
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:56:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:56:00-03:00"
(exit $__st)
{
git stash pop -q
git status -s
tail -n 1 agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 42 · Terminal · de volta ao trabalho' 0 <<'FIM_DO_QUADRO'
 M agenda.txt
18h Sul Encerramento
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:56:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:56:00-03:00"
(exit $__st)
{
git restore agenda.txt
git status -s
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 43 · Terminal · o encerramento era só um teste' 0 <<'FIM_DO_QUADRO'
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:57:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:57:00-03:00"
(exit $__st)
{
git init --bare ~/servidor/feira.git
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 45 · Terminal · crie o repositório do servidor' 0 <<'FIM_DO_QUADRO'
Initialized empty Git repository in /Users/ana/servidor/feira.git/
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:58:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:58:00-03:00"
(exit $__st)
{
ls ~/servidor/feira.git/refs
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 45 · Terminal · onde ficam os nomes de branches e tags' 0 <<'FIM_DO_QUADRO'
heads
tags
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:59:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:59:00-03:00"
(exit $__st)
{
cd ~/feira
git remote add origin ~/servidor/feira.git
git remote -v
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 46 · Terminal · no repositório de Ana, registre o remoto' 0 <<'FIM_DO_QUADRO'
origin	/Users/ana/servidor/feira.git (fetch)
origin	/Users/ana/servidor/feira.git (push)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:00:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:00:00-03:00"
(exit $__st)
{
git push -u origin main
git push origin v1.0
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 47 · Terminal · envie main e a tag' 0 <<'FIM_DO_QUADRO'
To /Users/ana/servidor/feira.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
To /Users/ana/servidor/feira.git
 * [new tag]         v1.0 -> v1.0
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:01:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:01:00-03:00"
(exit $__st)
{
git status -sb
git branch -vv
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 47 · Terminal · a situação, com a ligação' 0 <<'FIM_DO_QUADRO'
## main...origin/main
* main 8541f39 [origin/main] Merge branch 'sala'
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:02:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:02:00-03:00"
(exit $__st)
{
cd ~
git clone ~/servidor/feira.git feira-bia
cd feira-bia
git log --oneline -3
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 48 · Terminal · em outra pasta, faça o papel de Bia' 0 <<'FIM_DO_QUADRO'
Cloning into 'feira-bia'...
done.
8541f39 Merge branch 'sala'
ad6eeab Passa a Troca para as 11h
0adea78 Leva a Troca para o pavilhão Norte
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:03:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:03:00-03:00"
(exit $__st)
{
git config user.name "Bia Lima"
git config user.email "bia@feira.example"
ls
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 48 · Terminal · neste repositório, os commits serão assinados por Bia' 0 <<'FIM_DO_QUADRO'
agenda.txt
boletim.py
contagem.py
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:04:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:04:00-03:00"
(exit $__st)
{
printf '%s\n' '18h Norte Oficina' >> agenda.txt
git commit -am "Acrescenta a oficina das 18h"
git status -sb
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 49 · Terminal · como Bia: grave e envie' 0 <<'FIM_DO_QUADRO'
[main 8edea04] Acrescenta a oficina das 18h
 1 file changed, 1 insertion(+)
## main...origin/main [ahead 1]
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:05:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:05:00-03:00"
(exit $__st)
{
git push
git status -sb
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 49 · Terminal · envie e pergunte de novo' 0 <<'FIM_DO_QUADRO'
To /Users/ana/servidor/feira.git
   8541f39..8edea04  main -> main
## main...origin/main
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:06:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:06:00-03:00"
(exit $__st)
{
cd ~/feira
git fetch
git status -sb
git log --oneline main..origin/main
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 50 · Terminal · como Ana: busque e veja a situação' 0 <<'FIM_DO_QUADRO'
From /Users/ana/servidor/feira
   8541f39..8edea04  main       -> origin/main
## main...origin/main [behind 1]
8edea04 Acrescenta a oficina das 18h
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:07:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:07:00-03:00"
(exit $__st)
{
git merge origin/main
tail -n 1 agenda.txt
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 50 · Terminal · junte o que chegou' 0 <<'FIM_DO_QUADRO'
Updating 8541f39..8edea04
Fast-forward
 agenda.txt | 1 +
 1 file changed, 1 insertion(+)
18h Norte Oficina
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:08:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:08:00-03:00"
(exit $__st)
{
cd ~/feira-bia
printf '%s\n' '*.log' >> .gitignore
git commit -am "Ignora arquivos de log"
git push
} > "$base/obtido" 2>&1
__st=$?

export GIT_AUTHOR_DATE="2026-06-01T10:09:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:09:00-03:00"
(exit $__st)
{
cd ~/feira
printf '%s\n' '19h Sul Encerramento' >> agenda.txt
git commit -am "Acrescenta o encerramento das 19h"
git push
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 51 · Terminal · como Ana, sem saber disso: uma atividade nova, e a tentativa de enviar' 1 <<'FIM_DO_QUADRO'
[main 9e677f1] Acrescenta o encerramento das 19h
 1 file changed, 1 insertion(+)
To /Users/ana/servidor/feira.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '/Users/ana/servidor/feira.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:10:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:10:00-03:00"
(exit $__st)
{
git fetch
git merge --no-edit origin/main
git push
git log --oneline --graph -4
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 52 · Terminal · busque, junte e envie' 0 <<'FIM_DO_QUADRO'
From /Users/ana/servidor/feira
   8edea04..e8cbc81  main       -> origin/main
Merge made by the 'ort' strategy.
 .gitignore | 1 +
 1 file changed, 1 insertion(+)
To /Users/ana/servidor/feira.git
   e8cbc81..5459f8c  main -> main
*   5459f8c Merge remote-tracking branch 'origin/main'
|\
| * e8cbc81 Ignora arquivos de log
* | 9e677f1 Acrescenta o encerramento das 19h
|/
* 8edea04 Acrescenta a oficina das 18h
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:11:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:11:00-03:00"
(exit $__st)
{
cd ~/feira
git pull
git switch -c pavilhao
sed 's/print(horario, atividade)/print(local, horario, atividade)/' \
    boletim.py > novo.py
mv novo.py boletim.py
python3 boletim.py Sul
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 68 · Terminal · receba, abra o branch e altere' 0 <<'FIM_DO_QUADRO'
Already up to date.
Switched to a new branch 'pavilhao'
Sul 15h Capas
Sul 16h Cordel
Sul 19h Encerramento
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:12:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:12:00-03:00"
(exit $__st)
{
git diff --stat
git commit -am "Mostra o pavilhão em cada linha do boletim"
git switch main
git merge pavilhao
git push
git branch -d pavilhao
git status -sb
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 68 · Terminal · confira, grave, junte, envie e limpe' 0 <<'FIM_DO_QUADRO'
 boletim.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
[pavilhao 6f1730f] Mostra o pavilhão em cada linha do boletim
 1 file changed, 1 insertion(+), 1 deletion(-)
Switched to branch 'main'
Your branch is up to date with 'origin/main'.
Updating 5459f8c..6f1730f
Fast-forward
 boletim.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
To /Users/ana/servidor/feira.git
   5459f8c..6f1730f  main -> main
Deleted branch pavilhao (was 6f1730f).
## main...origin/main
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:13:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:13:00-03:00"
(exit $__st)
{
git log --oneline --grep "log"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 70 · Terminal · ache o commit pela mensagem' 0 <<'FIM_DO_QUADRO'
e8cbc81 Ignora arquivos de log
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:14:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:14:00-03:00"
(exit $__st)
{
git show --stat --oneline e8cbc81
git revert --no-edit e8cbc81
cat .gitignore
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 70 · Terminal · confira o que ele muda e anule só esse, pelo identificador da sua tela' 0 <<'FIM_DO_QUADRO'
e8cbc81 Ignora arquivos de log
 .gitignore | 1 +
 1 file changed, 1 insertion(+)
[main 0c850f2] Revert "Ignora arquivos de log"
 Date: Mon Jun 1 10:14:00 2026 -0300
 1 file changed, 1 deletion(-)
relatorios/
notas.txt
__pycache__/
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T10:15:00-03:00" GIT_COMMITTER_DATE="2026-06-01T10:15:00-03:00"
(exit $__st)
{
git push
git log --oneline -3
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 70 · Terminal · envie e leia o fim da história' 0 <<'FIM_DO_QUADRO'
To /Users/ana/servidor/feira.git
   6f1730f..0c850f2  main -> main
0c850f2 Revert "Ignora arquivos de log"
6f1730f Mostra o pavilhão em cada linha do boletim
5459f8c Merge remote-tracking branch 'origin/main'
FIM_DO_QUADRO

echo
echo "Quadros iguais: $iguais. Diferentes: $diferentes."
echo "Pasta temporária usada: $base"
