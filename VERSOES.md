# Versões em que a série foi conferida

Os laboratórios foram executados na montagem dos PDFs, no Linux, com Python 3.13. Depois, foram repetidos em um Mac, com macOS 27.2.1, Python 3.15.2 e git 2.54.0, em dezembro de 2026. O volume 28 foi repetido com torch 2.15.0 e NumPy 2.5.5; a página 50 dele compara os resultados das duas máquinas. No volume 30, a linha diferente é a fusão do LoRA: um resíduo de arredondamento de 3,8e-06 no Mac contra 4,8e-06 na montagem; a página 47 dele explica. Os volumes 4, 20 e 31, os seis comandos da parte VIII do volume 29 e os nove comandos das partes VII a X do volume 35 foram acrescentados depois e ainda não foram repetidos no Mac.

| Nº | Volume | Versão | Python testado | Saídas iguais no Mac |
|---|---|---|---|---|
| 1 | Terminal no Mac | 16 de dezembro de 2026 | — | 53 |
| 2 | Python do zero | 16 de dezembro de 2026 | 3.15 no Mac | 79 |
| 3 | Python intermediário | 16 de dezembro de 2026 | 3.10 ou superior; 3.15 no Mac | 78 |
| 4 | Algoritmos e estruturas de dados | 16 de dezembro de 2026 | 3.13 na montagem | 31 |
| 5 | Git | 16 de dezembro de 2026 | 3.15 no Mac | 73 |
| 6 | Como funciona um computador? | 16 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 7 | Eletrônica básica para IA | 16 de dezembro de 2026 | 3.15 no Mac | 17 |
| 8 | Como funcionam a CPU e a GPU? | 16 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 9 | Como funciona a memória de um computador? | 16 de dezembro de 2026 | 3.15 no Mac | 21 |
| 10 | Do silício ao rack | 16 de dezembro de 2026 | 3.15 no Mac | 21 |
| 11 | HTML do zero | 16 de dezembro de 2026 | 3.15 no Mac | 6 |
| 12 | Redes, HTTP e APIs | 16 de dezembro de 2026 | 3.15 no Mac | 42 |
| 13 | Bancos de dados e SQL | 16 de dezembro de 2026 | 3.15 no Mac | 50 |
| 14 | Como funciona a cibersegurança? | 16 de dezembro de 2026 | 3.15 no Mac | 45 |
| 15 | Cálculo para machine learning | 16 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 14 |
| 16 | Estatística para machine learning | 16 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 15 |
| 17 | Matrizes e vetores para machine learning | 16 de dezembro de 2026 | 3.15 no Mac | 15 |
| 18 | Dados para machine learning | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 46 de 47; o novo, não repetido |
| 19 | Machine learning clássico | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 50 de 56; o extra, sem scikit-learn; os 5 novos, não repetidos |
| 20 | Séries temporais e previsão | 16 de dezembro de 2026 | 3.13 na montagem | 28 |
| 21 | Como funciona um sistema de recomendação? | 16 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 16 de 17; o novo, não repetido |
| 22 | Como funciona uma rede neural? | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 7 |
| 23 | Redes para imagem e sequência | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 27 |
| 24 | Como funciona o reinforcement learning? | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 30 |
| 25 | Como funciona a geração de imagens? | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 22 |
| 26 | Do laboratório ao framework: PyTorch e MPS | 16 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 23 de 24; 1 na tolerância |
| 27 | Como funciona um LLM? | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | laboratório inteiro |
| 28 | Um modelo de linguagem do zero | 16 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 17 de 30; 1 na tolerância; 11 diferentes; 1 não repetido |
| 29 | Embeddings e recuperação | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 39 de 40; o extra, sem scikit-learn |
| 30 | Do laboratório ao framework: Hugging Face | 16 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 23 de 26; 2 na tolerância; 1 diferente |
| 31 | Percepção aplicada: imagem e som | 16 de dezembro de 2026 | 3.13 na montagem | ainda não repetido |
| 32 | Aplicações com modelos de linguagem | 16 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 26 |
| 33 | Agentes de IA na prática | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 27 de 30; os 3 novos, não repetidos |
| 34 | Segurança de sistemas de IA | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 33 |
| 35 | Modelos em produção | 16 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 11 de 11; partes VII a X não repetidas |
| 36 | Governança de sistemas de IA em operação | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | não repetido no Mac |
| 37 | Projeto integrador: a feira de ponta a ponta | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 24 |
| 38 | Como funciona um computador quântico? | 16 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 29 |

Na última coluna, um número é a quantidade de comandos ou quadros com saída igual.
