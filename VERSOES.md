# Versões em que a série foi conferida

1ª edição, dezembro de 2026.

Os laboratórios foram executados na montagem dos PDFs, no Linux, com Python 3.13. Depois, foram repetidos em um Mac, com macOS 27.2.1, Python 3.15.2 e git 2.54.0, em dezembro de 2026. O volume 26 foi repetido com torch 2.15.0 e NumPy 2.5.5; a página 50 dele compara os resultados das duas máquinas. No volume 28, a linha diferente é a fusão do LoRA: um resíduo de arredondamento de 3,8e-06 no Mac contra 4,8e-06 na montagem; a página 47 dele explica.

| Nº | Volume | Python testado | Saídas iguais no Mac |
|---|---|---|---|
| 1 | Terminal no Mac | — | 53 |
| 2 | Python do zero | 3.15 no Mac | 79 |
| 3 | Python intermediário | 3.10 ou superior; 3.15 no Mac | 76 |
| 4 | Git | 3.15 no Mac | 70 |
| 5 | Como funciona um computador? | 3.15 no Mac | laboratório inteiro |
| 6 | Eletrônica básica para IA | 3.15 no Mac | 17 |
| 7 | Como funcionam a CPU e a GPU? | 3.15 no Mac | laboratório inteiro |
| 8 | Como funciona a memória de um computador? | 3.15 no Mac | 21 |
| 9 | Do silício ao rack | 3.15 no Mac | 21 |
| 10 | HTML do zero | 3.15 no Mac | 6 |
| 11 | Redes, HTTP e APIs | 3.15 no Mac | 42 |
| 12 | Bancos de dados e SQL | 3.15 no Mac | 50 |
| 13 | Como funciona a cibersegurança? | 3.15 no Mac | 45 |
| 14 | Cálculo para machine learning | 3.8 ou superior; 3.15 no Mac | 14 |
| 15 | Estatística para machine learning | 3.8 ou superior; 3.15 no Mac | 15 |
| 16 | Matrizes e vetores para machine learning | 3.15 no Mac | 15 |
| 17 | Dados para machine learning | 3.8 a 3.12 e 3.15 | 46 |
| 18 | Machine learning clássico | 3.8 a 3.12 e 3.15 | 47 |
| 19 | Como funciona um sistema de recomendação? | 3.13 na montagem; 3.15 no Mac | 16 |
| 20 | Como funciona uma rede neural? | 3.8 a 3.12 e 3.15 | 7 |
| 21 | Redes para imagem e sequência | 3.8 a 3.12 e 3.15 | 27 |
| 22 | Como funciona o reinforcement learning? | 3.8 a 3.12 e 3.15 | 30 |
| 23 | Como funciona a geração de imagens? | 3.8 a 3.12 e 3.15 | 22 |
| 24 | Do laboratório ao framework: PyTorch e MPS | 3.13 na montagem; 3.15 no Mac | 23 de 24; 1 na tolerância |
| 25 | Como funciona um LLM? | 3.8 a 3.12 e 3.15 | laboratório inteiro |
| 26 | Um modelo de linguagem do zero | 3.13 na montagem; 3.15 no Mac | 12 de 24; 1 na tolerância; 11 diferentes |
| 27 | Embeddings e recuperação | 3.8 a 3.12 e 3.15 | 34 |
| 28 | Do laboratório ao framework: Hugging Face | 3.13 na montagem; 3.15 no Mac | 23 de 26; 2 na tolerância; 1 diferente |
| 29 | Aplicações com modelos de linguagem | 3.13 na montagem; 3.15 no Mac | 23 |
| 30 | Agentes de IA na prática | 3.8 a 3.12 e 3.15 | 27 |
| 31 | Segurança de sistemas de IA | 3.8 a 3.12 e 3.15 | 33 |
| 32 | Modelos em produção | 3.13 na montagem; 3.15 no Mac | 11 |
| 33 | Projeto integrador: a feira de ponta a ponta | 3.8 a 3.12 e 3.15 | 24 |
| 34 | Como funciona um computador quântico? | 3.8 a 3.12 e 3.15 | 29 |

Na última coluna, um número é a quantidade de comandos ou quadros com saída igual.
