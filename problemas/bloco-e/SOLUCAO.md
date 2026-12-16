# Bloco E · Uma rede contra a árvore

Solução comentada do problema aberto do volume 24. O script `mlp.py` usa os dados e o preparo de `volumes/18-apoio-ml` e o PyTorch do volume 24, só na CPU. Leva cerca de 15 segundos. A saída está em `saida.txt`.

```
python3 mlp.py
```

O script trabalha em float64 e com uma thread, para que os números se repitam de uma máquina para outra. A quarta casa decimal ainda pode variar com a versão do PyTorch.

## 1. A escolha, só na validação

As entradas são as seis do volume 18, com a escala aprendida no treino: páginas, preço, canal e três gêneros. O alvo é o número de dias até a retirada. O treino usa as 355 linhas de 36 clientes, em full batch, com Adam e taxa 0,01. A cada epoch o script mede o MAE na validação, guarda a melhor epoch e para depois de 200 epochs sem melhora.

A grade testa 24 combinações: loss MSE ou L1, uma ou duas layers ocultas, largura 4, 16 ou 64, weight decay 0 ou 0,01. A melhor foi MSE, duas layers ocultas de 64 e weight decay 0,01, com MAE de 1,0496 na validação na epoch 199.

Duas observações sobre a grade:

- **A loss L1 não ganhou**, embora seja a própria medida usada para comparar. Uma explicação provável: o gradiente da L1 tem o mesmo tamanho para qualquer erro, e com taxa fixa o treino oscila perto do mínimo. O script não testa essa hipótese. A melhor L1, 1,0498, ficou empatada com a melhor MSE.
- **As redes pequenas ficaram perto da regressão linear do volume 18**, que faz 1,1291. Com 4 unidades, a rede quase não tem o que acrescentar a uma reta.

## 2. Cinco sementes

A mesma configuração, com cinco sementes, dá 1,0549 na validação, com desvio de 0,0048. A semente 0 estava entre as melhores. A árvore de profundidade 4 faz 1,0346 na mesma validação.

Há um otimismo embutido nesses números. A validação escolheu a configuração e também a epoch de parada. O MAE de 1,0549 é, portanto, um pouco melhor do que a rede faria em clientes novos.

## 3. Uma única medida no teste

Como no fim da Parte VIII do volume 18, os dois modelos são treinados de novo com as 480 linhas de treino e validação e medidos uma vez nos 120 do teste. Sem validação para parar, a rede treina 232 epochs, a média das cinco sementes.

| Modelo | MAE no teste |
|---|---|
| Árvore, profundidade 4 | 1,0799 |
| Rede, duas layers ocultas de 64, cinco sementes | 1,1302, de 1,1183 a 1,1387 |
| Média do treino | 1,6473 |

A árvore reproduz o número do volume 18. A rede perde por 0,05 dia, e nenhuma das cinco sementes chega à árvore.

## O que o resultado ensina

- **Com 480 linhas e seis entradas, a árvore basta.** A regra que fabricou os dados, em `gerar_dados.py`, soma uma parte em linha reta, que cresce com as páginas, a um salto: mais dois dias quando a retirada é no balcão e o livro passa de 300 páginas. A árvore representa o salto com dois cortes. A rede precisa aproximá-lo com somas de ReLUs.
- **Boa parte do erro não se aprende.** Cada cliente tem um hábito, em dias, que nenhuma coluna registra. Nenhum dos dois modelos chega perto de zero, e a diferença entre eles é pequena diante do erro que sobra.
- **Da validação ao teste, a rede piora 0,075 e a árvore, 0,045.** Parte da diferença é o otimismo da seção 2. Outra parte é que 232 epochs, escolhidas com 355 linhas, não são necessariamente o ponto certo para 480.
- **Outras soluções valem.** Batches menores, AdamW, uma taxa que cai ao longo do treino, ou cinco dobras por cliente em vez de uma validação fixa podem mudar a ordem dos modelos. Uma resposta está certa se a escolha foi feita sem olhar o teste e se o teste foi medido uma vez.
