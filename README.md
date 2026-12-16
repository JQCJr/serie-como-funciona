# Série Como funciona

Laboratórios, conferência e errata da **Série Como funciona**: 34 volumes ilustrados, do Terminal do Mac à computação quântica, e um Volume 0 que guia a leitura.

**Edição:** 1ª edição, dezembro de 2026.

Cada volume é um PDF com o laboratório anexado. Este repositório guarda os mesmos laboratórios, um por pasta, para quem não consegue abrir o anexo e para registrar as correções.

**Edição para ler no navegador:** https://jqcjr.github.io/serie-como-funciona/, com o texto dos 35 volumes, uma busca e os PDFs para baixar. Os arquivos do site estão na pasta [`docs`](docs).

## Como usar

1. Baixe o repositório: botão **Code**, depois **Download ZIP**, ou `git clone https://github.com/JQCJr/serie-como-funciona`.
2. Entre na pasta do volume, em `volumes/`, e leia o `LEIA-ME.txt`. Ele traz os comandos e as páginas do volume que os explicam.
3. Para conferir um volume contra o que foi impresso no PDF, rode, na pasta do repositório:

```
python3 conferir.py 18
```

A última linha diz quantas comparações deram resultado igual. Com `-v`, o programa mostra as diferenças. `python3 conferir.py todos` confere os 34 volumes, e `python3 conferir.py lista` mostra o modo de cada um.

A conferência tem três modos:

- **comandos:** o programa copia a pasta do volume para uma pasta temporária, roda os comandos das páginas e compara o que eles escrevem com o que escreveram na montagem do PDF.
- **script do shell:** nos volumes de Terminal, Git, redes e banco de dados, o programa roda o `verificar-guia.zsh` da pasta, que faz a mesma comparação com os comandos do shell. Usa o zsh do Mac.
- **arquivos e links:** no volume de HTML, as telas dependem do navegador. O programa confere que cada arquivo é o impresso no PDF e que os links entre as páginas levam a arquivos que existem.

O que varia de uma máquina para outra é tratado como nos próprios volumes:

- os comandos que só descrevem a máquina, como as versões do Python e do torch, não são comparados, e a linha final diz quantos foram deixados de lado;
- nos volumes 24, 26, 28 e 32, um número decimal que difere até 2 unidades na última casa impressa, ou 0,1% do valor, conta como igual dentro da tolerância; em notação científica, a última casa é a da mantissa (1e-07 em 4.8e-06); números abaixo de 0,000001 nos dois lados contam como zero; números inteiros, como contagens, precisam ser iguais;
- no volume 18, a página do scikit-learn explica um empate entre vizinhos, e os três valores que ele pode dar são aceitos.

Os laboratórios usam só a biblioteca padrão do Python, menos os dos volumes 24, 26, 28 e 32, que pedem o `torch` e, no 28 e no 32, também o `transformers`. A conferência desses quatro leva mais tempo e depende do que cada volume pede para instalar e baixar. O comando do volume 20 que usa o PyTorch é pulado se o `torch` não estiver instalado. O volume 29 confere a aplicação contra um simulador local; nenhum comando da conferência chama uma API paga.

## Os volumes

### Bloco A · Ferramentas

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 1 | Terminal no Mac | [`volumes/01-apoio-terminal`](volumes/01-apoio-terminal) | `python3 conferir.py 1` · script do shell | Terminal e zsh do macOS |
| 2 | Python do zero | [`volumes/02-apoio-python-zero`](volumes/02-apoio-python-zero) | `python3 conferir.py 2` · comandos | Python 3 |
| 3 | Python intermediário | [`volumes/03-apoio-python-intermediario`](volumes/03-apoio-python-intermediario) | `python3 conferir.py 3` · comandos | Python 3.10 ou superior |
| 4 | Git | [`volumes/04-apoio-git`](volumes/04-apoio-git) | `python3 conferir.py 4` · script do shell | git |

