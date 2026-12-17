# Versões em que a série foi conferida

Os laboratórios foram executados na montagem dos PDFs, no Linux, com Python 3.13. Depois, foram repetidos em um Mac, com macOS 27.2.1, Python 3.15.2 e git 2.54.0, em dezembro de 2026. O volume 28 foi repetido com torch 2.15.0 e NumPy 2.5.5; a página 50 dele compara os resultados das duas máquinas. No volume 30, a linha diferente é a fusão do LoRA: um resíduo de arredondamento de 3,8e-06 no Mac contra 4,8e-06 na montagem; a página 47 dele explica. Os volumes 4, 20 e 32, os seis comandos da parte VIII do volume 29 e os nove comandos das partes VII a X do volume 36 foram acrescentados depois e ainda não foram repetidos no Mac.

| Nº | Volume | Versão | Python testado | Saídas iguais no Mac |
|---|---|---|---|---|
| 1 | Terminal no Mac | 17 de dezembro de 2026 | — | 53 |
| 2 | Python do zero | 17 de dezembro de 2026 | 3.15 no Mac | 79 de 81; os 2 novos, não repetidos |
| 3 | Python intermediário | 17 de dezembro de 2026 | 3.10 ou superior; 3.15 no Mac | 78 |
| 4 | Algoritmos e estruturas de dados | 17 de dezembro de 2026 | 3.13 na montagem | 31 |
| 5 | Git | 17 de dezembro de 2026 | 3.15 no Mac | 73 |
| 6 | Como funciona um computador? | 17 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 7 | Eletrônica básica para IA | 17 de dezembro de 2026 | 3.15 no Mac | 17 |
| 8 | Como funcionam a CPU e a GPU? | 17 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 9 | Como funciona a memória de um computador? | 17 de dezembro de 2026 | 3.15 no Mac | 21 de 23; os 2 novos, não repetidos |
| 10 | Do silício ao rack | 17 de dezembro de 2026 | 3.15 no Mac | 21 |
| 11 | HTML do zero | 17 de dezembro de 2026 | 3.15 no Mac | 6 |
| 12 | Redes, HTTP e APIs | 17 de dezembro de 2026 | 3.15 no Mac | 42 de 44; os 2 novos, não repetidos |
| 13 | Bancos de dados e SQL | 17 de dezembro de 2026 | 3.15 no Mac | 50 de 51; o novo, não repetido |
| 14 | Como funciona a cibersegurança? | 17 de dezembro de 2026 | 3.15 no Mac | 45 |
| 15 | Cálculo para machine learning | 17 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 14; o extra com PyTorch, não repetido |
| 16 | Estatística para machine learning | 17 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 15 de 16; o novo, não repetido |
| 17 | Matrizes e vetores para machine learning | 17 de dezembro de 2026 | 3.15 no Mac | 15; os 6 programas com NumPy, não repetidos |
| 18 | Dados para machine learning | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 46 de 54; os 8 novos, não repetidos |
| 19 | Machine learning clássico | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 50 de 60; o extra, sem scikit-learn; os 9 novos, não repetidos |
| 20 | Séries temporais e previsão | 17 de dezembro de 2026 | 3.13 na montagem | 28 |
| 21 | Como funciona um sistema de recomendação? | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 16 de 21; os 5 novos, não repetidos |
| 22 | Como funciona uma rede neural? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 7 de 8; o experimento 11, não repetido |
| 23 | Do laboratório ao framework: PyTorch e MPS | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 19 de 20; 1 na tolerância |
| 24 | Redes para imagem e sequência | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 27, e os 4 da parte IX |
| 25 | Como funciona o reinforcement learning? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 30 |
| 26 | Como funciona a geração de imagens? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 22 |
| 27 | Como funciona um LLM? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | laboratório inteiro |
| 28 | Um modelo de linguagem do zero | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 17 de 30; 1 na tolerância; 11 diferentes; 1 não repetido |
| 29 | Embeddings e recuperação | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 39 de 40; o extra, sem scikit-learn; o rag_local, ainda não repetido |
| 30 | Do laboratório ao framework: Hugging Face | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 23 de 26; 2 na tolerância; 1 diferente; quantizar.py e o MLX, ainda não repetidos |
| 31 | Modelos de linguagem no seu Mac | 17 de dezembro de 2026 | 3.13 na montagem | ainda não repetido |
| 32 | Percepção aplicada: imagem e som | 17 de dezembro de 2026 | 3.13 na montagem | ainda não repetido |
| 33 | Aplicações com modelos de linguagem | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 26 |
| 34 | Agentes de IA na prática | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 27 de 30; os 3 novos, não repetidos |
| 35 | Segurança de sistemas de IA | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 33 |
| 36 | Modelos em produção | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 11 de 11; partes VII a X não repetidas |
| 37 | Governança de sistemas de IA em operação | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | não repetido no Mac |
| 38 | Projeto integrador: a feira de ponta a ponta | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 24 |
| 39 | Como funciona um computador quântico? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 29 |

Na última coluna, um número é a quantidade de comandos ou quadros com saída igual.
