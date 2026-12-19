# Versões em que a série foi conferida

Os laboratórios foram executados na montagem dos PDFs, no Linux, com Python 3.13. Depois, foram repetidos em um Mac, com macOS 27.2.1, Python 3.15.2 e git 2.54.0, em dezembro de 2026. O volume 28 foi repetido com torch 2.15.0 e, de novo, com o 2.16.0; a página "O mesmo laboratório num Mac" dele compara as máquinas e as versões. No volume 30, a linha diferente é a fusão do LoRA: um resíduo de arredondamento de 3,8e-06 no Mac contra 4,8e-06 na montagem; a página "A conferência no Mac" dele explica. A última coluna diz o que ainda não foi repetido no Mac. Para repetir tudo de uma vez, num Mac com o repositório: zsh ferramentas/conferir-mac.zsh. Ele instala as versões de ferramentas/requisitos-mac.txt, as da última conferência, e grava o pip freeze da execução em conferir-mac-versoes.txt; com --atualizar, instala as mais novas e lista o que mudou. Nos volumes com torch, os números do Mac diferem dos da montagem; as saídas do Mac ficam em ferramentas/mac/, e o conferir.py, num Mac, compara com elas.

| Nº | Volume | Versão | Python testado | Saídas iguais no Mac |
|---|---|---|---|---|
| 1 | Terminal no Mac | 18 de dezembro de 2026 | — | 53 |
| 2 | Python do zero | 18 de dezembro de 2026 | 3.15 no Mac | 83 |
| 3 | Python intermediário | 18 de dezembro de 2026 | 3.10 ou superior; 3.15 no Mac | 78 |
| 4 | Algoritmos e estruturas de dados | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 32 de 32; a busca em profundidade, posterior, só na montagem |
| 5 | Git | 18 de dezembro de 2026 | 3.15 no Mac | 73 |
| 6 | Como funciona um computador? | 18 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 7 | Eletrônica básica para IA | 18 de dezembro de 2026 | 3.15 no Mac | 17 |
| 8 | Como funcionam a CPU e a GPU? | 18 de dezembro de 2026 | 3.15 no Mac | laboratório inteiro |
| 9 | Como funciona a memória de um computador? | 18 de dezembro de 2026 | 3.15 no Mac | 23 |
| 10 | Do silício ao rack | 18 de dezembro de 2026 | 3.15 no Mac | 21 |
| 11 | HTML do zero | 18 de dezembro de 2026 | 3.15 no Mac | 68 de 68 arquivos; 99 links |
| 12 | Redes, HTTP e APIs | 18 de dezembro de 2026 | 3.15 no Mac | 44 |
| 13 | Bancos de dados e SQL | 18 de dezembro de 2026 | 3.15 no Mac | 51 |
| 14 | Como funciona a cibersegurança? | 18 de dezembro de 2026 | 3.15 no Mac | 46 |
| 15 | Cálculo para machine learning | 18 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 15 de 15; e o extra com PyTorch |
| 16 | Estatística para machine learning | 18 de dezembro de 2026 | 3.8 ou superior; 3.15 no Mac | 16 |
| 17 | Matrizes e vetores para machine learning | 18 de dezembro de 2026 | 3.15 no Mac | 21 de 21; e os 6 programas com NumPy |
| 18 | Dados para machine learning | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 40 de 40, com o painel em pandas |
| 19 | Machine learning clássico | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 60 de 60, com o scikit-learn |
| 20 | Séries temporais e previsão | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 30 |
| 21 | Como funciona um sistema de recomendação? | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 23 de 24; 1 igual à referência do Mac |
| 22 | Como funciona uma rede neural? | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 8 |
| 23 | Do laboratório ao framework: PyTorch e MPS | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 20 de 22; 1 na tolerância; 1 igual à referência do Mac |
| 24 | Redes para imagem e sequência | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 29 |
| 25 | Como funciona o reinforcement learning? | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 31 de 32; 1 igual à referência do Mac |
| 26 | Como funciona a geração de imagens? | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 23 de 24; 1 igual à referência do Mac |
| 27 | Como funciona um LLM? | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 2 |
| 28 | Um modelo de linguagem do zero | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 15 de 34 com o torch 2.16; 16 iguais à referência do Mac; 1 na tolerância; 2 diferentes |
| 29 | Embeddings e recuperação | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 41 |
| 30 | Do laboratório ao framework: Hugging Face | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 30 de 34; 2 na tolerância; 2 iguais à referência do Mac |
| 31 | Modelos de linguagem no seu Mac | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 6 de 6; Ollama, MLX e llama.cpp medidos |
| 32 | Percepção aplicada: imagem e som | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 22 de 22; e a câmera e o microfone |
| 33 | Aplicações com modelos de linguagem | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 26 |
| 34 | Agentes de IA na prática | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 34 |
| 35 | Segurança de sistemas de IA | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 36 |
| 36 | Modelos em produção | 18 de dezembro de 2026 | 3.13 na montagem; 3.15 no Mac | 22 de 23; o resumo no nome do pacote não se compara |
| 37 | Governança de sistemas de IA em operação | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 22 |
| 38 | Projeto integrador: a feira de ponta a ponta | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 24 de 25; 1 pela pasta do Mac, já corrigido |
| 39 | Como funciona um computador quântico? | 18 de dezembro de 2026 | 3.8 a 3.12 e 3.15 | 29 de 29; e o extra com o Qiskit |

Na última coluna, um número é a quantidade de comandos ou quadros com saída igual.