### Bloco B · Máquina

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 5 | Como funciona um computador? | [`volumes/05-apoio-computador`](volumes/05-apoio-computador) | `python3 conferir.py 5` · comandos | Python 3 |
| 6 | Eletrônica básica para IA | [`volumes/06-apoio-eletronica`](volumes/06-apoio-eletronica) | `python3 conferir.py 6` · comandos | Python 3 |
| 7 | Como funcionam a CPU e a GPU? | [`volumes/07-apoio-cpu-gpu`](volumes/07-apoio-cpu-gpu) | `python3 conferir.py 7` · comandos | Python 3 |
| 8 | Como funciona a memória de um computador? | [`volumes/08-apoio-memoria`](volumes/08-apoio-memoria) | `python3 conferir.py 8` · comandos | Python 3 |
| 9 | Do silício ao rack | [`volumes/09-apoio-silicio`](volumes/09-apoio-silicio) | `python3 conferir.py 9` · comandos | Python 3 |

### Bloco C · Rede, dados e segurança

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 10 | HTML do zero | [`volumes/10-apoio-html`](volumes/10-apoio-html) | `python3 conferir.py 10` · arquivos e links | Um navegador. A parte VII, Python 3 |
| 11 | Redes, HTTP e APIs | [`volumes/11-apoio-redes`](volumes/11-apoio-redes) | `python3 conferir.py 11` · script do shell | Python 3 e curl |
| 12 | Bancos de dados e SQL | [`volumes/12-apoio-bancos`](volumes/12-apoio-bancos) | `python3 conferir.py 12` · script do shell | Python 3 e sqlite3 |
| 13 | Como funciona a cibersegurança? | [`volumes/13-apoio-seguranca`](volumes/13-apoio-seguranca) | `python3 conferir.py 13` · comandos | Python 3 |

### Bloco D · Matemática

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 14 | Cálculo para machine learning | [`volumes/14-apoio-calculo`](volumes/14-apoio-calculo) | `python3 conferir.py 14` · comandos | Python 3.8 ou superior |
| 15 | Estatística para machine learning | [`volumes/15-apoio-estatistica`](volumes/15-apoio-estatistica) | `python3 conferir.py 15` · comandos | Python 3.8 ou superior |
| 16 | Matrizes e vetores para machine learning | [`volumes/16-apoio-matrizes`](volumes/16-apoio-matrizes) | `python3 conferir.py 16` · comandos | Python 3 |

### Bloco E · Aprendizado de máquina

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 17 | Dados para machine learning | [`volumes/17-feira-ml`](volumes/17-feira-ml) | `python3 conferir.py 17` · comandos | Python 3. A parte VIII, pandas e scikit-learn |
| 18 | Machine learning clássico | [`volumes/18-apoio-ml`](volumes/18-apoio-ml) | `python3 conferir.py 18` · comandos | Python 3. O programa extra, scikit-learn |
| 19 | Como funciona um sistema de recomendação? | [`volumes/19-apoio-recomendacao`](volumes/19-apoio-recomendacao) | `python3 conferir.py 19` · comandos | Python 3 |
| 20 | Como funciona uma rede neural? | [`volumes/20-apoio-rede-neural`](volumes/20-apoio-rede-neural) | `python3 conferir.py 20` · comandos | Python 3. O programa extra, PyTorch |
| 21 | Redes para imagem e sequência | [`volumes/21-apoio-imagem-sequencia`](volumes/21-apoio-imagem-sequencia) | `python3 conferir.py 21` · comandos | Python 3 |
| 22 | Como funciona o reinforcement learning? | [`volumes/22-apoio-reforco`](volumes/22-apoio-reforco) | `python3 conferir.py 22` · comandos | Python 3 |
| 23 | Como funciona a geração de imagens? | [`volumes/23-apoio-geracao`](volumes/23-apoio-geracao) | `python3 conferir.py 23` · comandos | Python 3 |
| 24 | Do laboratório ao framework: PyTorch e MPS | [`volumes/24-apoio-pytorch`](volumes/24-apoio-pytorch) | `python3 conferir.py 24` · comandos | Python 3 e torch. A parte V, um Mac com chip da Apple |

