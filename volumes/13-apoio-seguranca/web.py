"""Uma loja de estudo em SQLite: quatro falhas clássicas da web e seus consertos.

Tudo roda na memória deste programa. Nada sai para a rede.
Uso: python3 web.py login | busca | reserva | pagina | gerar | arquivo | endereco | sessao | pedido
"""

import hashlib
import hmac
import html
import ipaddress
import secrets
import sqlite3
import sys
from pathlib import Path
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parent


def banco():
    con = sqlite3.connect(':memory:')
    con.executescript(
        """
        CREATE TABLE usuarios (nome TEXT PRIMARY KEY, senha TEXT, papel TEXT);
        CREATE TABLE livros (codigo TEXT PRIMARY KEY, titulo TEXT, preco INTEGER);
        CREATE TABLE reservas (numero INTEGER PRIMARY KEY, dono TEXT, codigo TEXT);
        """
    )
    for nome, senha, papel in (('admin', 'k8#Vz2!pQ9', 'gerente'), ('ana', 'feira2026', 'leitora')):
        resumo = hashlib.sha256(senha.encode()).hexdigest()
        con.execute('INSERT INTO usuarios VALUES (?, ?, ?)', (nome, resumo, papel))
    con.executemany(
        'INSERT INTO livros VALUES (?, ?, ?)',
        [('001', 'Mar, vento e papel', 3000), ('002', 'O mapa da praça', 2500),
         ('003', 'Caderno de cores', 1800)],
    )
    con.executemany(
        'INSERT INTO reservas VALUES (?, ?, ?)',
        [(1041, 'ana', '002'), (1042, 'bruno', '001'), (1043, 'ana', '003')],
    )
    return con


def login_colado(con, nome, senha):
    """ERRADO: o que a pessoa digitou vira parte do comando SQL."""
    resumo = hashlib.sha256(senha.encode()).hexdigest()
    sql = f"SELECT nome, papel FROM usuarios WHERE nome = '{nome}' AND senha = '{resumo}'"
    return sql, con.execute(sql).fetchone()


def login_separado(con, nome, senha):
    """CERTO: o comando tem lacunas, e os valores viajam à parte."""
    resumo = hashlib.sha256(senha.encode()).hexdigest()
    sql = 'SELECT nome, papel FROM usuarios WHERE nome = ? AND senha = ?'
    return sql, con.execute(sql, (nome, resumo)).fetchone()


def busca_colada(con, termo):
    sql = f"SELECT codigo, titulo FROM livros WHERE titulo LIKE '%{termo}%'"
    return sql, con.execute(sql).fetchall()


def busca_separada(con, termo):
    sql = 'SELECT codigo, titulo FROM livros WHERE titulo LIKE ?'
    return sql, con.execute(sql, (f'%{termo}%',)).fetchall()


def reserva_sem_dono(con, usuario, numero):
    """ERRADO: confere que a pessoa entrou, e não de quem é a reserva."""
    sql = 'SELECT numero, dono, codigo FROM reservas WHERE numero = ?'
    return con.execute(sql, (numero,)).fetchone()


def reserva_do_dono(con, usuario, numero):
    """CERTO: a própria consulta só enxerga as reservas de quem pede."""
    sql = 'SELECT numero, dono, codigo FROM reservas WHERE numero = ? AND dono = ?'
    return con.execute(sql, (numero, usuario)).fetchone()


def pagina(comentario, escapar):
    """Monta o HTML de uma página de comentários."""
    texto = html.escape(comentario) if escapar else comentario
    return f'<p class="comentario">{texto}</p>'


def ler_colado(nome):
    """ERRADO: junta a pasta pública e o nome pedido, sem olhar onde o caminho vai dar."""
    return (BASE / 'documentos' / nome).resolve()


def ler_conferido(nome):
    """CERTO: resolve o caminho e confere se ele continua dentro da pasta pública."""
    publica = (BASE / 'documentos').resolve()
    caminho = (publica / nome).resolve()
    return caminho if caminho.is_relative_to(publica) else None


PERMITIDOS = {'capas.feira.example', 'editora.example'}


def pode_buscar(endereco):
    """Antes de o servidor buscar um endereço dado pelo usuário: esquema, nome e lista."""
    partes = urlsplit(endereco)
    if partes.scheme != 'https':
        return 'recusado: só https'
    nome = partes.hostname or ''
    try:
        ipaddress.ip_address(nome)
        return 'recusado: endereço numérico'
    except ValueError:
        pass
    if nome not in PERMITIDOS:
        return 'recusado: fora da lista'
    return 'aceito'


