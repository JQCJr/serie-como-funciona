"""Cifra simétrica: a mesma chave fecha e abre. Versões de estudo, não de uso.

Uso: python3 cifra.py cesar | fluxo | reuso | alterar | autenticar
"""

import hashlib
import hmac
import sys

ALFABETO = 'abcdefghijklmnopqrstuvwxyz'


def cesar(texto, chave):
    """Desloca cada letra sem acento pela chave; o resto fica como está."""
    saida = ''
    for letra in texto:
        if letra in ALFABETO:
            saida += ALFABETO[(ALFABETO.index(letra) + chave) % 26]
        else:
            saida += letra
    return saida


def fluxo_de_chave(chave, nonce, tamanho):
    """Bytes que parecem sorteados, tirados de SHA-256(chave, nonce, contador)."""
    blocos = b''
    contador = 0
    while len(blocos) < tamanho:
        blocos += hashlib.sha256(chave + nonce + contador.to_bytes(8, 'big')).digest()
        contador += 1
    return blocos[:tamanho]


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def cifrar(chave, nonce, dados):
    """Cifrar e decifrar são a mesma operação: XOR com o fluxo de chave."""
    return xor(dados, fluxo_de_chave(chave, nonce, len(dados)))


def selo(chave, nonce, cifrado):
    """HMAC-SHA-256 do nonce e do texto cifrado, com uma chave própria."""
    return hmac.new(chave, nonce + cifrado, hashlib.sha256).hexdigest()


def legivel(dados):
    return ''.join(chr(b) if 32 <= b < 127 else '·' for b in dados)


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'caesar'
    chave = b'chave de estudo da feira'
    if modo == 'caesar':
        claro = 'o livro raro esta na caixa azul'
        cifrado = cesar(claro, 7)
        print('claro   |', claro)
        print('chave 7 |', cifrado)
        print('quem não tem a chave tenta as 25:')
        for k in range(1, 26):
            tentativa = cesar(cifrado, -k)
            marca = '  <- faz sentido' if tentativa == claro else ''
            if k <= 3 or marca or k == 25:
                print(f'  {k:2d} | {tentativa}{marca}')
    elif modo == 'stream':
        claro = 'Reserva 014 confirmada para Ana.'.encode('utf-8')
        nonce = b'mensagem-0001'
        cifrado = cifrar(chave, nonce, claro)
        print('claro          |', claro.decode('utf-8'))
        print('cifrado, hex   |', cifrado.hex())
        print('chave certa    |', cifrar(chave, nonce, cifrado).decode('utf-8'))
        print('chave errada   |', legivel(cifrar(b'chave de estudo da feirA', nonce, cifrado)))
        print('chaves possíveis com 256 bits |', f'{2 ** 256:.3e}')
    elif modo == 'reuse':
        nonce = b'mensagem-0001'
        m1 = b'Senha do cofre: 4417. Nao repasse.'
        m2 = b'Reuniao de sexta: sala 2, as 10h. '
        c1, c2 = cifrar(chave, nonce, m1), cifrar(chave, nonce, m2)
        print('c1 XOR c2 == m1 XOR m2 |', xor(c1, c2) == xor(m1, m2))
        print('quem conhece m2 recupera |', xor(xor(c1, c2), m2).decode())
        c3 = cifrar(chave, b'mensagem-0002', m1)
        print('com outro nonce, o truque dá |', legivel(xor(xor(c3, c2), m2)))
    elif modo == 'tamper':
        nonce = b'mensagem-0007'
        claro = b'Pagar 020 reais a Bruno.'
        cifrado = cifrar(chave, nonce, claro)
        # Quem intercepta não tem a chave, mas adivinha o formato da mensagem.
        troca = xor(b'020', b'920')
        forjado = cifrado[:6] + xor(cifrado[6:9], troca) + cifrado[9:]
        print('enviado  |', claro.decode())
        print('recebido |', cifrar(chave, nonce, forjado).decode())
        print('bytes alterados no caminho |', sum(a != b for a, b in zip(cifrado, forjado)))
    elif modo == 'authenticate':
        nonce = b'mensagem-0007'
        chave_selo = b'outra chave, so para o selo'
        claro = b'Pagar 020 reais a Bruno.'
        cifrado = cifrar(chave, nonce, claro)
        marca = selo(chave_selo, nonce, cifrado)
        forjado = cifrado[:6] + xor(cifrado[6:9], xor(b'020', b'920')) + cifrado[9:]
        print('selo enviado |', marca[:32] + '…')
        for nome, recebido in (('intacta', cifrado), ('alterada', forjado)):
            confere = hmac.compare_digest(selo(chave_selo, nonce, recebido), marca)
            acao = cifrar(chave, nonce, recebido).decode() if confere else 'descartada sem abrir'
            print(f'mensagem {nome} | selo confere: {confere} | {acao}')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