### Bloco F · Linguagem, agentes e segurança

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 25 | Como funciona um LLM? | [`volumes/25-apoio-llm`](volumes/25-apoio-llm) | `python3 conferir.py 25` · comandos | Python 3 |
| 26 | Um modelo de linguagem do zero | [`volumes/26-apoio-gpt`](volumes/26-apoio-gpt) | `python3 conferir.py 26` · comandos | Python 3, torch e NumPy |
| 27 | Embeddings e recuperação | [`volumes/27-apoio-busca`](volumes/27-apoio-busca) | `python3 conferir.py 27` · comandos | Python 3. Os extras, scikit-learn, sentence-transformers e Ollama |
| 28 | Do laboratório ao framework: Hugging Face | [`volumes/28-apoio-huggingface`](volumes/28-apoio-huggingface) | `python3 conferir.py 28` · comandos | Python 3, torch e transformers; peft em um comando. Um download de 1,5 GB, uma vez |
| 29 | Aplicações com modelos de linguagem | [`volumes/29-apoio-aplicacoes`](volumes/29-apoio-aplicacoes) | `python3 conferir.py 29` · comandos | Python 3. A parte VII, uma chave de API da Anthropic |
| 30 | Agentes de IA na prática | [`volumes/30-laboratorio-agentes`](volumes/30-laboratorio-agentes) | `python3 conferir.py 30` · comandos | Python 3. O modo com modelo, Ollama e qwen2.5:3b |
| 31 | Segurança de sistemas de IA | [`volumes/31-apoio-seguranca-ia`](volumes/31-apoio-seguranca-ia) | `python3 conferir.py 31` · comandos | Python 3. As respostas do modelo vêm gravadas |
| 32 | Modelos em produção | [`volumes/32-apoio-producao`](volumes/32-apoio-producao) | `python3 conferir.py 32` · comandos | Python 3, torch e transformers. Os modelos do volume 28 no cache |
| 33 | Projeto integrador: a feira de ponta a ponta | [`volumes/33-apoio-integrador`](volumes/33-apoio-integrador) | `python3 conferir.py 33` · comandos | Python 3.8 ou superior |

### Bloco G · Outra forma de computar

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 34 | Como funciona um computador quântico? | [`volumes/34-apoio-quantica`](volumes/34-apoio-quantica) | `python3 conferir.py 34` · comandos | Python 3 |

## Problemas abertos

O último volume de cada bloco termina com um problema aberto, sem gabarito no volume. As soluções comentadas estão em [`problemas`](problemas).

## Fora do Mac

A série foi escrita para o Mac. O que muda no Linux está em [`LINUX.md`](LINUX.md).

## Erros e revisão

- Um erro se relata nas [Issues](https://github.com/JQCJr/serie-como-funciona/issues/new/choose), com o modelo **Relato de erro**.
- Os volumes 25, 27 a 32 têm um roteiro de revisão técnica externa, na pasta [`revisao`](revisao), e um modelo de Issue para os achados.

## Versões e errata

- [`VERSOES.md`](VERSOES.md): em que versões cada laboratório foi conferido.
- [`ERRATA.md`](ERRATA.md): as correções publicadas depois da edição.

## Licença

- Textos, figuras e PDFs dos volumes: Creative Commons Atribuição 4.0 Internacional (CC BY 4.0), no arquivo [`LICENCA-CONTEUDO.md`](LICENCA-CONTEUDO.md).
- Código dos laboratórios, das ferramentas e das soluções: licença MIT, no arquivo [`LICENSE`](LICENSE).
