# Série Como funciona

Laboratórios, conferência e errata da **Série Como funciona**: 31 volumes ilustrados, do Terminal do Mac à computação quântica, e um Volume 0 que guia a leitura.

**Edição:** 1ª edição, dezembro de 2026.

Cada volume é um PDF com o laboratório anexado. Este repositório guarda os mesmos laboratórios, um por pasta, para quem não consegue abrir o anexo e para registrar as correções. Os PDFs não estão aqui.

## Como usar

1. Baixe o repositório: botão **Code**, depois **Download ZIP**, ou `git clone https://github.com/JQCJr/serie-como-funciona`.
2. Entre na pasta do volume, em `volumes/`, e leia o `LEIA-ME.txt`. Ele traz os comandos e as páginas do volume que os explicam.
3. Para conferir as saídas impressas em um volume, rode, na pasta do repositório:

```
python3 conferir.py 18
```

O programa copia a pasta do volume para uma pasta temporária, roda os comandos das páginas e compara com o que eles escreveram na montagem do PDF. A última linha diz quantos comandos deram saídas iguais. Com `-v`, mostra as diferenças. `python3 conferir.py lista` mostra os volumes que têm conferência.

Os laboratórios usam só a biblioteca padrão do Python, menos os dos volumes 23, 26 e 29, que pedem o `torch` e, no 26 e no 29, também o `transformers`. A conferência desses três leva mais tempo e depende do que cada volume pede para instalar e baixar.

## Os volumes

### Bloco A · Ferramentas

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 1 | Terminal no Mac | [`volumes/01-apoio-terminal`](volumes/01-apoio-terminal) | pelas saídas do PDF | Terminal e zsh do macOS |
| 2 | Python do zero | [`volumes/02-apoio-python-zero`](volumes/02-apoio-python-zero) | `python3 conferir.py 2` | Python 3 |
| 3 | Python intermediário | [`volumes/03-apoio-python-intermediario`](volumes/03-apoio-python-intermediario) | `python3 conferir.py 3` | Python 3.10 ou superior |
| 4 | Git | [`volumes/04-apoio-git`](volumes/04-apoio-git) | pelas saídas do PDF | git |

### Bloco B · Máquina

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 5 | Como funciona um computador? | [`volumes/05-apoio-computador`](volumes/05-apoio-computador) | pelas saídas do PDF | Python 3 |
| 6 | Eletrônica básica para IA | [`volumes/06-apoio-eletronica`](volumes/06-apoio-eletronica) | pelas saídas do PDF | Python 3 |
| 7 | Como funcionam a CPU e a GPU? | [`volumes/07-apoio-cpu-gpu`](volumes/07-apoio-cpu-gpu) | pelas saídas do PDF | Python 3 |
| 8 | Como funciona a memória de um computador? | [`volumes/08-apoio-memoria`](volumes/08-apoio-memoria) | pelas saídas do PDF | Python 3 |
| 9 | Do silício ao rack | [`volumes/09-apoio-silicio`](volumes/09-apoio-silicio) | pelas saídas do PDF | Python 3 |

### Bloco C · Rede, dados e segurança

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 10 | HTML do zero | [`volumes/10-apoio-html`](volumes/10-apoio-html) | pelas saídas do PDF | Um navegador. A parte VII, Python 3 |
| 11 | Redes, HTTP e APIs | [`volumes/11-apoio-redes`](volumes/11-apoio-redes) | pelas saídas do PDF | Python 3 e curl |
| 12 | Bancos de dados e SQL | [`volumes/12-apoio-bancos`](volumes/12-apoio-bancos) | pelas saídas do PDF | Python 3 e sqlite3 |
| 13 | Como funciona a cibersegurança? | [`volumes/13-apoio-seguranca`](volumes/13-apoio-seguranca) | `python3 conferir.py 13` | Python 3 |

### Bloco D · Matemática

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 14 | Cálculo para machine learning | [`volumes/14-apoio-calculo`](volumes/14-apoio-calculo) | pelas saídas do PDF | Python 3.8 ou superior |
| 15 | Estatística para machine learning | [`volumes/15-apoio-estatistica`](volumes/15-apoio-estatistica) | pelas saídas do PDF | Python 3.8 ou superior |
| 16 | Matrizes e vetores para machine learning | [`volumes/16-apoio-matrizes`](volumes/16-apoio-matrizes) | pelas saídas do PDF | Python 3 |

