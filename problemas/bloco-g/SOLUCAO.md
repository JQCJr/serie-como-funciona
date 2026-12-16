# Bloco G · Grover com três qubits

Solução comentada do problema aberto do volume 34. Os números saem de `python3 grover.py`, que usa só a biblioteca padrão. A saída está em `saida.txt`.

## 1. Iteração por iteração

Com três qubits há oito endereços, e a preparação uniforme dá a cada um a amplitude 1/√8 ≈ 0,3536. Cada iteração tem as duas partes das páginas do volume: o oráculo troca o sinal do alvo, e a difusão reflete cada amplitude em torno da média.

| Iterações | Amplitude do alvo | P(alvo) | P(cada um dos outros) |
|---|---|---|---|
| 0 | +0,3536 | 0,1250 | 0,1250 |
| 1 | +0,8839 | 0,7812 | 0,0312 |
| 2 | +0,9723 | 0,9453 | 0,0078 |
| 3 | +0,5745 | 0,3301 | 0,0957 |
| 4 | −0,1105 | 0,0122 | 0,1411 |

Com duas iterações, o alvo sai em 94,5% das leituras. Uma terceira iteração piora: passa do ponto.

## 2. Por que duas

O estado gira em um plano. O ângulo inicial é θ = arcsen(1/√8) ≈ 20,7°, e depois de k iterações P(alvo) = sen²((2k + 1)θ). O máximo está perto de (2k + 1)θ = 90°, isto é, k ≈ π/(4θ) − 1/2 ≈ 1,67. O inteiro mais próximo é 2. Com quatro endereços, o volume mostrou que uma iteração basta e dá 100%; com oito, nenhum número inteiro de iterações chega a 100%.

## 3. A leitura com erro

Se cada um dos três bits lidos troca de valor com probabilidade e, de forma independente, o endereço 101 é registrado com:

| Erro por bit | P(registrar 101) |
|---|---|
| 0 | 0,9453 |
| 0,05 | 0,8116 |
| 0,10 | 0,6912 |

Com 10% por bit, quase um terço das leituras sai errado, embora o algoritmo tenha feito sua parte. É o argumento das páginas sobre leitura imperfeita: o erro cresce com o número de bits lidos, e mais shots reduzem a flutuação, mas não esse desvio.

## Com o simulador do volume

O `experimentar.py grover` do anexo trabalha com dois qubits. Para três, a forma mais curta é a deste programa: uma lista de oito amplitudes e as duas operações escritas como listas. Quem preferir pode estender o `estados.py` do anexo para três qubits e conferir que as probabilidades coincidem.
