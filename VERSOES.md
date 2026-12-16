# Versões em que a série foi conferida

1ª edição, dezembro de 2026.

Os laboratórios foram executados na montagem dos PDFs, no Linux, com Python 3.13. Depois, foram repetidos em um Mac, com macOS 27.2.1, Python 3.15.2 e git 2.54.0, em dezembro de 2026. O volume 27 foi repetido com torch 2.15.0 e NumPy 2.5.5; a página 50 dele compara os resultados das duas máquinas. No volume 29, a linha diferente é a fusão do LoRA: um resíduo de arredondamento de 3,8e-06 no Mac contra 4,8e-06 na montagem; a página 47 dele explica. O volume 4 e os nove comandos das partes VII a X do volume 33 foram acrescentados depois e ainda não foram repetidos no Mac.

| Nº | Volume | Python testado | Saídas iguais no Mac |
|---|---|---|---|
| 1 | Terminal no Mac | — | 53 |
| 2 | Python do zero | 3.15 no Mac | 79 |
| 3 | Python intermediário | 3.10 ou superior; 3.15 no Mac | 76 |
| 4 | Algoritmos e estruturas de dados | 3.13 na montagem | ainda não repetido |
| 5 | Git | 3.15 no Mac | 70 |
| 6 | Como funciona um computador? | 3.15 no Mac | laboratório inteiro |
| 7 | Eletrônica básica para IA | 3.15 no Mac | 17 |
| 8 | Como funcionam a CPU e a GPU? | 3.15 no Mac | laboratório inteiro |
| 9 | Como funciona a memória de um computador? | 3.15 no Mac | 21 |
| 10 | Do silício ao rack | 3.15 no Mac | 21 |
| 11 | HTML do zero | 3.15 no Mac | 6 |
| 12 | Redes, HTTP e APIs | 3.15 no Mac | 42 |
| 13 | Bancos de dados e SQL | 3.15 no Mac | 50 |
| 14 | Como funciona a cibersegurança? | 3.15 no Mac | 45 |
| 15 | Cálculo para machine learning | 3.8 ou superior; 3.15 no Mac | 14 |
| 16 | Estatística para machine learning | 3.8 ou superior; 3.15 no Mac | 15 |
| 17 | Matrizes e vetores para machine learning | 3.15 no Mac | 15 |
| 18 | Dados para machine learning | 3.8 a 3.12 e 3.15 | 46 |
| 19 | Machine learning clássico | 3.8 a 3.12 e 3.15 | 47 |
| 20 | Como funciona um sistema de recomendação? | 3.13 na montagem; 3.15 no Mac | 16 |
| 21 | Como funciona uma rede neural? | 3.8 a 3.12 e 3.15 | 7 |
| 22 | Redes para imagem e sequência | 3.8 a 3.12 e 3.15 | 27 |
| 23 | Como funciona o reinforcement learning? | 3.8 a 3.12 e 3.15 | 30 |
| 24 | Como funciona a geração de imagens? | 3.8 a 3.12 e 3.15 | 22 |
| 25 | Do laboratório ao framework: PyTorch e MPS | 3.13 na montagem; 3.15 no Mac | 23 de 24; 1 na tolerância |
| 26 | Como funciona um LLM? | 3.8 a 3.12 e 3.15 | laboratório inteiro |
| 27 | Um modelo de linguagem do zero | 3.13 na montagem; 3.15 no Mac | 12 de 24; 1 na tolerância; 11 diferentes |
| 28 | Embeddings e recuperação | 3.8 a 3.12 e 3.15 | 34 |
| 29 | Do laboratório ao framework: Hugging Face | 3.13 na montagem; 3.15 no Mac | 23 de 26; 2 na tolerância; 1 diferente |
| 30 | Aplicações com modelos de linguagem | 3.13 na montagem; 3.15 no Mac | 23 |
| 31 | Agentes de IA na prática | 3.8 a 3.12 e 3.15 | 27 |
| 32 | Segurança de sistemas de IA | 3.8 a 3.12 e 3.15 | 33 |
| 33 | Modelos em produção | 3.13 na montagem; 3.15 no Mac | 11; partes VII a X não repetidas |
| 34 | Projeto integrador: a feira de ponta a ponta | 3.8 a 3.12 e 3.15 | 24 |
| 35 | Como funciona um computador quântico? | 3.8 a 3.12 e 3.15 | 29 |

Na última coluna, um número é a quantidade de comandos ou quadros com saída igual.
