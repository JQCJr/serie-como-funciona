"""Como guardar senhas, e o que um vazamento da tabela entrega a quem a obtém.

Uso: python3 senhas.py guardar | iguais | ataque | forca | tempo | memoria | vazadas
"""

import hashlib
import hmac
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
ITERACOES = 20000

# Cadastro fictício. Em um sistema real, esta coluna de senhas não existiria.
CADASTRO = [
    ('ana', '123456'),
    ('bruno', 'feira2026'),
    ('carla', 'Livros123'),
    ('davi', 'senha'),
    ('elisa', '123456'),
    ('fabio', 'cafe2026'),
    ('gina', 'tr0ca-de-L1vros!'),
    ('hugo', 'qwerty'),
    ('iris', 'Estrela2026'),
    ('joao', 'vx9#Lq2!mZ7p'),
    ('lia', 'biblioteca'),
    ('mario', 'cavalo bateria grampo correto'),
]


def sal_de(usuario):
    """Sal fixo por usuário, para a saída se repetir. Um sistema real sorteia com secrets."""
    return hashlib.sha256(('sal:' + usuario).encode()).digest()[:8]


def simples(senha, sal=b''):
    return hashlib.sha256(senha.encode('utf-8')).hexdigest()


def com_sal(senha, sal):
    return hashlib.sha256(sal + senha.encode('utf-8')).hexdigest()


def lenta(senha, sal):
    return hashlib.pbkdf2_hmac('sha256', senha.encode('utf-8'), sal, ITERACOES).hex()


ESQUEMAS = {'sha256': simples, 'sha256 com sal': com_sal, 'pbkdf2': lenta}


def conferir(senha, sal, guardado, esquema):
    """Refaz a conta com a senha digitada e compara em tempo constante."""
    return hmac.compare_digest(ESQUEMAS[esquema](senha, sal), guardado)


def comparar_apressado(a, b):
    """Para no primeiro caractere diferente. Devolve o resultado e quantos comparou."""
    passos = 0
    for x, y in zip(a, b):
        passos += 1
        if x != y:
            return False, passos
    return len(a) == len(b), passos


def comparar_constante(a, b):
    """Olha todos os caracteres, acertando ou não."""
    diferenca = len(a) ^ len(b)
    for x, y in zip(a, b):
        diferenca |= ord(x) ^ ord(y)
    return diferenca == 0, max(len(a), len(b))


def descobrir(codigo, comparar):
    """Adivinha um código posição a posição, usando só quantos caracteres foram comparados."""
    achado, tentativas = '', 0
    for posicao in range(len(codigo)):
        melhor, mais_passos = '0', -1
        for digito in '0123456789':
            chute = (achado + digito).ljust(len(codigo), '0')
            tentativas += 1
            certo, passos = comparar(chute, codigo)
            if certo:
                return chute, tentativas
            if passos > mais_passos:
                melhor, mais_passos = digito, passos
        achado += melhor
    return achado, tentativas


def com_memoria(senha, sal, n=2 ** 14):
    """scrypt: além de repetir, obriga cada tentativa a ocupar memória."""
    return hashlib.scrypt(senha.encode('utf-8'), salt=sal, n=n, r=8, p=1, dklen=32).hex()


def faixa(prefixo):
    """O lado do serviço: devolve os finais dos resumos vazados que começam pelo prefixo."""
    finais = []
    for senha in candidatas():
        r = hashlib.sha1(senha.encode('utf-8')).hexdigest().upper()
        if r.startswith(prefixo):
            finais.append(r[5:])
    return sorted(finais)


def consta_em_vazamento(senha):
    """O lado de quem pergunta: envia 5 caracteres do resumo e compara o resto em casa."""
    r = hashlib.sha1(senha.encode('utf-8')).hexdigest().upper()
    recebidos = faixa(r[:5])
    return r[:5], len(recebidos), r[5:] in recebidos


def candidatas():
    """Lista de tentativas: palavras comuns e as variações que as pessoas fazem."""
    palavras = (BASE / 'comuns.txt').read_text(encoding='utf-8').split()
    lista = []
    for p in palavras:
        for forma in (p, p.capitalize()):
            for sufixo in ('', '123', '2026', '!'):
                lista.append(forma + sufixo)
    return list(dict.fromkeys(lista))


def atacar(esquema):
    """Tenta a lista contra a tabela vazada. Devolve as senhas achadas e o custo."""
    funcao = ESQUEMAS[esquema]
    tabela = [(u, sal_de(u), funcao(s, sal_de(u))) for u, s in CADASTRO]
    lista = candidatas()
    achadas, contas = {}, 0
    if esquema == 'sha256':
        # Sem sal, cada tentativa é calculada uma vez e vale para a tabela inteira.
        pronto = {}
        for c in lista:
            pronto[funcao(c)] = c
            contas += 1
        for usuario, _, guardado in tabela:
            if guardado in pronto:
                achadas[usuario] = pronto[guardado]
    else:
        for usuario, sal, guardado in tabela:
            for c in lista:
                contas += 1
                if funcao(c, sal) == guardado:
                    achadas[usuario] = c
                    break
    return achadas, contas, len(lista)


