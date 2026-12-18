# Versões em que a série foi conferida

Os laboratórios foram executados na montagem dos PDFs, no Linux, com Python 3.13. Depois, foram repetidos em um Mac, com macOS 27.2.1, Python 3.15.2 e git 2.54.0, em dezembro de 2026. O volume 28 foi repetido com torch 2.15.0 e, de novo, com o 2.16.0; a página "O mesmo laboratório num Mac" dele compara as máquinas e as versões. No volume 30, a linha diferente é a fusão do LoRA: um resíduo de arredondamento de 3,8e-06 no Mac contra 4,8e-06 na montagem; a página "A conferência no Mac" dele explica. A última coluna diz o que ainda não foi repetido no Mac. Para repetir tudo de uma vez, num Mac com o repositório: zsh ferramentas/conferir-mac.zsh. Ele instala as versões de ferramentas/requisitos-mac.txt, as da última conferência, e grava o pip freeze da execução em conferir-mac-versoes.txt; com --atualizar, instala as mais novas e lista o que mudou. Nos volumes com torch, os números do Mac diferem dos da montagem; as saídas do Mac ficam em ferramentas/mac/, e o conferir.py, num Mac, compara com elas.

| Nº | Volume | Versão | Python testado | Saídas iguais no Mac |
|---|---|---|---|---|
| 1 | Terminal no Mac | 17 de dezembro de 2026 | — | 53 |
| 2 | Python do zero | 17 de dezembro de 2026 | 3.15 no Mac | 81 |
| 3 | Python intermediário | 18 de dezembro de 2026 | 3.10 ou superior; 3.15 no Mac | 78 |
| 4 | Algoritmos e estruturas de dados | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 31 |
| 5 | Git | 18 de dezembro de 2026 | 3.15 no Mac | 73 |
| 6 | Como funciona um computador? | 17 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 7 | Eletrônica básica para IA | 17 de dezembro de 2026 | 3.15 no Mac | 17 |
| 8 | Como funcionam a CPU e a GPU? | 18 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 9 | Como funciona a memória de um computador? | 18 de dezembro de 2026 | 3.15 no Mac | 23 |
| 10 | Do silício ao rack | 18 de dezembro de 2026 | 3.15 no Mac | 21 |
| 11 | HTML do zero | 17 de dezembro de 2026 | 3.15 no Mac | 6 |
| 12 | Redes, HTTP e APIs | 17 de dezembro de 2026 | 3.15 no Mac | 44 |
| 13 | Bancos de dados e SQL | 17 de dezembro de 2026 | 3.15 no Mac | 51 |
| 14 | Como funciona a cibersegurança? | 17 de dezembro de 2026 | 3.15 no Mac | 45 |
| 15 | Cálculo para machine learning | 18 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 14, e o extra com PyTorch |
| 16 | Estatística para machine learning | 18 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 16 |
| 17 | Matrizes e vetores para machine learning | 17 de dezembro de 2026 | 3.15 no Mac | 15, e os 6 programas com NumPy |
| 18 | Dados para machine learning | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 53 de 54; o graficos.py, não repetido |
| 19 | Machine learning clássico | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 54 de 60; 1 diferente, por um empate; 5 não repetidos |
| 20 | Séries temporais e previsão | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 29 |
| 21 | Como funciona um sistema de recomendação? | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 21 |
| 22 | Como funciona uma rede neural? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 8 |
| 23 | Do laboratório ao framework: PyTorch e MPS | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 19 de 20; 1 na tolerância; os 8 da GPU rodaram |
| 24 | Redes para imagem e sequência | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 30 |
| 25 | Como funciona o reinforcement learning? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 30 |
| 26 | Como funciona a geração de imagens? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 22 de 23; o extra, não repetido |
| 27 | Como funciona um LLM? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 1 de 2; o extra, não repetido |
| 28 | Um modelo de linguagem do zero | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 15 de 31 com o torch 2.16; 1 na tolerância; 15 diferentes |
| 29 | Embeddings e recuperação | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 41 |
| 30 | Do laboratório ao framework: Hugging Face | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 23 de 26; 2 na tolerância; 1 diferente; LoRA do MLX medido |
| 31 | Modelos de linguagem no seu Mac | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | iguais; Ollama, MLX e llama.cpp medidos |
| 32 | Percepção aplicada: imagem e som | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 22, e a câmera e o microfone |
| 33 | Aplicações com modelos de linguagem | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 26 |
| 34 | Agentes de IA na prática | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 27 de 30; os 3 novos, não repetidos |
| 35 | Segurança de sistemas de IA | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 33 |
| 36 | Modelos em produção | 17 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 11 de 11 e o continuo.py; VII a X não repetidas |
| 37 | Governança de sistemas de IA em operação | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 22 |
| 38 | Projeto integrador: a feira de ponta a ponta | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 24 de 26; o --local, com o 7B; a etapa 6, não comparada |
| 39 | Como funciona um computador quântico? | 17 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 29, e o extra com o Qiskit |

Na última coluna, um número é a quantidade de comandos ou quadros com saída igual.
