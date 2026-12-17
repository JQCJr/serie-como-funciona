"""O gradiente inicial da rede (página 120), agora pelo autograd do PyTorch.

Pede o PyTorch: pip install torch, no ambiente do volume 1.
"""
import torch

TREINO = torch.tensor([0., 1., 2., 3., 4.], dtype=torch.float64)
energia = 2 + 3*TREINO + .5*TREINO**2

parametros = torch.tensor([0., 4., 1., .25], dtype=torch.float64,
                          requires_grad=True)          # b, w, v, c
b, w, v, c = parametros
x = TREINO - 2
previsao = 10 + b + w*x + v*torch.relu(x - c)
perda = (.5*(previsao - energia)**2).mean()
perda.backward()                                       # a passagem de volta

print("loss:", round(perda.item(), 6))
for nome, g in zip("bwvc", parametros.grad.tolist()):
    print(f"dJ/d{nome}: {g:+.6f}")
