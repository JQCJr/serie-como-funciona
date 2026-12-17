"""O Q-learning da parte III no PyTorch, no mesmo mundo e com as mesmas medidas de
qlearning.py learn.

Uso: python3 extras/q_torch.py same   (a tabela como uma layer linear: a mesma conta)
     python3 extras/q_torch.py dqn    (uma rede, memória de experiências e rede alvo)
     python3 extras/q_torch.py seeds  (a rede com cinco outras sementes)
Requer o PyTorch, do volume 23.
"""

import argparse
import copy
import random
import sys
from collections import deque
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import qlearning as QL  # noqa: E402
from mundo import ACOES, SETAS, Mundo, epsilon_gulosa, politica_gulosa  # noqa: E402

EPISODIOS, ALFA, GAMA, EPSILON, SEMENTE = 500, 0.5, 0.9, 0.1, 7
NOMES = list(ACOES)


class Visao:
    """Lê a rede como se fosse a tabela q[(estado, ação)] de qlearning.py."""

    def __init__(self, rede, entrada):
        self.rede, self.entrada = rede, entrada

    def __getitem__(self, chave):
        estado, acao = chave
        with torch.no_grad():
            return self.rede(self.entrada(estado))[NOMES.index(acao)].item()


def relatorio(mundo, q, retornos):
    bloco = EPISODIOS // 5
    for i in range(0, EPISODIOS, bloco):
        print(f'episódios {i + 1:>4} a {i + bloco:>4} | retorno médio '
              f'{QL.media(retornos[i:i + bloco]):+7.2f}')
    mundo.desenhar({s: SETAS[a] for s, a in politica_gulosa(mundo, q).items()})
    casas, chegou = QL.caminho(mundo, q)
    print(f'caminho guloso | {len(casas) - 1} passos | {"chega à meta" if chegou else "não chega"}')
    print(f'maior Q do início | {max(q[(mundo.inicio, a)] for a in ACOES):.2f}')


def same():
    """Entrada one-hot, uma layer linear sem bias e weights em zero: cada weight é uma
    célula da tabela. A perda (alvo - Q)² / 2 tem gradiente -erro; com taxa alfa, o passo
    de SGD é a linha q += alfa * erro."""
    mundo = Mundo()
    pos = {s: n for n, s in enumerate(mundo.estados)}
    um = lambda s: torch.nn.functional.one_hot(  # noqa: E731
        torch.tensor(pos[s]), len(pos)).double()
    rede = torch.nn.Linear(len(pos), len(NOMES), bias=False).double()
    torch.nn.init.zeros_(rede.weight)
    otim = torch.optim.SGD(rede.parameters(), lr=ALFA)
    q, sorteio, retornos = Visao(rede, um), random.Random(SEMENTE), []
    for _ in range(EPISODIOS):
        estado, total = mundo.inicio, 0.0
        acao = epsilon_gulosa(q, estado, EPSILON, sorteio)
        for _ in range(QL.LIMITE):
            destino, recompensa, fim = mundo.agir(estado, acao, sorteio)
            proxima = epsilon_gulosa(q, destino, EPSILON, sorteio)
            with torch.no_grad():
                futuro = 0.0 if fim else rede(um(destino)).max().item()
            alvo = recompensa + GAMA * futuro
            perda = 0.5 * (alvo - rede(um(estado))[NOMES.index(acao)]) ** 2
            otim.zero_grad()
            perda.backward()
            otim.step()
            total += recompensa
            if fim:
                break
            estado, acao = destino, proxima
        retornos.append(total)
    print(f'{EPISODIOS} episódios | a tabela como layer linear: {rede.weight.numel()} weights')
    relatorio(mundo, q, retornos)
    tabela, _ = QL.treinar(mundo, EPISODIOS, ALFA, GAMA, EPSILON, SEMENTE)
    dif = max(abs(q[c] - v) for c, v in tabela.items())
    print(f'maior diferença para a tabela de qlearning.py: {dif:.1e}')


def dqn(semente=SEMENTE, mostrar=True):
    """O estado entra como duas coordenadas, e não como uma casa da tabela: a rede
    precisa generalizar. Memória de 5.000 passos, lotes de 32, Adam e uma cópia da
    rede, atualizada a cada 100 passos, para calcular o alvo."""
    mundo = Mundo()
    torch.manual_seed(semente)
    coord = lambda s: torch.tensor([s[0] / 3, s[1] / 3])  # noqa: E731
    rede = torch.nn.Sequential(torch.nn.Linear(2, 64), torch.nn.ReLU(),
                               torch.nn.Linear(64, 64), torch.nn.ReLU(),
                               torch.nn.Linear(64, len(NOMES)))
    alvo_rede = copy.deepcopy(rede)
    otim = torch.optim.Adam(rede.parameters(), lr=1e-3)
    memoria, sorteio, retornos, passos = deque(maxlen=5000), random.Random(semente), [], 0
    q = Visao(rede, coord)
    for _ in range(EPISODIOS):
        estado, total = mundo.inicio, 0.0
        for _ in range(QL.LIMITE):
            acao = epsilon_gulosa(q, estado, EPSILON, sorteio)
            destino, recompensa, fim = mundo.agir(estado, acao, sorteio)
            memoria.append((coord(estado), NOMES.index(acao), recompensa, coord(destino), fim))
            total += recompensa
            passos += 1
            if len(memoria) >= 100:
                lote = sorteio.sample(memoria, 32)
                s = torch.stack([m[0] for m in lote])
                a = torch.tensor([m[1] for m in lote])
                r = torch.tensor([m[2] for m in lote])
                d = torch.stack([m[3] for m in lote])
                f = torch.tensor([m[4] for m in lote], dtype=torch.float32)
                with torch.no_grad():
                    alvo = r + GAMA * (1 - f) * alvo_rede(d).max(1).values
                atual = rede(s).gather(1, a[:, None]).squeeze(1)
                perda = torch.nn.functional.mse_loss(atual, alvo)
                otim.zero_grad()
                perda.backward()
                otim.step()
            if passos % 100 == 0:
                alvo_rede.load_state_dict(rede.state_dict())
            if fim:
                break
            estado = destino
        retornos.append(total)
    if not mostrar:
        casas, chegou = QL.caminho(mundo, q)
        return (QL.media(retornos[-100:]), len(casas) - 1, chegou,
                max(q[(mundo.inicio, a)] for a in ACOES))
    n = sum(p.numel() for p in rede.parameters())
    print(f'{EPISODIOS} episódios | rede 2-64-64-4: {n} weights | {passos} passos vividos')
    relatorio(mundo, q, retornos)


def seeds():
    print('semente | retorno médio, últimos 100 | caminho guloso | maior Q do início')
    for s in range(1, 6):
        ultimos, n, chegou, maior = dqn(s, mostrar=False)
        print(f'{s} | {ultimos:+.2f} | {n} passos, {"chega" if chegou else "não chega"} | {maior:.2f}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('modo', choices=['same', 'dqn', 'seeds'])
    torch.set_num_threads(1)
    {'same': same, 'dqn': dqn, 'seeds': seeds}[ap.parse_args().modo]()


if __name__ == '__main__':
    main()
