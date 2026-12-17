"""O laço de treino da página 31, escrito no MLX, a biblioteca da Apple.

Uso: python3 mlx_treino.py
Pede um Mac com chip da Apple e o pacote mlx: python3 -m pip install mlx
"""
import time

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim

import manual


class Sensores(nn.Module):
    """A mesma rede: 2 entradas, uma layer oculta ReLU de 8 unidades, 1 logit."""

    def __init__(self, largura=8):
        super().__init__()
        self.oculta = nn.Linear(2, largura)
        self.saida = nn.Linear(largura, 1)

    def __call__(self, x):
        return self.saida(nn.relu(self.oculta(x)))


def arrays(dados):
    x = mx.array([[a, b] for a, b, _ in dados])
    y = mx.array([[float(r)] for _, _, r in dados])
    return x, y


def perda(rede, x, y):
    z = rede(x)
    return nn.losses.binary_cross_entropy(z, y, with_logits=True, reduction='mean')


def acerto(rede, x, y):
    return mx.mean((rede(x) >= 0) == (y == 1)).item()


def main():
    treino, teste = manual.plano(400, 3), manual.plano(400, 4)
    x, y = arrays(treino)
    xt, yt = arrays(teste)
    mx.random.seed(7)
    rede = Sensores(8)
    otimizador = optim.Adam(learning_rate=0.05)
    loss_e_grad = nn.value_and_grad(rede, perda)   # a ida e a volta numa função
    print(f'dispositivo {mx.default_device()} | treino {len(treino)} | '
          f'teste {len(teste)} | batch 16 | Adam, lr 0.05')
    print('epoch | loss no treino | acerto no treino')
    t0 = time.perf_counter()
    for epoca in range(1, 41):
        ordem = mx.random.permutation(len(treino))
        for i in range(0, len(treino), 16):
            lote = ordem[i:i + 16]
            custo, grads = loss_e_grad(rede, x[lote], y[lote])
            otimizador.update(rede, grads)
            mx.eval(rede.parameters(), otimizador.state)  # as contas acontecem aqui
        if epoca in (1, 5, 10, 20, 40):
            print(f'{epoca} | {perda(rede, x, y).item():.4f} | '
                  f'{acerto(rede, x, y):.1%}')
    segundos = time.perf_counter() - t0
    print(f'teste | loss {perda(rede, xt, yt).item():.4f} | '
          f'acerto {acerto(rede, xt, yt):.1%}')
    print(f'tempo do treino: {segundos:.2f} s')


if __name__ == '__main__':
    main()
