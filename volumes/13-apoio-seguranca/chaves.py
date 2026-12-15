"""Chave pública com números pequenos: troca de chave, cifra e assinatura.

Uso: python3 chaves.py troca | rsa | cru | assinar | fatorar | cadeia | desafio
"""

import hashlib
import sys


def troca(p, g, segredo_a, segredo_b):
    """Diffie-Hellman: cada lado publica g^segredo mod p e chega ao mesmo número."""
    publico_a = pow(g, segredo_a, p)
    publico_b = pow(g, segredo_b, p)
    return publico_a, publico_b, pow(publico_b, segredo_a, p), pow(publico_a, segredo_b, p)


def gerar_rsa(p, q, e):
    """De dois primos, o módulo n, o expoente público e e o privado d."""
    n = p * q
    d = pow(e, -1, (p - 1) * (q - 1))
    return n, e, d


def resumo_numero(texto, n):
    """O SHA-256 do texto, reduzido para caber abaixo de n."""
    return int(hashlib.sha256(texto.encode('utf-8')).hexdigest(), 16) % n


def assinar(texto, d, n):
    return pow(resumo_numero(texto, n), d, n)


def verificar(texto, assinatura, e, n):
    return pow(assinatura, e, n) == resumo_numero(texto, n)


def certificado(nome, chave_publica, validade, emissor, chave_privada_do_emissor):
    """Um certificado de estudo: nome, chave pública, prazo, emissor e assinatura do emissor."""
    cert = {'nome': nome, 'chave': chave_publica, 'validade': validade, 'emissor': emissor}
    d, n = chave_privada_do_emissor
    cert['assinatura'] = assinar(texto_do(cert), d, n)
    return cert


def texto_do(cert):
    n, e = cert['chave']
    inicio, fim = cert['validade']
    return f"{cert['nome']}|{n}|{e}|{inicio}-{fim}|{cert['emissor']}"


def conferir_cadeia(cadeia, nome_pedido, ano, raizes):
    """Confere nome, prazo e assinaturas, do site até uma raiz instalada."""
    if cadeia[0]['nome'] != nome_pedido:
        return 'recusado: o certificado é de outro nome'
    for cert, emissor in zip(cadeia, cadeia[1:] + [None]):
        inicio, fim = cert['validade']
        if not inicio <= ano <= fim:
            return f"recusado: {cert['nome']} fora do prazo"
        chave = emissor['chave'] if emissor else raizes.get(cert['emissor'])
        if chave is None:
            return f"recusado: emissor desconhecido ({cert['emissor']})"
        n, e = chave
        if not verificar(texto_do(cert), cert['assinatura'], e, n):
            return f"recusado: assinatura inválida em {cert['nome']}"
    return 'aceito'


def montar_cadeia():
    """Três pares de chaves de estudo e os três certificados que os ligam."""
    pares = {}
    for quem, (p, q) in (('raiz', (1000003, 1000033)), ('intermediaria', (1000037, 1000039)),
                         ('site', (1000081, 1000099))):
        n, e, d = gerar_rsa(p, q, 65537)
        pares[quem] = {'publica': (n, e), 'privada': (d, n)}
    raiz = certificado('Raiz de Estudo', pares['raiz']['publica'], (2020, 2040),
                       'Raiz de Estudo', pares['raiz']['privada'])
    meio = certificado('Autoridade da Feira', pares['intermediaria']['publica'], (2024, 2030),
                       'Raiz de Estudo', pares['raiz']['privada'])
    site = certificado('feira.example', pares['site']['publica'], (2026, 2027),
                       'Autoridade da Feira', pares['intermediaria']['privada'])
    return pares, [site, meio], {'Raiz de Estudo': raiz['chave']}


def responder_desafio(chaves_do_aparelho, origem, desafio):
    """O aparelho só tem chave para a origem em que foi cadastrado, e assina origem e desafio."""
    if origem not in chaves_do_aparelho:
        return None
    d, n = chaves_do_aparelho[origem]
    return assinar(f'{origem}|{desafio}', d, n)


