# Série Como funciona

Laboratórios, conferência e histórico de versões da **Série Como funciona**: 39 volumes ilustrados, do Terminal do Mac à computação quântica, um Volume 0 que guia a leitura e um guia de entrada, **IA no seu Mac em uma tarde**, que roda dois modelos de linguagem no Mac antes do primeiro volume. O laboratório dele está em [`volumes/apoio-comece-aqui`](volumes/apoio-comece-aqui).

## Começo rápido

- **Ler:** no navegador, em https://jqcjr.github.io/serie-como-funciona/, ou nos PDFs, com o laboratório anexado, na mesma página.
- **Rodar um laboratório:** baixe o repositório, entre na pasta do volume, em `volumes/`, e siga o `LEIA-ME.txt`.
- **Conferir:** `python3 conferir.py 19`, pelo número, ou `python3 conferir.py apoio-ml`, pelo nome da pasta.
- **O que muda em meses:** modelos, versões, leis e processos estão no caderno semestral **Estado da arte 2026-2**, em [`docs/pdf/estado-da-arte-2026-2.pdf`](docs/pdf/estado-da-arte-2026-2.pdf).
- **Medir o próprio progresso:** `python3 progresso.py`, em `volumes/apoio-comece-aqui`, com um teste por bloco, uma tarefa sem consulta e o registro local.
- **Num Mac:** `zsh ferramentas/conferir-mac.zsh` repete as partes que dependem do Mac; `--modelos`, `--camera` e `--llamacpp` somam os modelos de linguagem, a câmera e o llama.cpp. Nenhum passo pede o Homebrew.

**Versões:** a série não tem edições. Cada volume tem a sua versão, datada pelo dia em que o texto, as figuras ou o laboratório mudaram; a troca de número, quando um volume entra no meio da série, não muda a versão. Uma correção entra no volume assim que é confirmada. O histórico está em [`HISTORICO.md`](HISTORICO.md).

Cada volume é um PDF com o laboratório anexado. Este repositório guarda os mesmos laboratórios, um por pasta, para quem não consegue abrir o anexo e para registrar as correções. As pastas têm nome fixo, sem número: o número de um volume muda quando outro entra antes dele.

**Para ler no navegador:** https://jqcjr.github.io/serie-como-funciona/, com o texto dos 39 volumes e do Volume 0, uma busca, um botão para copiar cada quadro de código e os PDFs e os laboratórios para baixar. Os arquivos do site estão na pasta [`docs`](docs).

## Como usar

1. Baixe o repositório: botão **Code**, depois **Download ZIP**, ou `git clone https://github.com/JQCJr/serie-como-funciona`.
2. Entre na pasta do volume, em `volumes/`, e leia o `LEIA-ME.txt`. Ele traz os comandos e as páginas do volume que os explicam. A tabela abaixo dá a pasta de cada volume.
3. Para conferir um volume contra o que foi impresso no PDF, rode, na pasta do repositório:

```
python3 conferir.py 19
```

A última linha diz quantas comparações deram resultado igual. Com `-v`, o programa mostra as diferenças. `python3 conferir.py todos` confere os 39 volumes; `python3 conferir.py todos --leves` pula os que pedem pacotes fora da biblioteca padrão; `python3 conferir.py lista` mostra o modo de cada um. A cada envio ao repositório, o GitHub Actions roda a conferência leve no Linux; uma vez por semana, roda a completa num Mac com chip da Apple do GitHub.

A conferência tem três modos:

- **comandos:** o programa copia a pasta do volume para uma pasta temporária, roda os comandos das páginas e compara o que eles escrevem com o que escreveram na montagem do PDF.
- **script do shell:** nos volumes de Terminal, Git, redes e banco de dados, o programa roda o `verificar-guia.zsh` da pasta, que faz a mesma comparação com os comandos do shell. Usa o zsh do Mac.
- **arquivos e links:** no volume de HTML, as telas dependem do navegador. O programa confere que cada arquivo é o impresso no PDF e que os links entre as páginas levam a arquivos que existem.

O que varia de uma máquina para outra é tratado como nos próprios volumes:

- os comandos que só descrevem a máquina, como as versões do Python e do torch, não são comparados, e a linha final diz quantos foram deixados de lado;
- nos volumes 23, 28, 30, 32 e 36, um número decimal que difere até 2 unidades na última casa impressa, ou 0,1% do valor, conta como igual dentro da tolerância; em notação científica, a última casa é a da mantissa (1e-07 em 4.8e-06); números abaixo de 0,000001 nos dois lados contam como zero; números inteiros, como contagens, precisam ser iguais;
- no volume 19, a página do scikit-learn explica um empate entre vizinhos, e os três valores que ele pode dar são aceitos.