def bits(alfabeto, comprimento):
    return comprimento * math.log2(alfabeto)


def duracao(segundos):
    for nome, tamanho in (('anos', 31557600), ('dias', 86400), ('horas', 3600), ('minutos', 60)):
        if segundos >= tamanho:
            valor = segundos / tamanho
            return f'{valor:.3g} {nome}' if valor < 1e6 else f'{valor:.1e} {nome}'
    return f'{segundos:.3g} segundos'


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'store'
    if modo == 'store':
        usuario, senha = CADASTRO[1]
        sal = sal_de(usuario)
        print(f'usuário {usuario} | senha {senha} | sal {sal.hex()}')
        print(f'texto puro     | {senha}')
        print(f'sha256         | {simples(senha)}')
        print(f'sha256 com sal | {com_sal(senha, sal)}')
        print(f'pbkdf2, {ITERACOES} | {lenta(senha, sal)}')
        guardado = lenta(senha, sal)
        print(f'conferir feira2026 | {conferir("feira2026", sal, guardado, "pbkdf2")}')
        print(f'conferir feira2025 | {conferir("feira2025", sal, guardado, "pbkdf2")}')
    elif modo == 'same':
        for usuario in ('ana', 'elisa'):
            senha = dict(CADASTRO)[usuario]
            sal = sal_de(usuario)
            print(f'{usuario:5} | sha256 {simples(senha)[:16]}… | '
                  f'sal {sal.hex()} | com sal {com_sal(senha, sal)[:16]}…')
    elif modo == 'attack':
        print(f'esquema | tentativas na lista | contas feitas | senhas achadas em {len(CADASTRO)}')
        for esquema in ESQUEMAS:
            achadas, contas, n = atacar(esquema)
            unidade = contas * (ITERACOES if esquema == 'pbkdf2' else 1)
            print(f'{esquema} | {n} | {contas} | {len(achadas)} | '
                  f'{unidade} resumos calculados')
        achadas, _, _ = atacar('sha256 com sal')
        pares = [f'{u}:{s}' for u, s in achadas.items()]
        print('achadas | ' + ' '.join(pares[:5]))
        print('        | ' + ' '.join(pares[5:]))
        print('resistiram | ' + ' '.join(u for u, _ in CADASTRO if u not in achadas))
    elif modo == 'strength':
        ritmo = 1e10
        print('senha | símbolos possíveis | comprimento | bits | tempo médio a 10 bilhões por segundo')
        casos = [
            ('6 algarismos', 10, 6),
            ('8 letras minúsculas', 26, 8),
            ('8 símbolos do teclado', 94, 8),
            ('12 símbolos do teclado', 94, 12),
            ('16 símbolos do teclado', 94, 16),
            ('4 palavras de uma lista de 7776', 7776, 4),
            ('6 palavras de uma lista de 7776', 7776, 6),
        ]
        for nome, alfabeto, n in casos:
            b = bits(alfabeto, n)
            print(f'{nome} | {alfabeto} | {n} | {b:.1f} | {duracao(2 ** b / 2 / ritmo)}')
    elif modo == 'memory':
        usuario, senha = CADASTRO[1]
        sal = sal_de(usuario)
        print(f'scrypt, n = 2^14, r = 8 | {com_memoria(senha, sal)}')
        print('função | repetições ou n | memória por tentativa')
        print(f'pbkdf2 | {ITERACOES} | algumas centenas de bytes')
        for expoente in (14, 17):
            print(f'scrypt | 2^{expoente} | {128 * 2 ** expoente * 8 // 2 ** 20} MiB')
        print('mil tentativas ao mesmo tempo, com n = 2^17 |',
              f'{1000 * 128 * 2 ** 17 * 8 // 2 ** 30} GiB')
    elif modo == 'leaked':
        print('senha testada | prefixo enviado | finais recebidos | consta')
        for senha in ('Estrela2026', 'feira2026', 'vx9#Lq2!mZ7p'):
            prefixo, quantos, consta = consta_em_vazamento(senha)
            print(f'{senha} | {prefixo} | {quantos} | {consta}')
        print('o serviço nunca recebe a senha nem o resumo inteiro: só 5 de 40 caracteres')
    elif modo == 'timing':
        codigo = '482913'
        for chute in ('000000', '400000', '482000', '482913'):
            _, passos = comparar_apressado(chute, codigo)
            print(f'chute {chute} | comparação apressada olhou {passos} caracteres')
        for nome, funcao in (('apressada', comparar_apressado), ('constante', comparar_constante)):
            achado, tentativas = descobrir(codigo, funcao)
            print(f'comparação {nome} | código reconstruído {achado} | {tentativas} tentativas | '
                  f'acertou: {achado == codigo}')
        print('sem a pista, o caminho é testar os códigos um a um | até 1000000 tentativas')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
