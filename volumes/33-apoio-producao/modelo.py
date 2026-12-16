"""O modelo que vai para produção: o MiniLM fixado e uma layer que separa os temas da feira.

Uso: python3 modelo.py train | card | predict "texto"
O treino é a sonda linear do volume 29. O resultado fica na pasta modelo-feira.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import torch
from torch import nn

import comum
from embed import Vetores

AQUI = Path(__file__).resolve().parent
PASTA = AQUI / 'modelo-feira'


def ler_mensagens():
    linhas = (AQUI / 'mensagens.tsv').read_text(encoding='utf-8').splitlines()[1:]
    dados = {'treino': [], 'teste': []}
    for linha in linhas:
        conjunto, tema, texto = linha.split('\t')
        dados[conjunto].append((texto, tema))
    return dados, sorted({t for _, t in dados['treino']})


def resumo(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def treinar(versao='1', semente=7, passos=300, pasta=PASTA, extra=()):
    from safetensors.torch import save_file
    dados, temas = ler_mensagens()
    if extra:                                              # (texto, tema) a mais, no treino
        dados['treino'] = dados['treino'] + list(extra)
        temas = sorted({t for _, t in dados['treino']})
    v = Vetores()
    x = v([t for t, _ in dados['treino']])
    y = torch.tensor([temas.index(c) for _, c in dados['treino']])
    torch.manual_seed(semente)
    cabeca = nn.Linear(384, len(temas))
    otimizador = torch.optim.Adam(cabeca.parameters(), lr=0.01)
    for _ in range(passos):
        otimizador.zero_grad()
        nn.functional.cross_entropy(cabeca(x), y).backward()
        otimizador.step()
    with torch.no_grad():
        previstos = cabeca(v([t for t, _ in dados['teste']])).argmax(dim=1).tolist()
    acerto = sum(temas[p] == c for p, (_, c) in zip(previstos, dados['teste'])) / len(previstos)
    pasta.mkdir(exist_ok=True)
    arquivo = pasta / 'cabeca.safetensors'
    save_file({'weight': cabeca.weight.detach().contiguous(),
               'bias': cabeca.bias.detach().contiguous()}, arquivo)
    ficha = {'nome': 'temas-da-feira', 'versao': versao,
             'base': {'modelo': comum.VETOR[0], 'commit': comum.VETOR[1]},
             'cabeca': {'arquivo': arquivo.name, 'sha256': resumo(arquivo)},
             'temas': temas, 'treino': len(dados['treino']), 'teste': len(dados['teste']),
             'acerto_no_teste': round(acerto, 4), 'semente': semente, 'passos': passos}
    texto = json.dumps(ficha, ensure_ascii=False, indent=2) + '\n'
    (pasta / 'ficha.json').write_text(texto, encoding='utf-8')
    return ficha


class Modelo:
    """Carrega a ficha, confere o arquivo da layer pelo resumo e classifica textos."""

    def __init__(self, pasta=PASTA, dispositivo='cpu'):
        from safetensors.torch import load_file
        self.ficha = json.loads((pasta / 'ficha.json').read_text(encoding='utf-8'))
        arquivo = pasta / self.ficha['cabeca']['arquivo']
        if resumo(arquivo) != self.ficha['cabeca']['sha256']:
            raise ValueError(f'{arquivo.name} não confere com a ficha')
        pesos = load_file(arquivo)
        self.temas = self.ficha['temas']
        self.cabeca = nn.Linear(384, len(self.temas))
        self.cabeca.load_state_dict(pesos)
        self.vetores = Vetores(dispositivo)

    def classificar(self, textos):
        """Uma lista de (tema, confiança) na ordem dos textos."""
        with torch.no_grad():
            p = torch.softmax(self.cabeca(self.vetores(textos)), dim=1)
        conf, k = p.max(dim=1)
        return [(self.temas[i], round(c, 4)) for i, c in zip(k.tolist(), conf.tolist())]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('train', 'card', 'predict'))
    cli.add_argument('texto', nargs='?')
    opt = cli.parse_args()
    if opt.modo == 'train':
        ficha = treinar()
        acerto = ficha['acerto_no_teste']
        print(f"modelo-feira gravado | versão {ficha['versao']} | acerto no teste {acerto:.1%}")
        print('arquivos:', ', '.join(sorted(f.name for f in PASTA.iterdir())))
    elif opt.modo == 'card':
        print((PASTA / 'ficha.json').read_text(encoding='utf-8'), end='')
    else:
        if not opt.texto:
            sys.exit('Passe o texto entre aspas.')
        tema, conf = Modelo().classificar([opt.texto])[0]
        print(f'{opt.texto} -> {tema} (confiança {conf:.2f})')


if __name__ == '__main__':
    main()