O que cada laboratório pede está na última coluna da tabela abaixo. A maior parte usa só a biblioteca padrão do Python. Os que pedem o `torch` e o `transformers` levam mais tempo para conferir e baixam modelos na primeira vez; os programas da pasta `extras` que pedem um pacote ausente são pulados, com aviso. O comando do volume 22 que usa o PyTorch é pulado se o `torch` não estiver instalado. O volume 33 confere a aplicação contra um simulador local; nenhum comando da conferência chama uma API paga.

## Os volumes

### Bloco A · Ferramentas

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 1 | Terminal no Mac | [`volumes/apoio-terminal`](volumes/apoio-terminal) | `python3 conferir.py 1` · script do shell | Terminal e zsh do macOS |
| 2 | Python do zero | [`volumes/apoio-python-zero`](volumes/apoio-python-zero) | `python3 conferir.py 2` · comandos | Python 3 |
| 3 | Python intermediário | [`volumes/apoio-python-intermediario`](volumes/apoio-python-intermediario) | `python3 conferir.py 3` · comandos | Python 3.10 ou superior |
| 4 | Algoritmos e estruturas de dados | [`volumes/apoio-algoritmos`](volumes/apoio-algoritmos) | `python3 conferir.py 4` · comandos | Python 3 |
| 5 | Git | [`volumes/apoio-git`](volumes/apoio-git) | `python3 conferir.py 5` · script do shell | git |

### Bloco B · Máquina

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 6 | Como funciona um computador? | [`volumes/apoio-computador`](volumes/apoio-computador) | `python3 conferir.py 6` · comandos | Python 3 |
| 7 | Eletrônica básica para IA | [`volumes/apoio-eletronica`](volumes/apoio-eletronica) | `python3 conferir.py 7` · comandos | Python 3 |
| 8 | Como funcionam a CPU e a GPU? | [`volumes/apoio-cpu-gpu`](volumes/apoio-cpu-gpu) | `python3 conferir.py 8` · comandos | Python 3 |
| 9 | Como funciona a memória de um computador? | [`volumes/apoio-memoria`](volumes/apoio-memoria) | `python3 conferir.py 9` · comandos | Python 3 |
| 10 | Do silício ao rack | [`volumes/apoio-silicio`](volumes/apoio-silicio) | `python3 conferir.py 10` · comandos | Python 3 |

### Bloco C · Rede, dados e segurança

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 11 | HTML do zero | [`volumes/apoio-html`](volumes/apoio-html) | `python3 conferir.py 11` · arquivos e links | Um navegador. A parte VII, Python 3 |
| 12 | Redes, HTTP e APIs | [`volumes/apoio-redes`](volumes/apoio-redes) | `python3 conferir.py 12` · script do shell | Python 3 e curl |
| 13 | Bancos de dados e SQL | [`volumes/apoio-bancos`](volumes/apoio-bancos) | `python3 conferir.py 13` · script do shell | Python 3 e sqlite3 |
| 14 | Como funciona a cibersegurança? | [`volumes/apoio-seguranca`](volumes/apoio-seguranca) | `python3 conferir.py 14` · comandos | Python 3 |

### Bloco D · Matemática

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 15 | Cálculo para machine learning | [`volumes/apoio-calculo`](volumes/apoio-calculo) | `python3 conferir.py 15` · comandos | Python 3.8 ou superior. O extra, torch |
| 16 | Estatística para machine learning | [`volumes/apoio-estatistica`](volumes/apoio-estatistica) | `python3 conferir.py 16` · comandos | Python 3.8 ou superior |
| 17 | Matrizes e vetores para machine learning | [`volumes/apoio-matrizes`](volumes/apoio-matrizes) | `python3 conferir.py 17` · comandos | Python 3. A parte IV, NumPy |

### Bloco E · Aprendizado de máquina

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 18 | Dados para machine learning | [`volumes/apoio-dados`](volumes/apoio-dados) | `python3 conferir.py 18` · comandos | Python 3. Os extras, pandas, scikit-learn e matplotlib |
| 19 | Machine learning clássico | [`volumes/apoio-ml`](volumes/apoio-ml) | `python3 conferir.py 19` · comandos | Python 3. Os programas extras, scikit-learn |
| 20 | Séries temporais e previsão | [`volumes/apoio-series`](volumes/apoio-series) | `python3 conferir.py 20` · comandos | Python 3. A parte IX, statsmodels e scikit-learn |
| 21 | Como funciona um sistema de recomendação? | [`volumes/apoio-recomendacao`](volumes/apoio-recomendacao) | `python3 conferir.py 21` · comandos | Python 3. Os extras, NumPy e SciPy; torch |
| 22 | Como funciona uma rede neural? | [`volumes/apoio-rede-neural`](volumes/apoio-rede-neural) | `python3 conferir.py 22` · comandos | Python 3. Os programas extras, torch |
| 23 | Do laboratório ao framework: PyTorch e MPS | [`volumes/apoio-pytorch`](volumes/apoio-pytorch) | `python3 conferir.py 23` · comandos | Python 3 e torch. A parte V, um Mac com chip da Apple |
| 24 | Redes para imagem e sequência | [`volumes/apoio-imagem-sequencia`](volumes/apoio-imagem-sequencia) | `python3 conferir.py 24` · comandos | Python 3. A parte IX, torch |
| 25 | Como funciona o reinforcement learning? | [`volumes/apoio-reforco`](volumes/apoio-reforco) | `python3 conferir.py 25` · comandos | Python 3. O extra, torch |
| 26 | Como funciona a geração de imagens? | [`volumes/apoio-geracao`](volumes/apoio-geracao) | `python3 conferir.py 26` · comandos | Python 3. Os extras, torch; um deles, também diffusers |

