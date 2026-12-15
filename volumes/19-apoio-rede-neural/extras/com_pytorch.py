"""A rede manual 2–2–1 em PyTorch: a biblioteca calcula os mesmos gradientes da conta à mão.

Requer: python3 -m pip install torch
"""

import torch

rede = torch.nn.Sequential(torch.nn.Linear(2, 2), torch.nn.ReLU(), torch.nn.Linear(2, 1))
with torch.no_grad():  # os nove números escolhidos à mão
    rede[0].weight.copy_(torch.tensor([[1.0, -1.0], [-1.0, 1.0]]))
    rede[0].bias.zero_()
    rede[2].weight.copy_(torch.tensor([[2.0, 2.0]]))
    rede[2].bias.fill_(-2.0)

x = torch.tensor([[0.8, -0.7]])
y = torch.tensor([[1.0]])
perda = torch.nn.BCEWithLogitsLoss()  # sigmoide e entropia cruzada, calculadas a partir do logit
otimizador = torch.optim.SGD(rede.parameters(), lr=0.1)

logit = rede(x)
custo = perda(logit, y)
print(f'logit {logit.item():.4f} | probabilidade {torch.sigmoid(logit).item():.4f} | loss {custo.item():.4f}')
custo.backward()  # a retropropagação
print('gradientes da layer oculta |', [round(v, 4) + 0.0 for v in rede[0].weight.grad.flatten().tolist()])  # + 0.0: sem zero negativo
print('gradientes dos biases ocultos |', [round(v, 4) for v in rede[0].bias.grad.tolist()])
print('gradientes da saída |', [round(v, 4) for v in rede[2].weight.grad.flatten().tolist()], round(rede[2].bias.grad.item(), 4))
otimizador.step()  # um passo de descida com taxa 0,1
print('weights da unidade 1 depois do passo |', [round(v, 4) for v in rede[0].weight[0].tolist()], round(rede[0].bias[0].item(), 4))
novo = rede(x)
print(f'logit {novo.item():.4f} | probabilidade {torch.sigmoid(novo).item():.4f} | loss {perda(novo, y).item():.4f}')
print('parâmetros |', sum(p.numel() for p in rede.parameters()))
