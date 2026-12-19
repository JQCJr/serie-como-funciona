#!/bin/zsh
# verificar-guia.zsh — gerado na montagem do PDF "Redes, HTTP e APIs" (Série Como funciona).
# Repete, em uma pasta temporária, os comandos do guia cujas saídas foram conferidas
# e compara cada saída com a impressa. Não toca na sua oficina nem na sua pasta pessoal.
# Uso:  zsh ~/Downloads/apoio-redes/verificar-guia.zsh

command -v zsh > /dev/null || { zsh() { bash "$@"; }; export -f zsh; }
aqui=$(cd "$(dirname "$0")" && pwd)
base=$(cd "$(mktemp -d)" && pwd -P)
export HOME="$base/Users/ana"
export XDG_CONFIG_HOME="$HOME/.config"
unset GIT_DIR GIT_WORK_TREE GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL
unset LC_ALL
export LC_COLLATE=C GIT_CONFIG_NOSYSTEM=1 GIT_PAGER=cat GIT_TERMINAL_PROMPT=0
mkdir -p "$HOME/Downloads"
cp -R "$aqui" "$HOME/Downloads/apoio-redes"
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
{ printf 'silent\nshow-error\n' > ~/.curlrc; } > /dev/null 2>&1

export GIT_AUTHOR_DATE="2026-06-01T09:02:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:02:00-03:00"
(exit $__st)
{
cd ~/Downloads/apoio-redes
python3 exemplos/partes_url.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 8 · Terminal · entre na pasta do anexo e rode' 0 <<'FIM_DO_QUADRO'
http localhost 8011
/atividades
pavilhao=Sul&hora=14h
lista
{'pavilhao': ['Sul'], 'hora': ['14h']}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:03:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:03:00-03:00"
(exit $__st)
{
python3 -c "import socket; print(socket.gethostbyname('localhost'))"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 9 · Terminal · pergunte o endereço de um nome' 0 <<'FIM_DO_QUADRO'
127.0.0.1
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:04:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:04:00-03:00"
{ cd ~/Downloads/apoio-redes && (python3 feira_api.py > ~/servidor.log 2>&1 & echo $! > ~/api.pid) && sleep 1.5; } > /dev/null 2>&1

export GIT_AUTHOR_DATE="2026-06-01T09:05:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:05:00-03:00"
(exit $__st)
{
curl http://localhost:8011/
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 11 · Terminal, janela 2 · faça o primeiro pedido' 0 <<'FIM_DO_QUADRO'
{
  "servico": "API da feira",
  "versao": 1,
  "recursos": [
    "/atividades",
    "/modelo"
  ]
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:06:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:06:00-03:00"
(exit $__st)
{
python3 exemplos/pedido_bruto.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 14 · Terminal · envie o pedido escrito à mão' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 76

{
  "id": 1,
  "hora": "10h",
  "pavilhao": "Norte",
  "titulo": "Poesia"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:07:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:07:00-03:00"
(exit $__st)
{
curl -i http://localhost:8011/atividades/1
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 16 · Terminal · a resposta inteira, com -i' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 76

{
  "id": 1,
  "hora": "10h",
  "pavilhao": "Norte",
  "titulo": "Poesia"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:08:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:08:00-03:00"
(exit $__st)
{
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8011/atividades/1
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8011/atividades/99
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8011/nada
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 17 · Terminal · três endereços, três códigos' 0 <<'FIM_DO_QUADRO'
200
404
404
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:09:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:09:00-03:00"
(exit $__st)
{
curl -i -X PATCH http://localhost:8011/atividades/1
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 19 · Terminal · escolha o método com -X' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 405 Method Not Allowed
Content-Type: application/json; charset=utf-8
Content-Length: 94
Allow: GET, PUT, DELETE

{
  "erro": "metodo_nao_permitido",
  "detalhe": "Este endereço aceita GET, PUT e DELETE."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:10:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:10:00-03:00"
(exit $__st)
{
curl -H "Accept: application/json" http://localhost:8011/atividades/2
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 20 · Terminal · peça a resposta em JSON, de forma explícita' 0 <<'FIM_DO_QUADRO'
{
  "id": 2,
  "hora": "10h",
  "pavilhao": "Sul",
  "titulo": "Troca"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:11:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:11:00-03:00"
(exit $__st)
{
curl "http://localhost:8011/atividades?pavilhao=Sul&hora=14h"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 22 · Terminal · só as atividades do pavilhão Sul às 14h' 0 <<'FIM_DO_QUADRO'
[
  {
    "id": 4,
    "hora": "14h",
    "pavilhao": "Sul",
    "titulo": "Capas"
  }
]
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:12:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:12:00-03:00"
(exit $__st)
{
python3 exemplos/codificar.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 23 · Terminal · codifique um título com acento e espaços' 0 <<'FIM_DO_QUADRO'
A%C3%A7%C3%A3o%20e%20poesia
pavilhao=Sul&titulo=A%C3%A7%C3%A3o+e+poesia
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:13:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:13:00-03:00"
(exit $__st)
{
python3 exemplos/ler_json.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 27 · Terminal · rode o programa' 0 <<'FIM_DO_QUADRO'
dict Capas False None
{"hora": "16h", "titulo": "A\u00e7\u00e3o e poesia", "lotada": true}
{"hora": "16h", "titulo": "Ação e poesia", "lotada": true}
{
  "hora": "16h",
  "titulo": "Ação e poesia",
  "lotada": true
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:14:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:14:00-03:00"
(exit $__st)
{
python3 exemplos/json_ruim.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 28 · Terminal · quatro documentos inválidos' 0 <<'FIM_DO_QUADRO'
{"hora": "16h",}   inválido na posição 14
{'hora': '16h'}    inválido na posição 1
{"hora": 16h}      inválido na posição 11
{"ok": True}       inválido na posição 7
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:15:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:15:00-03:00"
(exit $__st)
{
echo '{"id":4,"titulo":"Ação"}' | python3 -m json.tool --no-ensure-ascii
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 29 · Terminal · confira e indente um documento' 0 <<'FIM_DO_QUADRO'
{
    "id": 4,
    "titulo": "Ação"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:16:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:16:00-03:00"
(exit $__st)
{
python3 exemplos/bytes.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 30 · Terminal · do texto aos bytes e de volta' 0 <<'FIM_DO_QUADRO'
4 caracteres, 6 bytes
b'A\xc3\xa7\xc3\xa3o'
Ação
AÃ§Ã£o
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:17:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:17:00-03:00"
(exit $__st)
{
curl http://localhost:8011/atividades
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 33 · Terminal · todas as atividades' 0 <<'FIM_DO_QUADRO'
[
  {
    "id": 1,
    "hora": "10h",
    "pavilhao": "Norte",
    "titulo": "Poesia"
  },
  {
    "id": 2,
    "hora": "10h",
    "pavilhao": "Sul",
    "titulo": "Troca"
  },
  {
    "id": 3,
    "hora": "14h",
    "pavilhao": "Norte",
    "titulo": "Autores"
  },
  {
    "id": 4,
    "hora": "14h",
    "pavilhao": "Sul",
    "titulo": "Capas"
  }
]
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:18:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:18:00-03:00"
(exit $__st)
{
curl "http://localhost:8011/atividades?pavilhao=Leste"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 33 · Terminal · um filtro que não encontra nada' 0 <<'FIM_DO_QUADRO'
[]
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:19:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:19:00-03:00"
(exit $__st)
{
curl http://localhost:8011/atividades/3
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 34 · Terminal · a atividade 3' 0 <<'FIM_DO_QUADRO'
{
  "id": 3,
  "hora": "14h",
  "pavilhao": "Norte",
  "titulo": "Autores"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:20:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:20:00-03:00"
(exit $__st)
{
curl -i http://localhost:8011/atividades/99
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 34 · Terminal · uma atividade que não existe, com -i' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
Content-Length: 79

{
  "erro": "nao_encontrada",
  "detalhe": "Não há atividade com o id 99."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:21:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:21:00-03:00"
(exit $__st)
{
curl -X POST http://localhost:8011/atividades
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 35 · Terminal · primeiro, sem chave' 0 <<'FIM_DO_QUADRO'
{
  "erro": "sem_chave",
  "detalhe": "Envie o cabeçalho Authorization: Bearer seguido da chave."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:22:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:22:00-03:00"
(exit $__st)
{
curl -i http://localhost:8011/atividades \
     -H "Authorization: Bearer feira-escrita-123" \
     -H "Content-Type: application/json" \
     -d '{"hora": "16h", "pavilhao": "Sul", "titulo": "Cordel"}'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 35 · Terminal · com a chave, o tipo do corpo e o corpo' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Content-Length: 74
Location: /atividades/5

{
  "id": 5,
  "hora": "16h",
  "pavilhao": "Sul",
  "titulo": "Cordel"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:23:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:23:00-03:00"
(exit $__st)
{
curl -X PUT http://localhost:8011/atividades/5 \
     -H "Authorization: Bearer feira-escrita-123" \
     -H "Content-Type: application/json" \
     -d '{"hora": "17h", "pavilhao": "Sul", "titulo": "Cordel"}'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 37 · Terminal · a atividade 5 muda de horário' 0 <<'FIM_DO_QUADRO'
{
  "id": 5,
  "hora": "17h",
  "pavilhao": "Sul",
  "titulo": "Cordel"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:24:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:24:00-03:00"
(exit $__st)
{
curl -i -X DELETE http://localhost:8011/atividades/5 \
     -H "Authorization: Bearer feira-escrita-123"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 37 · Terminal · apague, com -i' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 204 No Content
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:25:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:25:00-03:00"
(exit $__st)
{
curl -s -o /dev/null -w "%{http_code}\n" -X DELETE \
     -H "Authorization: Bearer feira-escrita-123" \
     http://localhost:8011/atividades/5
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 37 · Terminal · apague de novo, e veja só o código' 0 <<'FIM_DO_QUADRO'
404
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:26:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:26:00-03:00"
(exit $__st)
{
curl http://localhost:8011/atividades \
     -H "Authorization: Bearer feira-escrita-123" \
     -d 'hora=16h'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 38 · Terminal · um corpo que não é JSON' 0 <<'FIM_DO_QUADRO'
{
  "erro": "json_invalido",
  "detalhe": "O corpo do pedido não é JSON válido."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:27:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:27:00-03:00"
(exit $__st)
{
curl -i http://localhost:8011/atividades \
     -H "Authorization: Bearer feira-escrita-123" \
     -H "Content-Type: application/json" \
     -d '{"hora": "16h", "pavilhao": "Sul"}'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 38 · Terminal · um JSON sem um dos campos' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 400 Bad Request
Content-Type: application/json; charset=utf-8
Content-Length: 99

{
  "erro": "campo_faltando",
  "detalhe": "O campo titulo é obrigatório e deve ser um texto."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:28:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:28:00-03:00"
(exit $__st)
{
python3 exemplos/primeiro_pedido.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 42 · Terminal · rode o programa' 0 <<'FIM_DO_QUADRO'
200 application/json; charset=utf-8
10h Troca
14h Capas
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:29:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:29:00-03:00"
(exit $__st)
{
export FEIRA_CHAVE=feira-escrita-123
python3 exemplos/criar.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 43 · Terminal · guarde a chave em uma variável de ambiente e rode' 0 <<'FIM_DO_QUADRO'
201 /atividades/6
{'id': 6, 'hora': '16h', 'pavilhao': 'Sul', 'titulo': 'Cordel'}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:30:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:30:00-03:00"
(exit $__st)
{
python3 exemplos/erros.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 44 · Terminal · três endereços, três desfechos' 0 <<'FIM_DO_QUADRO'
404 HTTPError: houve resposta, com status de erro
--- TimeoutError: a resposta não chegou a tempo
--- URLError: sem conexão | ConnectionRefusedError
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:31:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:31:00-03:00"
(exit $__st)
{
python3 exemplos/tempo.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 45 · Terminal · o mesmo pedido, com dois limites' 0 <<'FIM_DO_QUADRO'
limite 3 s: 200 {'esperou': 1.0}
   esperou menos de 1 s: False
limite 0.4 s: O servidor não respondeu em 0.4 s.
   esperou menos de 1 s: True
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:32:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:32:00-03:00"
(exit $__st)
{
python3 exemplos/tentativas.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 47 · Terminal · com três tentativas e com uma' 0 <<'FIM_DO_QUADRO'
três tentativas: 200 {'tentativa': 3, 'situacao': 'ok'}
uma tentativa:   O servidor respondeu 503: Serviço ocupado. Tente de novo.
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:33:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:33:00-03:00"
(exit $__st)
{
python3 cliente.py listar
python3 cliente.py criar 19h Sul Encerramento
python3 cliente.py listar --pavilhao Sul
python3 cliente.py apagar 7
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 49 · Terminal · liste, crie, filtre e apague' 0 <<'FIM_DO_QUADRO'
 1  10h  Norte  Poesia
 2  10h  Sul    Troca
 3  14h  Norte  Autores
 4  14h  Sul    Capas
 6  16h  Sul    Cordel
5 atividades
201: atividade 7 criada
 2  10h  Sul    Troca
 4  14h  Sul    Capas
 6  16h  Sul    Cordel
 7  19h  Sul    Encerramento
4 atividades
204: atividade 7 apagada
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:34:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:34:00-03:00"
(exit $__st)
{
FEIRA_CHAVE= python3 cliente.py criar 20h Sul Sarau
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 49 · Terminal · sem a chave, só neste comando' 1 <<'FIM_DO_QUADRO'
Erro: Defina a variável FEIRA_CHAVE com a chave de escrita.
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:35:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:35:00-03:00"
(exit $__st)
{
curl -i -X DELETE http://localhost:8011/atividades/1
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 53 · Terminal · sem chave, com -i' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 401 Unauthorized
Content-Type: application/json; charset=utf-8
Content-Length: 101
WWW-Authenticate: Bearer

{
  "erro": "sem_chave",
  "detalhe": "Envie o cabeçalho Authorization: Bearer seguido da chave."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:36:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:36:00-03:00"
(exit $__st)
{
curl -X DELETE http://localhost:8011/atividades/1 \
     -H "Authorization: Bearer feira-leitura-456"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 53 · Terminal · com a chave de leitura' 0 <<'FIM_DO_QUADRO'
{
  "erro": "sem_permissao",
  "detalhe": "Esta chave só permite leitura."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:37:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:37:00-03:00"
(exit $__st)
{
export FEIRA_CHAVE=feira-escrita-123
echo ${#FEIRA_CHAVE}
curl -X POST http://localhost:8011/reiniciar \
     -H "Authorization: Bearer $FEIRA_CHAVE"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 54 · Terminal · a chave em uma variável, usada em um pedido' 0 <<'FIM_DO_QUADRO'
17
{
  "situacao": "dados de volta ao início"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:38:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:38:00-03:00"
(exit $__st)
{
curl http://localhost:8011/modelo \
     -H "Authorization: Bearer $FEIRA_CHAVE" \
     -H "Content-Type: application/json" \
     -d '{"model": "ensaio-1", "max_tokens": 40,
          "messages": [{"role": "user",
                        "content": "O que há no pavilhão Sul?"}]}'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 56 · Terminal · uma pergunta ao serviço de ensaio' 0 <<'FIM_DO_QUADRO'
{
  "id": "msg_0001",
  "type": "message",
  "role": "assistant",
  "model": "ensaio-1",
  "content": [
    {
      "type": "text",
      "text": "A agenda tem 2 atividades para essa pergunta: Troca, Capas."
    }
  ],
  "stop_reason": "end_turn",
  "usage": {
    "input_tokens": 6,
    "output_tokens": 10
  }
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:39:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:39:00-03:00"
(exit $__st)
{
python3 exemplos/modelo.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 58 · Terminal · duas perguntas, a segunda com limite de 6 tokens' 0 <<'FIM_DO_QUADRO'
O que há no pavilhão Sul?
   A agenda tem 2 atividades para essa pergunta: Troca, Capas.
   end_turn | entrada 6 | saída 10
O que há na feira?
   A agenda tem 4 atividades para
   max_tokens | entrada 5 | saída 6
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:40:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:40:00-03:00"
(exit $__st)
{
python3 exemplos/limite.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 59 · Terminal · peça até o servidor recusar' 0 <<'FIM_DO_QUADRO'
1 200
2 200
3 429 | o servidor pede 30 s de espera
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:41:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:41:00-03:00"
(exit $__st)
{
curl -i http://localhost:8011/modelo \
     -H "Authorization: Bearer $FEIRA_CHAVE" \
     -H "Content-Type: application/json" \
     -d '{"model": "ensaio-1", "max_tokens": 5,
          "messages": [{"role": "user", "content": "Oi"}]}'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 60 · Terminal · a resposta 429 inteira' 0 <<'FIM_DO_QUADRO'
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Content-Length: 88
Retry-After: 30

{
  "erro": "limite_atingido",
  "detalhe": "Esta chave já fez 5 pedidos ao modelo."
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:42:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:42:00-03:00"
(exit $__st)
{
curl -X POST http://localhost:8011/reiniciar \
     -H "Authorization: Bearer $FEIRA_CHAVE"
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 60 · Terminal · devolva o servidor ao estado inicial' 0 <<'FIM_DO_QUADRO'
{
  "situacao": "dados de volta ao início"
}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:43:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:43:00-03:00"
(exit $__st)
{
curl -N http://localhost:8011/modelo \
     -H "Authorization: Bearer $FEIRA_CHAVE" \
     -H "Content-Type: application/json" \
     -d '{"model": "ensaio-1", "max_tokens": 2, "stream": true,
          "messages": [{"role": "user",
                        "content": "O que há no pavilhão Sul?"}]}'
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 61 · Terminal · a mesma pergunta, com limite de 2 tokens, em pedaços' 0 <<'FIM_DO_QUADRO'
event: message_start
data: {"type":"message_start"}

event: content_block_delta
data: {"type":"content_block_delta","delta":{"type":"text_delta","text":"A"}}

event: content_block_delta
data: {"type":"content_block_delta","delta":{"type":"text_delta","text":" agenda"}}

event: message_delta
data: {"type":"message_delta","delta":{"stop_reason":"max_tokens"},"usage":{"output_tokens":2}}

event: message_stop
data: {"type":"message_stop"}
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:44:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:44:00-03:00"
(exit $__st)
{
python3 exemplos/pedacos.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 62 · Terminal · a resposta inteira, montada pedaço por pedaço' 0 <<'FIM_DO_QUADRO'
A agenda tem 2 atividades para essa pergunta: Troca, Capas.
10 pedaços | end_turn
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:45:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:45:00-03:00"
(exit $__st)
{
python3 solucoes/resumo.py
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 66 · Terminal, janela 2 · rode a solução do anexo' 0 <<'FIM_DO_QUADRO'
pavilhao Norte 2
pavilhao Sul   2
hora     10h   2
hora     14h   2
total 4
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:46:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:46:00-03:00"
(exit $__st)
{
python3 solucoes/importar.py
python3 solucoes/importar.py
python3 cliente.py listar --pavilhao Norte
} > "$base/obtido" 2>&1
__st=$?
confere 'p. 68 · Terminal, janela 2 · rode duas vezes e liste o pavilhão Norte' 0 <<'FIM_DO_QUADRO'
criadas 3, já existiam 1, recusadas 0
criadas 0, já existiam 4, recusadas 0
 1  10h  Norte  Poesia
 3  14h  Norte  Autores
 6  16h  Norte  Contos
3 atividades
FIM_DO_QUADRO

export GIT_AUTHOR_DATE="2026-06-01T09:47:00-03:00" GIT_COMMITTER_DATE="2026-06-01T09:47:00-03:00"
{ kill $(cat ~/api.pid); } > /dev/null 2>&1

echo
echo "Quadros iguais: $iguais. Diferentes: $diferentes."
echo "Pasta temporária usada: $base"