### Bloco F · Linguagem, agentes e segurança

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 27 | Como funciona um LLM? | [`volumes/apoio-llm`](volumes/apoio-llm) | `python3 conferir.py 27` · comandos | Python 3. O extra, torch e transformers |
| 28 | Um modelo de linguagem do zero | [`volumes/apoio-gpt`](volumes/apoio-gpt) | `python3 conferir.py 28` · comandos | Python 3, torch e NumPy |
| 29 | Embeddings e recuperação | [`volumes/apoio-busca`](volumes/apoio-busca) | `python3 conferir.py 29` · comandos | Python 3. Os extras, scikit-learn, sentence-transformers, transformers, Ollama e pyarrow |
| 30 | Do laboratório ao framework: Hugging Face | [`volumes/apoio-huggingface`](volumes/apoio-huggingface) | `python3 conferir.py 30` · comandos | Python 3, torch e transformers; peft em um comando; mlx-lm na pasta extras. Um download de 1,5 GB, uma vez |
| 31 | Modelos de linguagem no seu Mac | [`volumes/apoio-modelos-locais`](volumes/apoio-modelos-locais) | `python3 conferir.py 31` · comandos | Python 3, torch e transformers; o modelo do volume 30 no cache. Ollama, llama.cpp e MLX, só no Mac |
| 32 | Percepção aplicada: imagem e som | [`volumes/apoio-percepcao`](volumes/apoio-percepcao) | `python3 conferir.py 32` · comandos | Python 3, torch e transformers. Um download de cerca de 700 MB, uma vez. A câmera e o microfone, opencv-python e sounddevice |
| 33 | Aplicações com modelos de linguagem | [`volumes/apoio-aplicacoes`](volumes/apoio-aplicacoes) | `python3 conferir.py 33` · comandos | Python 3. A parte VII, uma chave de API da Anthropic ou o servidor local do volume 31 |
| 34 | Agentes de IA na prática | [`volumes/apoio-agentes`](volumes/apoio-agentes) | `python3 conferir.py 34` · comandos | Python 3. O modo com modelo, Ollama e qwen2.5:3b |
| 35 | Segurança de sistemas de IA | [`volumes/apoio-seguranca-ia`](volumes/apoio-seguranca-ia) | `python3 conferir.py 35` · comandos | Python 3. As respostas do modelo vêm gravadas |
| 36 | Modelos em produção | [`volumes/apoio-producao`](volumes/apoio-producao) | `python3 conferir.py 36` · comandos | Python 3, torch e transformers. Os modelos do volume 30 no cache |
| 37 | Governança de sistemas de IA em operação | [`volumes/apoio-governanca`](volumes/apoio-governanca) | `python3 conferir.py 37` · comandos | Python 3.8 ou superior |
| 38 | Projeto integrador: a feira de ponta a ponta | [`volumes/apoio-integrador`](volumes/apoio-integrador) | `python3 conferir.py 38` · comandos | Python 3.8 ou superior. O --local, o servidor do volume 31 |

### Bloco G · Outra forma de computar

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 39 | Como funciona um computador quântico? | [`volumes/apoio-quantica`](volumes/apoio-quantica) | `python3 conferir.py 39` · comandos | Python 3. O extra, Qiskit |

## Problemas abertos

Cada bloco tem um problema aberto, sem gabarito no volume. A tabela de [`problemas`](problemas) diz em que volume está cada um, e lá ficam as soluções comentadas.

## Fora do Mac

A série foi escrita para o Mac. O que muda no Linux está em [`LINUX.md`](LINUX.md).

## Erros

- Um erro se relata nas [Issues](https://github.com/JQCJr/serie-como-funciona/issues/new/choose), com o modelo **Relato de erro**.

## Versões e histórico

- [`VERSOES.md`](VERSOES.md): em que versões cada laboratório foi conferido.
- [`HISTORICO.md`](HISTORICO.md): a versão atual de cada volume e o que mudou em cada versão.

## Licença

- Textos, figuras e PDFs dos volumes: Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), no arquivo [`LICENCA-CONTEUDO.md`](LICENCA-CONTEUDO.md).
- Código dos laboratórios, das ferramentas e das soluções: licença MIT, no arquivo [`LICENSE`](LICENSE).
