# Bloco D · A mesma reta por três caminhos

Solução comentada do problema aberto do volume 17. Os números saem de `python3 reta.py`, que usa só a biblioteca padrão. A saída está em `saida.txt`.

## 1. Pelas matrizes

Com X = [1 x], as equações normais são (XᵀX) w = Xᵀy. Para doze pontos, XᵀX é uma matriz 2 × 2, e o sistema se resolve à mão, pela regra de Cramer:

- w0 = 1,0795 dia
- w1 = 0,7720 dia por centena de páginas

## 2. Pela descida de gradiente

A loss é a metade da média dos quadrados dos erros. O gradiente é (1/n) Xᵀ(Xw − y), e a matriz que governa a descida é XᵀX/n, com autovalores 15,1586 e 0,1389.

| Taxa | O que acontece |
|---|---|
| 0,05 | Chega à mesma reta em 2.236 passos |
| 0,13 | Chega em 909 passos |
| 0,14 | Diverge: passa de 2/λmax = 0,1319 |

Sem o fator 1/2, a loss é a média dos quadrados, o gradiente dobra, (2/n) Xᵀ(Xw − y), e o limite cai à metade: 1/λmax = 0,0660. Por isso o enunciado fixa a convenção.

A descida é lenta porque os dois autovalores estão longe um do outro: a razão passa de 100. O passo seguro é limitado pelo maior, e o progresso na direção do menor é pequeno. Centrar x na média (3,4917) torna as duas direções independentes; com taxa 0,5, a mesma inclinação sai em 32 passos. É o argumento do volume 17 sobre o número de condição, visto em uma conta do volume 15.

## 3. Pela estatística

Duas mil reamostragens das doze encomendas, com reposição, semente 7, refazendo a reta em cada uma, dão o intervalo de 95% para a inclinação pelos percentis 2,5 e 97,5 das duas mil inclinações: de 0,6996 a 0,8436. Com doze pontos, a inclinação é positiva com folga, mas o segundo algarismo ainda é incerto.

## O que levar

Os três caminhos chegam à mesma reta. O primeiro é exato e só serve enquanto o sistema é pequeno. O segundo escala para milhões de weights, e depende da forma da matriz. O terceiro não muda a reta: diz o quanto confiar nela.

Quem usou outra semente ou outro número de repetições terá um intervalo um pouco diferente. O que deve coincidir são as duas primeiras casas.
