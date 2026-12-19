#!/bin/zsh
# verificar-guia.zsh — gerado na montagem do PDF "Bancos de dados e SQL" (Série Como funciona).
# Repete, em uma pasta temporária, os comandos do guia cujas saídas foram conferidas
# e compara cada saída com a impressa. Não toca na sua oficina nem na sua pasta pessoal.
# Uso:  zsh ~/Downloads/apoio-bancos/verificar-guia.zsh

command -v zsh > /dev/null || { zsh() { bash "$@"; }; export -f zsh; }
aqui=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$(mktemp -d)" && pwd -P)
export HOME="$base/Users/ana"
export XDG_CONFIG_HOME="$HOME/.config"
unset GIT_DIR GIT_WORK_TREE GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL
unset LC_ALL
export LC_COLLATE=C GIT_CONFIG_NOSYSTEM=1 GIT_PAGER=cat GIT_TERMINAL_PROMPT=0
mkdir -p "$HOME/Downloads"
cp -R "$aqui" "$HOME/Downloads/apoio-bancos"
cd "$HOME" || exit 1
iguais=0
diferentes=0
__st=0

confere() {
  # $1 rótulo, $2 status esperado; a saída esperada chega pela entrada padrão
  cat > "$base/esperado"
  sed -e "s|$HOME|/Users/ana|g" -e "s|$base||g" -e 's/[[:space:]]*$//' "$base/obtido" \
    | sed -E -e 's/^[[:space:]]+([0-9]+)$/\1/' \
    | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}' > "$base/normal"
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
cd ~/Downloads/apoio-bancos
python3 sql.py "SELECT 1 + 1 AS soma, 'feira' AS nome;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 9 · Terminal · entre na pasta do anexo e faça uma conta' 0 <<'FIM_DO_QUADRO'
soma  nome
----  -----
2     feira
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:02:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:02:00-03:00"
(exit $__st)
{
python3 sql.py "CREATE TABLE atividades (
    id       INTEGER PRIMARY KEY,
    hora     TEXT NOT NULL,
    pavilhao TEXT NOT NULL,
    titulo   TEXT NOT NULL,
    vagas    INTEGER
);"
python3 sql.py "SELECT name FROM sqlite_master WHERE type = 'table';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 10 · Terminal · crie a tabela de atividades' 0 <<'FIM_DO_QUADRO'
name
----------
atividades
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:03:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:03:00-03:00"
(exit $__st)
{
python3 sql.py "INSERT INTO atividades (hora, pavilhao, titulo, vagas)
                VALUES ('10h', 'Norte', 'Poesia', 30);"
python3 sql.py "INSERT INTO atividades (hora, pavilhao, titulo, vagas)
                VALUES ('10h', 'Sul', 'Troca', 50),
                       ('11h', 'Norte', 'Oficina de zines', NULL);"
python3 sql.py "SELECT * FROM atividades;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 11 · Terminal · uma linha, depois duas de uma vez, e uma consulta' 0 <<'FIM_DO_QUADRO'
(1 linha afetada)
(2 linhas afetadas)
id  hora  pavilhao  titulo            vagas
--  ----  --------  ----------------  -----
1   10h   Norte     Poesia            30
2   10h   Sul       Troca             50
3   11h   Norte     Oficina de zines  NULL
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:04:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:04:00-03:00"
(exit $__st)
{
python3 sql.py -f sql/agenda.sql
python3 sql.py "SELECT count(*) FROM atividades;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 11 · Terminal · rode o arquivo e conte as linhas' 0 <<'FIM_DO_QUADRO'
(8 linhas afetadas)
count(*)
--------
8
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:05:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:05:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT titulo, hora FROM atividades;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 14 · Terminal · duas colunas' 0 <<'FIM_DO_QUADRO'
titulo            hora
----------------  ----
Poesia            10h
Troca             10h
Autores           14h
Capas             14h
Cordel            16h
Contos            16h
Encerramento      19h
Oficina de zines  11h
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:06:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:06:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT titulo || ' (' || pavilhao || ')' AS onde,
                       vagas * 2 AS dobro
                FROM atividades WHERE id <= 3;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 14 · Terminal · um texto montado e uma conta' 0 <<'FIM_DO_QUADRO'
onde             dobro
---------------  -----
Poesia (Norte)   60
Troca (Sul)      100
Autores (Norte)  80
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:07:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:07:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT titulo, vagas FROM atividades
                WHERE pavilhao = 'Sul' AND vagas >= 25;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 15 · Terminal · no Sul, com pelo menos 25 vagas' 0 <<'FIM_DO_QUADRO'
titulo        vagas
------------  -----
Troca         50
Capas         25
Encerramento  100
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:08:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:08:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT hora, titulo FROM atividades
                WHERE hora IN ('10h', '11h') OR titulo LIKE 'C%';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 15 · Terminal · de manhã, ou com título iniciado por C' 0 <<'FIM_DO_QUADRO'
hora  titulo
----  ----------------
10h   Poesia
10h   Troca
14h   Capas
16h   Cordel
16h   Contos
11h   Oficina de zines
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:09:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:09:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT titulo, vagas FROM atividades
                ORDER BY vagas DESC LIMIT 3;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 16 · Terminal · por vagas, da maior para a menor, só as três primeiras' 0 <<'FIM_DO_QUADRO'
titulo        vagas
------------  -----
Encerramento  100
Troca         50
Autores       40
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:10:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:10:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT pavilhao, hora, titulo FROM atividades
                ORDER BY pavilhao, hora;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 16 · Terminal · por pavilhão e, dentro de cada um, por horário' 0 <<'FIM_DO_QUADRO'
pavilhao  hora  titulo
--------  ----  ----------------
Norte     10h   Poesia
Norte     11h   Oficina de zines
Norte     14h   Autores
Norte     16h   Contos
Sul       10h   Troca
Sul       14h   Capas
Sul       16h   Cordel
Sul       19h   Encerramento
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:11:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:11:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT count(*) AS atividades, sum(vagas) AS vagas,
                       min(vagas) AS menor, max(vagas) AS maior
                FROM atividades;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 17 · Terminal · um resumo da agenda' 0 <<'FIM_DO_QUADRO'
atividades  vagas  menor  maior
----------  -----  -----  -----
8           295    20     100
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:12:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:12:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT DISTINCT hora FROM atividades ORDER BY hora;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 17 · Terminal · que horários a agenda tem' 0 <<'FIM_DO_QUADRO'
hora
----
10h
11h
14h
16h
19h
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:13:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:13:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT count(*) AS atividades, round(avg(vagas), 1) AS media
                FROM atividades WHERE pavilhao = 'Norte';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 18 · Terminal · só o pavilhão Norte' 0 <<'FIM_DO_QUADRO'
atividades  media
----------  -----
4           33.3
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:14:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:14:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT count(DISTINCT hora) AS horarios, count(*) AS atividades
                FROM atividades;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 18 · Terminal · quantos horários diferentes' 0 <<'FIM_DO_QUADRO'
horarios  atividades
--------  ----------
5         8
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:15:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:15:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT pavilhao, count(*) AS atividades, sum(vagas) AS vagas
                FROM atividades GROUP BY pavilhao;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 19 · Terminal · atividades e vagas por pavilhão' 0 <<'FIM_DO_QUADRO'
pavilhao  atividades  vagas
--------  ----------  -----
Norte     4           100
Sul       4           195
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:16:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:16:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT hora, count(*) AS atividades FROM atividades
                GROUP BY hora ORDER BY atividades DESC, hora;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 19 · Terminal · por horário, do mais cheio ao mais vazio' 0 <<'FIM_DO_QUADRO'
hora  atividades
----  ----------
10h   2
14h   2
16h   2
11h   1
19h   1
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:17:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:17:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT hora, count(*) AS atividades
                FROM atividades
                WHERE titulo <> 'Encerramento'
                GROUP BY hora
                HAVING count(*) > 1
                ORDER BY hora;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 20 · Terminal · horários com mais de uma atividade, sem contar o encerramento' 0 <<'FIM_DO_QUADRO'
hora  atividades
----  ----------
10h   2
14h   2
16h   2
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:18:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:18:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT count(*) AS mais_de_30 FROM atividades WHERE vagas > 30;
                SELECT count(*) AS ate_30 FROM atividades WHERE vagas <= 30;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 21 · Terminal · quem tem mais de 30 vagas, e quem tem 30 ou menos' 0 <<'FIM_DO_QUADRO'
mais_de_30
----------
3

ate_30
------
4
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:19:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:19:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT titulo FROM atividades WHERE vagas = NULL;
                SELECT titulo FROM atividades WHERE vagas IS NULL;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 21 · Terminal · procurar o valor ausente: o jeito errado e o certo' 0 <<'FIM_DO_QUADRO'
titulo
------
(nenhuma linha)

titulo
----------------
Oficina de zines
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:20:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:20:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT titulo, coalesce(vagas, 'sem limite') AS vagas FROM atividades
                WHERE hora = '11h';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 22 · Terminal · um texto no lugar do ausente, só na apresentação' 0 <<'FIM_DO_QUADRO'
titulo            vagas
----------------  ----------
Oficina de zines  sem limite
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:21:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:21:00-03:00"
(exit $__st)
{
python3 sql.py "UPDATE atividades SET vagas = vagas + 5 WHERE titulo = 'Cordel';"
python3 sql.py "SELECT titulo, vagas FROM atividades WHERE titulo = 'Cordel';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 24 · Terminal · o cordel ganha cinco vagas' 0 <<'FIM_DO_QUADRO'
(1 linha afetada)
titulo  vagas
------  -----
Cordel  25
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:22:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:22:00-03:00"
(exit $__st)
{
python3 sql.py "UPDATE atividades SET hora = '15h', vagas = vagas + 10
                WHERE hora = '14h';"
python3 sql.py "SELECT hora, titulo, vagas FROM atividades WHERE hora = '15h';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 24 · Terminal · as atividades das 14h passam para as 15h, com 10 vagas a mais' 0 <<'FIM_DO_QUADRO'
(2 linhas afetadas)
hora  titulo   vagas
----  -------  -----
15h   Autores  50
15h   Capas    35
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:23:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:23:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT id, titulo FROM atividades WHERE id = 8;"
python3 sql.py "DELETE FROM atividades WHERE id = 8;"
python3 sql.py "SELECT count(*) AS restam FROM atividades;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 25 · Terminal · veja o que vai sair, e então apague' 0 <<'FIM_DO_QUADRO'
id  titulo
--  ----------------
8   Oficina de zines
(1 linha afetada)
restam
------
7
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:24:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:24:00-03:00"
(exit $__st)
{
python3 sql.py "INSERT INTO atividades (hora, pavilhao, titulo)
                VALUES ('20h', 'Norte', 'Sarau');"
python3 sql.py "SELECT id, titulo FROM atividades ORDER BY id DESC LIMIT 2;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 25 · Terminal · uma atividade nova, sem informar o id' 0 <<'FIM_DO_QUADRO'
(1 linha afetada)
id  titulo
--  ------------
8   Sarau
7   Encerramento
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:25:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:25:00-03:00"
(exit $__st)
{
python3 sql.py -f sql/troca.sql
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 26 · Terminal · rode a troca' 0 <<'FIM_DO_QUADRO'
(1 linha afetada)
(1 linha afetada)

titulo  pavilhao
------  --------
Poesia  Sul
Troca   Norte
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:26:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:26:00-03:00"
(exit $__st)
{
python3 sql.py -f sql/desistir.sql
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 27 · Terminal · apague metade da agenda, olhe e desista' 0 <<'FIM_DO_QUADRO'
(4 linhas afetadas)

restam
------
4

restam
------
8
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:27:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:27:00-03:00"
(exit $__st)
{
python3 sql.py "INSERT INTO atividades (hora, titulo) VALUES ('21h', 'Baile');"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 28 · Terminal · uma atividade sem pavilhão' 1 <<'FIM_DO_QUADRO'
Erro: NOT NULL constraint failed: atividades.pavilhao
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:28:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:28:00-03:00"
(exit $__st)
{
python3 sql.py "INSERT INTO atividades (id, hora, pavilhao, titulo)
                VALUES (1, '21h', 'Sul', 'Baile');"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 28 · Terminal · um id que já existe' 1 <<'FIM_DO_QUADRO'
Erro: UNIQUE constraint failed: atividades.id
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:29:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:29:00-03:00"
(exit $__st)
{
python3 sql.py -f sql/criar_feira.sql
python3 sql.py "SELECT * FROM pavilhoes;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 31 · Terminal · crie o banco novo e veja os pavilhões' 0 <<'FIM_DO_QUADRO'
(3 linhas afetadas)
(8 linhas afetadas)
(5 linhas afetadas)
(9 linhas afetadas)
id  nome   capacidade
--  -----  ----------
1   Norte  80
2   Sul    120
3   Leste  40
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:30:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:30:00-03:00"
(exit $__st)
{
python3 sql.py "INSERT INTO atividades (hora, pavilhao_id, titulo)
                VALUES ('20h', 9, 'Sarau');"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · uma atividade em um pavilhão que não existe' 1 <<'FIM_DO_QUADRO'
Erro: FOREIGN KEY constraint failed
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:31:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:31:00-03:00"
(exit $__st)
{
python3 sql.py "DELETE FROM pavilhoes WHERE id = 1;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · apagar um pavilhão que tem atividades' 1 <<'FIM_DO_QUADRO'
Erro: FOREIGN KEY constraint failed
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:32:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:32:00-03:00"
(exit $__st)
{
python3 sql.py "UPDATE atividades SET vagas = -5 WHERE id = 1;"
python3 sql.py "INSERT INTO pessoas (nome, email)
                VALUES ('Ana L.', 'ana@exemplo.com');"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 32 · Terminal · vagas negativas, e um e-mail repetido' 1 <<'FIM_DO_QUADRO'
Erro: CHECK constraint failed: vagas >= 0
Erro: UNIQUE constraint failed: pessoas.email
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:33:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:33:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT a.hora, a.titulo, p.nome AS pavilhao
                FROM atividades AS a
                JOIN pavilhoes AS p ON p.id = a.pavilhao_id
                WHERE a.hora >= '14h'
                ORDER BY a.hora, p.nome;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 33 · Terminal · cada atividade com o nome do seu pavilhão' 0 <<'FIM_DO_QUADRO'
hora  titulo        pavilhao
----  ------------  --------
14h   Autores       Norte
14h   Capas         Sul
16h   Contos        Norte
16h   Cordel        Sul
19h   Encerramento  Sul
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:34:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:34:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT p.nome, a.titulo
                FROM pavilhoes AS p
                LEFT JOIN atividades AS a
                       ON a.pavilhao_id = p.id AND a.hora < '12h'
                WHERE p.capacidade < 100
                ORDER BY p.id, a.hora;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 34 · Terminal · os pavilhões menores e suas atividades da manhã' 0 <<'FIM_DO_QUADRO'
nome   titulo
-----  ----------------
Norte  Poesia
Norte  Oficina de zines
Leste  NULL
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:35:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:35:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT p.nome, count(a.id) AS atividades
                FROM pavilhoes AS p
                LEFT JOIN atividades AS a ON a.pavilhao_id = p.id
                GROUP BY p.id ORDER BY p.nome;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 34 · Terminal · quantas atividades há em cada pavilhão' 0 <<'FIM_DO_QUADRO'
nome   atividades
-----  ----------
Leste  0
Norte  4
Sul    4
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:36:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:36:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT p.nome, p.email
                FROM inscricoes AS i
                JOIN pessoas AS p ON p.id = i.pessoa_id
                JOIN atividades AS a ON a.id = i.atividade_id
                WHERE a.titulo = 'Cordel'
                ORDER BY p.nome;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 35 · Terminal · quem está inscrito no cordel' 0 <<'FIM_DO_QUADRO'
nome       email
---------  ---------------
Ana Lima   ana@exemplo.com
Bia Souza  bia@exemplo.com
Léo Dias   leo@exemplo.com
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:37:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:37:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT a.hora, a.titulo
                FROM inscricoes AS i
                JOIN pessoas AS p ON p.id = i.pessoa_id
                JOIN atividades AS a ON a.id = i.atividade_id
                WHERE p.email = 'ana@exemplo.com'
                ORDER BY a.hora;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 36 · Terminal · o caminho inverso: as atividades da Ana' 0 <<'FIM_DO_QUADRO'
hora  titulo
----  ------
10h   Poesia
14h   Capas
16h   Cordel
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:38:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:38:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT a.titulo, count(i.pessoa_id) AS inscritos
                FROM atividades AS a
                LEFT JOIN inscricoes AS i ON i.atividade_id = a.id
                GROUP BY a.id
                ORDER BY inscritos DESC, a.titulo;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 37 · Terminal · inscritos por atividade, das mais procuradas às menos' 0 <<'FIM_DO_QUADRO'
titulo            inscritos
----------------  ---------
Cordel            3
Poesia            3
Autores           1
Capas             1
Encerramento      1
Contos            0
Oficina de zines  0
Troca             0
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:39:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:39:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT p.nome, count(*) AS inscricoes
                FROM pessoas AS p
                JOIN inscricoes AS i ON i.pessoa_id = p.id
                GROUP BY p.id
                HAVING count(*) > 2;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 37 · Terminal · pessoas com mais de duas inscrições' 0 <<'FIM_DO_QUADRO'
nome      inscricoes
--------  ----------
Ana Lima  3
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:40:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:40:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT nome FROM pessoas
                WHERE id NOT IN (SELECT pessoa_id FROM inscricoes);"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 38 · Terminal · quem não se inscreveu em nada' 0 <<'FIM_DO_QUADRO'
nome
---------
Caio Melo
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:41:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:41:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT titulo, vagas FROM atividades
                WHERE vagas > (SELECT avg(vagas) FROM atividades)
                ORDER BY vagas;"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 38 · Terminal · atividades com mais vagas que a média' 0 <<'FIM_DO_QUADRO'
titulo        vagas
------------  -----
Autores       40
Troca         50
Encerramento  100
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:42:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:42:00-03:00"
(exit $__st)
{
python3 sql.py "EXPLAIN QUERY PLAN
                SELECT * FROM atividades WHERE titulo = 'Cordel';"
python3 sql.py "CREATE INDEX por_titulo ON atividades (titulo);"
python3 sql.py "EXPLAIN QUERY PLAN
                SELECT * FROM atividades WHERE titulo = 'Cordel';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 39 · Terminal · o plano da consulta, antes e depois de criar um índice' 0 <<'FIM_DO_QUADRO'
plano
---------------
SCAN atividades
plano
---------------------------------------------------
SEARCH atividades USING INDEX por_titulo (titulo=?)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:43:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:43:00-03:00"
(exit $__st)
{
python3 exemplos/primeiro.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 42 · Terminal · rode o programa' 0 <<'FIM_DO_QUADRO'
[('10h', 'Troca'), ('14h', 'Autores'), ('19h', 'Encerramento')]
10h Poesia
10h Troca
8 atividades
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:44:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:44:00-03:00"
(exit $__st)
{
python3 exemplos/parametros.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 43 · Terminal · o mesmo valor, dos dois jeitos' 0 <<'FIM_DO_QUADRO'
SELECT nome, email FROM pessoas WHERE nome = 'nada' OR '1'='1'
colado:    5 linhas
SELECT nome, email FROM pessoas WHERE nome = ?
parâmetro: 0 linhas
[('Ana Lima', 'ana@exemplo.com')]
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:45:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:45:00-03:00"
(exit $__st)
{
python3 exemplos/gravar.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 44 · Terminal · duas pessoas, a segunda com e-mail repetido' 0 <<'FIM_DO_QUADRO'
antes: 5
recusado: UNIQUE constraint failed: pessoas.email
depois do bloco recusado: 5
id criado: 6 | agora: 6
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:46:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:46:00-03:00"
(exit $__st)
{
python3 exemplos/linhas.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 46 · Terminal · rode o programa' 0 <<'FIM_DO_QUADRO'
Cordel 16h ['id', 'hora', 'titulo']
[
  {
    "id": 1,
    "hora": "10h",
    "pavilhao": "Norte",
    "titulo": "Poesia"
  }
]
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:47:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:47:00-03:00"
(exit $__st)
{
python3 exemplos/usar_agenda.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 47 · Terminal · um programa que usa as funções' 0 <<'FIM_DO_QUADRO'
8 atividades, 4 no Sul
criada a atividade 9
recusa: Já existe Sarau às 17h no pavilhão Leste.
recusa: Não há pavilhão chamado Oeste.
recusa: A atividade 1 tem inscrições.
apagou a 9 ? True
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:48:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:48:00-03:00"
(exit $__st)
{
python3 exemplos/csv_banco.py
head -4 relatorio.csv
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 48 · Terminal · importe três pessoas e veja o começo do relatório' 0 <<'FIM_DO_QUADRO'
importadas: 3
nome,inscricoes
Ana Lima,3
Bia Souza,2
Léo Dias,2
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:49:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:49:00-03:00"
(exit $__st)
{
python3 sql.py "SELECT hora, titulo FROM atividades
                WHERE titulo LIKE '%desenh%';"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 50 · Terminal · procure desenho nos títulos' 0 <<'FIM_DO_QUADRO'
hora  titulo
----  ------
(nenhuma linha)
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:50:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:50:00-03:00"
(exit $__st)
{
python3 sql.py -f sql/ocupacao.sql
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 53 · Terminal · rode a solução do anexo' 0 <<'FIM_DO_QUADRO'
titulo        inscritos  vagas  livres
------------  ---------  -----  ------
Cordel        3          3      0
Capas         1          25     24
Poesia        3          30     27
Contos        0          30     30
Autores       1          40     39
Troca         0          50     50
Encerramento  1          100    99
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:51:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:51:00-03:00"
(exit $__st)
{
python3 solucoes/inscrever.py caio@exemplo.com Cordel
python3 solucoes/inscrever.py caio@exemplo.com Poesia
python3 solucoes/inscrever.py caio@exemplo.com Poesia
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 55 · Terminal · lotada, feita e repetida' 0 <<'FIM_DO_QUADRO'
atividade lotada
inscrição feita, 4 no total
já estava inscrita
FIM_DO_QUADRO

echo
echo "Quadros iguais: $iguais. Diferentes: $diferentes."
echo "Pasta temporária usada: $base"