def fatorar(n):
    """Divisões sucessivas. Devolve um fator e quantas divisões foram tentadas."""
    tentativas = 1
    if n % 2 == 0:
        return 2, tentativas
    d = 3
    while d * d <= n:
        tentativas += 1
        if n % d == 0:
            return d, tentativas
        d += 2
    return n, tentativas


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'exchange'
    if modo == 'exchange':
        p, g = 23, 5
        a, b, ka, kb = troca(p, g, 6, 15)
        print(f'público: p = {p}, g = {g}')
        print(f'Ana sorteia 6 e publica {g}^6 mod {p} = {a}')
        print(f'Bruno sorteia 15 e publica {g}^15 mod {p} = {b}')
        print(f'Ana calcula {b}^6 mod {p} = {ka}')
        print(f'Bruno calcula {a}^15 mod {p} = {kb}')
        quem = [x for x in range(1, p) if pow(g, x, p) == a]
        print(f'quem escuta vê {a} e {b}; com p = 23, testa 22 expoentes e acha {quem}')
        p = 2 ** 127 - 1
        a, b, ka, kb = troca(p, 3, 0x5EC0DE5EC0DE5EC0DE5EC0DE, 0xFE12A0FE12A0FE12A0FE12A0)
        print(f'com p = 2^127 - 1 | os dois chegam ao mesmo número: {ka == kb} | '
              f'expoentes a testar: {p - 1:.2e}')
    elif modo == 'rsa':
        n, e, d = gerar_rsa(61, 53, 17)
        print(f'primos 61 e 53 | n = {n} | chave pública (n, e = {e}) | chave privada d = {d}')
        m = 65
        c = pow(m, e, n)
        print(f'cifrar 65 com a pública | 65^{e} mod {n} = {c}')
        print(f'decifrar com a privada | {c}^{d} mod {n} = {pow(c, d, n)}')
        fator, tentativas = fatorar(n)
        print(f'quem fatora n acha {fator} em {tentativas} divisões e refaz d = '
              f'{pow(e, -1, (fator - 1) * (n // fator - 1))}')
    elif modo == 'raw':
        n, e, d = gerar_rsa(61, 53, 17)
        print('a mesma mensagem, cifrada três vezes |', pow(65, e, n), pow(65, e, n), pow(65, e, n))
        print('quem vê 2790 passar duas vezes sabe que a mensagem se repetiu')
        s1, s2 = pow(6, d, n), pow(7, d, n)
        print(f'assinatura de 6 | {s1} | assinatura de 7 | {s2}')
        forjada = s1 * s2 % n
        print(f'produto das duas, mod n | {forjada} | assinatura verdadeira de 42 | {pow(42, d, n)}')
        print('quem tem duas assinaturas fabrica uma terceira, sem a chave privada |',
              pow(forjada, e, n) == 42)
    elif modo == 'sign':
        n, e, d = gerar_rsa(1000003, 1000033, 65537)
        texto = 'A multa por dia de atraso é de 2 reais.'
        s = assinar(texto, d, n)
        print(f'n = {n} | e = {e}')
        print(f'resumo do texto, reduzido | {resumo_numero(texto, n)}')
        print(f'assinatura, com a chave privada | {s}')
        print(f'verificação, com a chave pública | {verificar(texto, s, e, n)}')
        outro = texto.replace('2 reais', '3 reais')
        print(f'mesmo selo em texto alterado | {verificar(outro, s, e, n)}')
        print(f'selo alterado em um dígito | {verificar(texto, s + 1, e, n)}')
    elif modo == 'factor':
        print('n | algarismos | fator achado | divisões tentadas')
        pares = [(101, 103), (1009, 1013), (10007, 10009), (100003, 100019),
                 (1000003, 1000033), (10000019, 10000079)]
        for p, q in pares:
            n = p * q
            fator, tentativas = fatorar(n)
            print(f'{n} | {len(str(n))} | {fator} | {tentativas}')
        print(f'um módulo de 2048 bits tem {len(str(2 ** 2048))} algarismos')
    elif modo == 'chain':
        pares, cadeia, raizes = montar_cadeia()
        for cert in cadeia:
            print(f"{cert['nome']} | válido de {cert['validade'][0]} a {cert['validade'][1]} | "
                  f"emitido por {cert['emissor']}")
        print('raiz instalada | ' + ' '.join(raizes))
        print('feira.example em 2026 |', conferir_cadeia(cadeia, 'feira.example', 2026, raizes))
        print('feira.example em 2029 |', conferir_cadeia(cadeia, 'feira.example', 2029, raizes))
        print('outro.example em 2026 |', conferir_cadeia(cadeia, 'outro.example', 2026, raizes))
        trocado = dict(cadeia[0], chave=pares['raiz']['publica'])
        print('chave trocada no certificado |',
              conferir_cadeia([trocado, cadeia[1]], 'feira.example', 2026, raizes))
        n, e, d = gerar_rsa(1000117, 1000121, 65537)
        falso = certificado('feira.example', (n, e), (2026, 2027), 'Raiz Caseira', (d, n))
        print('certificado feito em casa |', conferir_cadeia([falso], 'feira.example', 2026, raizes))
    elif modo == 'challenge':
        n, e, d = gerar_rsa(1000081, 1000099, 65537)
        aparelho = {'feira.example': (d, n)}        # a chave privada nunca sai do aparelho
        servidor = {'ana': (n, e)}                  # o servidor guarda só a pública
        desafio = 482913
        resposta = responder_desafio(aparelho, 'feira.example', desafio)
        n_pub, e_pub = servidor['ana']
        print('no site verdadeiro | aparelho assina | servidor aceita:',
              verificar(f'feira.example|{desafio}', resposta, e_pub, n_pub))
        print('na página falsa | aparelho responde:',
              responder_desafio(aparelho, 'feira-promocao.example', desafio))
        print('resposta antiga, desafio novo | servidor aceita:',
              verificar(f'feira.example|{desafio + 1}', resposta, e_pub, n_pub))
        print('o que o servidor guarda | só a chave pública: um vazamento não entrega credencial')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
