"""Implantar uma versão do serviço: construir, conferir, subir, canário, promover ou reverter.

Uso: python3 implantar.py demo                    (as quatro implantações do volume, numa cópia)
     python3 implantar.py deploy modelo-feira-v2  (implanta de verdade, nesta pasta)
     python3 implantar.py history                 (o registro das implantações)
     python3 implantar.py rollback                (volta à versão anterior)
     python3 implantar.py pairs                   (as duas versões nos mesmos pedidos da semana 7)
Tudo fica na pasta implantacoes: os pacotes, o registro e qual versão está no ar.
"""
import argparse
import datetime
import json
import math
import shutil
import tempfile
import threading
import zipfile
from pathlib import Path

import monitor
from empacotar import montar
from modelo import Modelo, ler_mensagens, resumo
from servir import criar, pedir

AQUI = Path(__file__).resolve().parent
ACERTO_MINIMO = 0.90       # o mesmo do teste de regressão da esteira
SEMANA = 7                 # o tráfego usado no canário


class Implantacoes:
    def __init__(self, pasta, relogio=None):
        self.pasta = Path(pasta)
        (self.pasta / 'pacotes').mkdir(parents=True, exist_ok=True)
        self.relogio = relogio or (lambda: datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))

    def registro(self):
        arq = self.pasta / 'registro.jsonl'
        if not arq.exists():
            return []
        return [json.loads(l) for l in arq.read_text(encoding='utf-8').splitlines()]

    def anotar(self, **linha):
        linha = {'quando': self.relogio(), **linha}
        with open(self.pasta / 'registro.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps(linha, ensure_ascii=False) + '\n')

    def no_ar(self):
        arq = self.pasta / 'no-ar.json'
        return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else None

    def promover(self, versao, pacote):
        (self.pasta / 'no-ar.json').write_text(
            json.dumps({'versao': versao, 'pacote': pacote}, ensure_ascii=False) + '\n', encoding='utf-8')


def conferir(pacote):
    """Extrai o pacote e confere a cabeça do modelo com a ficha. Devolve a pasta ou o erro."""
    pasta = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(pacote) as z:
        z.extractall(pasta)
    modelo = pasta / 'servico-feira' / 'modelo-feira'
    ficha = json.loads((modelo / 'ficha.json').read_text(encoding='utf-8'))
    if resumo(modelo / ficha['cabeca']['arquivo']) != ficha['cabeca']['sha256']:
        return None, 'a cabeça do modelo não confere com a ficha'
    return modelo, ''


def subir(pasta_modelo):
    """Sobe o serviço com o modelo do pacote, numa porta livre, e pede /saude."""
    servidor = criar(Modelo(pasta_modelo))
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{servidor.server_port}'
    return servidor, base, pedir(base + '/saude')


def certo(previsto, tema):
    """Entrega é um tema que nenhuma versão tem: só 'outros' conta como acerto."""
    return previsto == tema or (tema == 'entrega' and previsto == 'outros')


def acerto(base, pares):
    respostas = [pedir(base + '/classificar', {'texto': monitor.limpar(t)})[1] for t, _ in pares]
    return sum(certo(r['tema'], tema) for r, (_, tema) in zip(respostas, pares)), len(pares)


def canario(base_nova, base_atual):
    """1 pedido em 10 da semana vai para a versão nova. Depois, a amostra rotulada nas duas."""
    pedidos, erros, para_nova = monitor.semana(SEMANA), 0, 0
    for i, (texto, _) in enumerate(pedidos):
        base = base_nova if i % 10 == 0 else base_atual
        para_nova += base == base_nova
        erros += pedir(base + '/classificar', {'texto': monitor.limpar(texto)})[0] != 200
    amostra = pedidos[:monitor.AMOSTRA]
    return para_nova, erros, acerto(base_nova, amostra)[0], acerto(base_atual, amostra)[0]


def implantar(imp, pasta_modelo):
    ficha = json.loads((Path(pasta_modelo) / 'ficha.json').read_text(encoding='utf-8'))
    versao = ficha['versao']
    destino = imp.pasta / 'pacotes' / f'servico-feira-v{versao}.zip'
    sha = montar(destino, modelo=pasta_modelo)
    print(f'1 construir | {destino.name} | sha256 {sha[:12]}…')
    pasta, erro = conferir(destino)
    if pasta is None:
        print(f'2 conferir  | FALHOU | {erro}')
        imp.anotar(versao=versao, resultado='recusada', motivo=erro)
        print('   recusada: nada mudou no ar')
        return
    print('2 conferir  | ok | a cabeça confere com a ficha')
    nova, base_nova, (status, saude) = subir(pasta)
    print(f"3 subir     | {'ok' if status == 200 else 'FALHOU'} | /saude responde versão {saude['versao']}")
    teste = ler_mensagens()[0]['teste']
    k, n = acerto(base_nova, teste)
    passou = k / n >= ACERTO_MINIMO
    print(f"4 regressão | {'ok' if passou else 'FALHOU'} | {k} de {n} no teste")
    atual = imp.no_ar()
    if not passou:
        motivo = f'regressão: {k} de {n}'
    elif atual is None:
        motivo = ''
        print('5 canário   | primeira implantação: não há versão no ar para comparar')
    else:
        antiga, base_atual, _ = subir(conferir(imp.pasta / 'pacotes' / atual['pacote'])[0])
        para_nova, erros, a_nova, a_atual = canario(base_nova, base_atual)
        antiga.shutdown()
        print(f'5 canário   | semana {SEMANA}: {para_nova} pedidos para a versão {versao}, '
              f'{erros} erros')
        print(f'             amostra rotulada: versão {versao} {a_nova}/{monitor.AMOSTRA} | '
              f"versão {atual['versao']} {a_atual}/{monitor.AMOSTRA}")
        motivo = '' if erros == 0 and a_nova >= a_atual else 'canário pior que a versão no ar'
    nova.shutdown()
    if motivo:
        imp.anotar(versao=versao, resultado='revertida', motivo=motivo)
        print(f'   revertida: {motivo}')
        return
    imp.promover(versao, destino.name)
    imp.anotar(versao=versao, resultado='no ar', pacote=destino.name, sha256=sha)
    print(f'   versão {versao} no ar')


def voltar(imp):
    """Volta à versão que estava no ar antes da atual, com o pacote guardado."""
    no_ar = [r for r in imp.registro() if r['resultado'] == 'no ar']
    if len(no_ar) < 2:
        print('não há versão anterior')
        return
    anterior = no_ar[-2]
    imp.promover(anterior['versao'], anterior['pacote'])
    imp.anotar(versao=anterior['versao'], resultado='no ar', pacote=anterior['pacote'],
               sha256=anterior['sha256'], motivo='volta à versão anterior')
    print(f"versão {anterior['versao']} de volta ao ar, com o pacote {anterior['pacote']}, "
          'sem construir de novo')


def historico(imp):
    for r in imp.registro():
        extra = r.get('motivo') or r.get('pacote', '')
        print(f"{r['quando']} | versão {r['versao']} | {r['resultado']:9s} | {extra}")
    atual = imp.no_ar()
    print('no ar agora:', f"versão {atual['versao']}" if atual else 'nada')


def demo():
    """As quatro implantações do volume, numa pasta temporária, com um relógio fixo."""
    if not (AQUI / 'modelo-feira-v2').exists():
        raise SystemExit('Falta modelo-feira-v2. Rode antes: python3 versao.py train')
    horas = iter(f'2026-12-{d:02d} 10:00' for d in range(7, 31))
    imp = Implantacoes(Path(tempfile.mkdtemp()) / 'implantacoes', relogio=lambda: next(horas))
    adulterada = Path(tempfile.mkdtemp()) / 'modelo-feira-v2'
    shutil.copytree(AQUI / 'modelo-feira-v2', adulterada)
    cabeca = adulterada / 'cabeca.safetensors'
    dados = bytearray(cabeca.read_bytes())
    dados[-1] ^= 1
    cabeca.write_bytes(bytes(dados))
    passos = [('a versão 1', AQUI / 'modelo-feira'),
              ('a versão 2, com um bit trocado no arquivo da cabeça', adulterada),
              ('a versão 2', AQUI / 'modelo-feira-v2')]
    for titulo, pasta in passos:
        print(f'== implantar {titulo}')
        implantar(imp, pasta)
    print('== voltar à versão anterior')
    voltar(imp)
    print('== registro')
    historico(imp)


def pares():
    """A pergunta do canário: se a versão 2 atendesse todos os pedidos, acertaria mais?
    As duas versões classificam os mesmos pedidos; o tema certo vem da simulação."""
    if not (AQUI / 'modelo-feira-v2').exists():
        raise SystemExit('Falta modelo-feira-v2. Rode antes: python3 versao.py train')
    pedidos = monitor.semana(SEMANA)
    textos = [monitor.limpar(t) for t, _ in pedidos]
    acertos = {}
    for v, pasta in ((1, 'modelo-feira'), (2, 'modelo-feira-v2')):
        previsto = Modelo(AQUI / pasta).classificar(textos)
        acertos[v] = [certo(p, tema) for (p, _), (_, tema) in zip(previsto, pedidos)]
    print(f'semana {SEMANA} | as duas versões nos mesmos pedidos')
    print('pedidos | versão 1 | versão 2 | só a 2 acerta | só a 1 acerta | p, teste dos sinais')
    for n, nome in ((monitor.AMOSTRA, 'amostra rotulada'), (len(pedidos), 'semana inteira, só na simulação')):
        a1, a2 = acertos[1][:n], acertos[2][:n]
        so2 = sum(y and not x for x, y in zip(a1, a2))
        so1 = sum(x and not y for x, y in zip(a1, a2))
        m = so1 + so2
        # dois lados: a chance de uma divisão tão desigual se as duas versões acertassem igual
        p = min(1.0, 2 * sum(math.comb(m, i) for i in range(min(so1, so2) + 1)) / 2 ** m) if m else 1.0
        print(f'{n}, {nome} | {sum(a1)} | {sum(a2)} | {so2} | {so1} | {p:.3f}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('demo', 'deploy', 'history', 'rollback', 'pairs'))
    cli.add_argument('pasta', nargs='?')
    opt = cli.parse_args()
    if opt.modo == 'demo':
        return demo()
    if opt.modo == 'pairs':
        return pares()
    imp = Implantacoes(AQUI / 'implantacoes')
    if opt.modo == 'deploy':
        implantar(imp, AQUI / opt.pasta)
    elif opt.modo == 'history':
        historico(imp)
    else:
        voltar(imp)


if __name__ == '__main__':
    main()
