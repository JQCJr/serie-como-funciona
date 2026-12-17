"""Registros de acesso: achar um ataque de adivinhação no meio do uso normal.

Uso: python3 acesso.py resumo | alerta | limite | codigo
"""

import hashlib
import hmac
import random
import sys
from collections import Counter, defaultdict

SEMENTE = 2026
PESSOAS = ['ana', 'bruno', 'carla', 'davi', 'elisa', 'fabio', 'gina', 'hugo', 'iris', 'joao']


def gerar():
    """Um dia de registros fictícios: uso normal e dois ataques escondidos nele.

    Cada registro é (minuto do dia, endereço, usuário, resultado).
    """
    sorteio = random.Random(SEMENTE)
    linhas = []
    for _ in range(400):                      # uso normal, das 8h às 20h
        minuto = sorteio.randrange(8 * 60, 20 * 60)
        pessoa = sorteio.choice(PESSOAS)
        casa = f'10.0.0.{10 + PESSOAS.index(pessoa)}'
        resultado = 'falha' if sorteio.random() < 0.06 else 'ok'
        linhas.append((minuto, casa, pessoa, resultado))
    for n in range(120):                      # muitas senhas contra uma conta
        linhas.append((3 * 60 + 10 + n // 12, '203.0.113.7', 'admin', 'falha'))
    alvos = PESSOAS + [f'conta{n:02d}' for n in range(30)]
    for n, alvo in enumerate(alvos):          # uma senha contra muitas contas
        resultado = 'ok' if alvo == 'elisa' else 'falha'
        linhas.append((14 * 60 + n * 3, '198.51.100.23', alvo, resultado))
    return sorted(linhas)


def codigo_do_momento(segredo, segundos, digitos=6, passo=30):
    """O código de um aplicativo autenticador: HMAC do número da janela de 30 segundos."""
    janela = segundos // passo
    selo = hmac.new(segredo, janela.to_bytes(8, 'big'), hashlib.sha1).digest()
    inicio = selo[-1] & 0x0F
    numero = int.from_bytes(selo[inicio:inicio + 4], 'big') & 0x7FFFFFFF
    return str(numero % 10 ** digitos).zfill(digitos)


def hora(minuto):
    return f'{minuto // 60:02d}:{minuto % 60:02d}'


def alertas(linhas, falhas=5, janela=5, contas=10):
    """Duas regras: muitas falhas em poucos minutos, ou falhas em muitas contas."""
    por_ip = defaultdict(list)
    for minuto, ip, usuario, resultado in linhas:
        if resultado == 'falha':
            por_ip[ip].append((minuto, usuario))
    avisos = []
    for ip, eventos in sorted(por_ip.items()):
        minutos = [m for m, _ in eventos]
        rajada = next(
            (minutos[i + falhas - 1] for i in range(len(minutos) - falhas + 1)
             if minutos[i + falhas - 1] - minutos[i] < janela), None)
        vistas, espalhada = set(), None
        for minuto, usuario in eventos:
            vistas.add(usuario)
            if len(vistas) == contas and espalhada is None:
                espalhada = minuto
        if rajada is not None:
            avisos.append((ip, f'{falhas} falhas em menos de {janela} min', hora(rajada)))
        if espalhada is not None:
            avisos.append((ip, f'falhas em {contas} contas diferentes', hora(espalhada)))
    return avisos


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'summary'
    linhas = gerar()
    if modo == 'summary':
        falhas = [l for l in linhas if l[3] == 'falha']
        print(f'registros | {len(linhas)} | falhas | {len(falhas)}')
        print('amostra:')
        for minuto, ip, usuario, resultado in linhas[130:134]:
            print(f'  {hora(minuto)} | {ip} | {usuario} | {resultado}')
        print('falhas por endereço, os cinco maiores:')
        for ip, n in Counter(l[1] for l in falhas).most_common(5):
            print(f'  {ip} | {n}')
    elif modo == 'alerts':
        for ip, regra, quando in alertas(linhas):
            print(f'{ip} | {regra} | às {quando}')
        entrou = [l for l in linhas if l[1] == '198.51.100.23' and l[3] == 'ok']
        for minuto, ip, usuario, _ in entrou:
            print(f'entrada com sucesso vinda de {ip} | conta {usuario} | às {hora(minuto)}')
    elif modo == 'limit':
        lista = 178
        print('defesa | tentativas permitidas | tempo para testar 178 senhas em uma conta')
        print(f'nenhuma | 10 por segundo | {lista / 10:.0f} segundos')
        print(f'1 por segundo | 60 por minuto | {lista / 60:.1f} minutos')
        print(f'bloqueio de 15 min a cada 5 falhas | 5 a cada 15 min | '
              f'{(lista / 5 - 1) * 15 / 60:.1f} horas')
        print('segundo fator | a senha certa não basta | não se aplica')
    elif modo == 'code':
        segredo = b'12345678901234567890'
        print('segundo | janela | código')
        for segundos in (0, 29, 30, 59, 60, 1111111109):
            print(f'{segundos} | {segundos // 30} | {codigo_do_momento(segredo, segundos)}')
        print('vetor de teste da especificação, 8 dígitos no segundo 59 |',
              codigo_do_momento(segredo, 59, digitos=8))
        outro = b'segredo de outra conta'
        print('outro segredo, mesmo segundo 59 |', codigo_do_momento(outro, 59))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
