"""Sete classificadores na mesma validação: quem estima melhor o atraso?

Execute: python3 classificar.py
"""

from statistics import mean
import arvore_classe
import bayes
import floresta
import logistica
import svm
import vizinhos
from base import carregar
from logistica import auc, matriz, medidas, perda_de

(Xt, yt), (Xv, yv), _ = carregar(classe=True)
(Bt, _), (Bv, _), _ = carregar(classe=True, escalar=False)
taxa = mean(yt)
w = logistica.ajustar(Xt, yt)
arv = arvore_classe.crescer(Bt, yt, 6, 1)
nb = bayes.treinar(Xt, yt)
mata = floresta.plantar(Bt, yt, 50)  # a média de árvores sobre alvos 0 e 1 é uma proporção
reta = svm.treinar(Xt, yt)
modelos = {
    'proporção do treino': ([taxa] * len(yv), 0.5),
    'regressão logística': ([logistica.probabilidade(w, x) for x in Xv], 0.5),
    'árvore, profundidade 6': ([arvore_classe.probabilidade(arv, x) for x in Bv], 0.5),
    'naive Bayes': ([bayes.probabilidade(nb, x) for x in Xv], 0.5),
    '10 vizinhos': ([vizinhos.prever(Xt, yt, x, 10) for x in Xv], 0.5),
    'floresta de 50': ([floresta.prever_floresta(mata, x) for x in Bv], 0.5),
    'SVM linear': ([svm.pontuar(reta, x) for x in Xv], 0),
}
print('modelo | loss logarítmica | AUC | precisão | recall | F1')
for nome, (pontos, limiar) in modelos.items():
    prob = '-' if nome == 'SVM linear' else f'{perda_de(pontos, yv):.4f}'
    _, precisao, revocacao, f1 = medidas(*matriz(pontos, yv, limiar))
    print(f'{nome} | {prob} | {auc(pontos, yv):.4f} | {precisao:.4f} | {revocacao:.4f} | {f1:.4f}')
