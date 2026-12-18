# Bloco B · Servir um modelo de 7 bilhões de parâmetros

Solução comentada do problema aberto do volume 9, Como funciona a memória de um computador. Os números saem de `python3 servir.py`, que usa só a biblioteca padrão. A saída está em `saida.txt`.

## As contas que o problema pede

**O cache KV.** Cada token guarda uma chave e um valor em cada layer: 2 × 32 × 8 × 128 × 2 bytes = 131.072 bytes, ou 128 KiB. Uma conversa de 4.096 tokens ocupa 0,50 GiB. O comando `python3 lab_memoria.py ai --tokens 4096 --batch 1`, do volume 9, dá o mesmo número.

**Quantas conversas cabem.** Memória menos weights menos a reserva de 1,5 GiB, dividida por 0,50 GiB:

| Weights | Máquina A, 24 GiB | Máquina B, 80 GiB |
|---|---|---|
| 16 bits, 14,0 GB | 18 conversas | 130 conversas |
| 4 bits, 3,5 GB | 38 conversas | 150 conversas |

**O teto da banda.** A cada token gerado, os weights são lidos uma vez. Com uma conversa, o teto é a banda dividida pelos bytes dos weights: na máquina A, 8,6 tokens/s em 16 bits e 34,3 em 4 bits; na B, 142,9 e 571,4. Com k conversas no mesmo passo, os weights são lidos uma vez para todas, e cada uma lê o próprio cache: o teto somado é banda × k / (weights + k × cache).

**A energia.** Potência dividida pelos tokens por segundo. Com uma só conversa, a máquina B gasta mais por token que a A: 7.000 J contra 4.667 J por mil tokens, em 16 bits. Cheia, o quadro se inverte: 322 J contra 438 J. Uma máquina grande só é eficiente quando está ocupada.

## Cinquenta usuários

| | Máquina A | Máquina B |
|---|---|---|
| 16 bits | não cabem | 2.448 tokens/s, 49 por usuário |
| 4 bits | não cabem | 3.296 tokens/s, 66 por usuário |

A máquina A não comporta cinquenta conversas de 4.096 tokens nem em 4 bits. A máquina B comporta. Os dois tetos de B em 16 bits mostram o peso do cache: lendo só os 14 GB dos weights a cada passo, 2.000 ÷ 14 = 142,9 tokens/s por pessoa; somando a leitura dos 25 GiB de cache das cinquenta conversas, cerca de 26,8 GB, o teto cai para 2.000 ÷ 40,8 = 49. Mesmo assim sobra folga de velocidade: uma pessoa lê umas poucas palavras por segundo.

## O que a conta não diz

- **O cálculo.** O teto aqui é o da banda, como no volume 9. Com 150 conversas por passo, a conta de multiplicações do volume 8 também pesa, e o limite pode passar a ser o cálculo.
- **Tudo o que não é a GPU.** Rede, fila e a espera por companhia para formar o batch, que o volume 36 mede, ficam de fora.
- **Respostas iguais.** Escolhas de projeto como cache KV em 8 bits ou janela de atenção limitada mudam todos os números. Quem as usou terá respostas diferentes e igualmente certas, se as contas estiverem explicadas.