### Bloco E · Aprendizado de máquina

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 17 | Dados para machine learning | [`volumes/17-feira-ml`](volumes/17-feira-ml) | `python3 conferir.py 17` e `conferir.py` da pasta | Python 3. A parte VIII, pandas e scikit-learn |
| 18 | Machine learning clássico | [`volumes/18-apoio-ml`](volumes/18-apoio-ml) | `python3 conferir.py 18` | Python 3. O programa extra, scikit-learn |
| 19 | Como funciona uma rede neural? | [`volumes/19-apoio-rede-neural`](volumes/19-apoio-rede-neural) | pelas saídas do PDF | Python 3. O programa extra, PyTorch |
| 20 | Redes para imagem e sequência | [`volumes/20-apoio-imagem-sequencia`](volumes/20-apoio-imagem-sequencia) | `python3 conferir.py 20` e `conferir.py` da pasta | Python 3 |
| 21 | Como funciona o reinforcement learning? | [`volumes/21-apoio-reforco`](volumes/21-apoio-reforco) | `python3 conferir.py 21` e `conferir.py` da pasta | Python 3 |
| 22 | Como funciona a geração de imagens? | [`volumes/22-apoio-geracao`](volumes/22-apoio-geracao) | `python3 conferir.py 22` e `conferir.py` da pasta | Python 3 |
| 23 | Do laboratório ao framework: PyTorch e MPS | [`volumes/23-apoio-pytorch`](volumes/23-apoio-pytorch) | `python3 conferir.py 23` e `conferir.py` da pasta | Python 3 e torch. A parte V, um Mac com chip da Apple |

### Bloco F · Linguagem, agentes e segurança

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 24 | Como funciona um LLM? | [`volumes/24-apoio-llm`](volumes/24-apoio-llm) | pelas saídas do PDF | Python 3 |
| 25 | Embeddings e recuperação | [`volumes/25-apoio-busca`](volumes/25-apoio-busca) | `python3 conferir.py 25` | Python 3. Os extras, scikit-learn, sentence-transformers e Ollama |
| 26 | Do laboratório ao framework: Hugging Face | [`volumes/26-apoio-huggingface`](volumes/26-apoio-huggingface) | `python3 conferir.py 26` e `conferir.py` da pasta | Python 3, torch e transformers; peft em um comando. Um download de 1,5 GB, uma vez |
| 27 | Agentes de IA na prática | [`volumes/27-laboratorio-agentes`](volumes/27-laboratorio-agentes) | `python3 conferir.py 27` | Python 3. O modo com modelo, Ollama e qwen2.5:3b |
| 28 | Segurança de sistemas de IA | [`volumes/28-apoio-seguranca-ia`](volumes/28-apoio-seguranca-ia) | `python3 conferir.py 28` | Python 3. As respostas do modelo vêm gravadas |
| 29 | Modelos em produção | [`volumes/29-apoio-producao`](volumes/29-apoio-producao) | `python3 conferir.py 29` e `conferir.py` da pasta | Python 3, torch e transformers. Os modelos do volume 26 no cache |
| 30 | Projeto integrador: a feira de ponta a ponta | [`volumes/30-apoio-integrador`](volumes/30-apoio-integrador) | `python3 conferir.py 30` e `conferir.py` da pasta | Python 3.8 ou superior |

### Bloco G · Outra forma de computar

| Nº | Volume | Pasta | Conferência | O que o laboratório pede |
|---|---|---|---|---|
| 31 | Como funciona um computador quântico? | [`volumes/31-apoio-quantica`](volumes/31-apoio-quantica) | `python3 conferir.py 31` e `conferir.py` da pasta | Python 3 |

Nos volumes marcados "pelas saídas do PDF", os comandos e as saídas estão impressos nas páginas, e a conferência é feita comparando as duas coisas. Alguns desses volumes usam o Terminal, o git, o navegador ou o sqlite3, e não só o Python.

## Versões e errata

- [`VERSOES.md`](VERSOES.md): em que versões cada laboratório foi conferido.
- [`ERRATA.md`](ERRATA.md): as correções publicadas depois da edição.

## Licença

O código dos laboratórios está sob a licença MIT, no arquivo [`LICENSE`](LICENSE). Os PDFs, os textos e as figuras dos volumes não fazem parte desta licença.