MOLDE = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Comentários da feira</title></head>
<body><h1>Comentários</h1>
{comentarios}
<p id="estado">Nenhum script de comentário rodou nesta página.</p>
</body></html>
"""
ARMADO = ('<script>document.addEventListener("DOMContentLoaded", function () {'
          'document.getElementById("estado").textContent = '
          '"Um script vindo de um comentário rodou nesta página."})</script>')


def ficha(chave, sessao):
    """Ficha contra pedido forjado: HMAC da sessão com uma chave do servidor."""
    return hmac.new(chave, sessao.encode(), hashlib.sha256).hexdigest()[:16]


def aceitar(chave, sessao, recebida):
    return recebida is not None and hmac.compare_digest(ficha(chave, sessao), recebida)


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'login'
    con = banco()
    if modo == 'login':
        tentativas = [('ana', 'feira2026'), ('ana', 'errada'), ("admin' --", 'qualquer')]
        for nome, senha in tentativas:
            sql, linha = login_colado(con, nome, senha)
            print(f'colado   | nome {nome!r} | entra como {linha}')
            if "'" in nome:
                print('  comando enviado |', sql[:62] + '…')
        for nome, senha in tentativas:
            _, linha = login_separado(con, nome, senha)
            print(f'separado | nome {nome!r} | entra como {linha}')
    elif modo == 'search':
        normal = 'mapa'
        torto = "x' UNION SELECT nome, senha FROM usuarios --"
        for termo in (normal, torto):
            _, linhas = busca_colada(con, termo)
            print(f'colada   | termo {termo[:28]!r} | {len(linhas)} linhas')
            for codigo, titulo in linhas:
                print(f'    {codigo} | {titulo[:24]}{"…" if len(titulo) > 24 else ""}')
        for termo in (normal, torto):
            _, linhas = busca_separada(con, termo)
            print(f'separada | termo {termo[:28]!r} | {len(linhas)} linhas')
    elif modo == 'booking':
        for nome, funcao in (('sem conferir o dono', reserva_sem_dono),
                             ('conferindo o dono', reserva_do_dono)):
            for numero in (1041, 1042, 1043, 1044):
                print(f'{nome} | ana pede a reserva {numero} | {funcao(con, "ana", numero)}')
    elif modo == 'page':
        comentarios = ['Gostei do livro 002.',
                       '<script>fetch("/sair?para=outro-site")</script>']
        for c in comentarios:
            print('cru      |', pagina(c, escapar=False))
            escapado = pagina(c, escapar=True)
            print('escapado |', escapado[:60])
            if len(escapado) > 60:
                print('         |', escapado[60:])
    elif modo == 'generate':
        comentarios = ['Gostei do livro 002.', 'Boa feira! ' + ARMADO]
        for nome, escapar in (('comentarios-cru.html', False), ('comentarios-escapado.html', True)):
            corpo = '\n'.join(pagina(c, escapar) for c in comentarios)
            (BASE / nome).write_text(MOLDE.format(comentarios=corpo), encoding='utf-8')
            print(f'gravado | {nome} | abra no navegador e leia a última linha da página')
    elif modo == 'file':
        for nome in ('aviso.txt', '../projeto/config.py', '../../../etc/passwd'):
            colado = ler_colado(nome)
            fora = not colado.is_relative_to((BASE / 'documentos').resolve())
            print(f'pedido {nome!r}')
            print(f'    colado    | abriria {"algo FORA da pasta pública" if fora else "documentos/" + colado.name}')
            conferido = ler_conferido(nome)
            print(f'    conferido | {"documentos/" + conferido.name if conferido else "recusado"}')
    elif modo == 'address':
        pedidos = ['https://capas.feira.example/002.png', 'http://capas.feira.example/002.png',
                   'https://127.0.0.1/admin', 'https://169.254.169.254/latest/meta-data/',
                   'https://interno.feira.example/caixa', 'file:///etc/passwd']
        for endereco in pedidos:
            print(f'{endereco} | {pode_buscar(endereco)}')
    elif modo == 'session':
        print('identificadores em sequência |', ' '.join(str(1041 + i) for i in range(4)),
              '| o próximo é 1045')
        ficha_forte = secrets.token_urlsafe(32)
        print(f'sorteado com secrets | {len(ficha_forte)} caracteres | 256 bits | '
              f'valores possíveis {2 ** 256:.2e}')
        outra = secrets.token_urlsafe(32)
        print('duas fichas sorteadas são iguais? |', ficha_forte == outra)
    elif modo == 'request':
        chave = b'chave que so o servidor conhece'
        sessao = 'sessao-da-ana'
        certa = ficha(chave, sessao)
        casos = [('formulário da própria loja', certa),
                 ('página de outro site, sem ficha', None),
                 ('página de outro site, ficha chutada', '0' * 16)]
        for origem, recebida in casos:
            print(f'{origem} | aceito: {aceitar(chave, sessao, recebida)}')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
