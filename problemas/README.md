# Problemas abertos

Cada bloco da série tem um problema aberto, na última página da Prática do volume da tabela abaixo. O volume traz só o enunciado. As soluções comentadas ficam aqui, uma pasta por bloco. No bloco E, o problema está no volume 23, e não no último do bloco: os volumes seguintes entraram depois.

Abra a solução depois de ter a sua. Os enunciados aceitam mais de uma resposta certa, e cada `SOLUCAO.md` termina dizendo quais outras escolhas também valem.

| Bloco | Volume | Problema | Para começar | Solução | Precisa de |
|---|---|---|---|---|---|
| A · Ferramentas | 5 | Uma agenda que aceita erros | `entrada/` | `SOLUCAO.md`, `solucao/` | Python, zsh, Git |
| B · Máquina | 10 | Servir um modelo de 7 bilhões de parâmetros | o enunciado | `SOLUCAO.md`, `servir.py` | Python |
| C · Rede, dados e segurança | 14 | O serviço da feira | `servico.py` | `SOLUCAO.md`, `servico_corrigido.py`, `atacar.py` | Python |
| D · Matemática | 17 | A mesma reta por três caminhos | `entrada/pontos.csv` | `SOLUCAO.md`, `reta.py` | Python |
| E · Aprendizado de máquina | 23 | Uma rede contra a árvore | `volumes/apoio-ml` | `SOLUCAO.md`, `mlp.py` | Python e PyTorch |
| F · Linguagem, agentes e segurança | 37 | O ponto cego | `volumes/apoio-governanca` | sem solução publicada: o volume explica por quê | Python |
| F · Linguagem, agentes e segurança | 38 | Uma ferramenta nova, um ataque novo | `volumes/apoio-integrador` | `SOLUCAO.md`, `estender.py` | Python |
| G · Outra forma de computar | 39 | Grover com três qubits | o enunciado | `SOLUCAO.md`, `grover.py` | Python |

"Python" quer dizer só a biblioteca padrão, versão 3.8 ou superior. Cada pasta com programa traz também a saída que ele imprimiu na máquina da montagem, em `saida.txt`.

## Como rodar

De dentro da pasta do bloco:

```
python3 servir.py          # bloco B
python3 atacar.py          # bloco C: sobe os dois serviços em 127.0.0.1 e os compara
python3 reta.py            # bloco D
python3 mlp.py             # bloco E: usa ../../volumes/apoio-ml
python3 estender.py        # bloco F: trabalha numa cópia de ../../volumes/apoio-integrador
python3 grover.py          # bloco G
```

No bloco A, a solução trabalha na pasta do projeto. Copie `solucao/` para uma pasta nova, ponha ali as três agendas de `entrada/` e rode `zsh atualizar.zsh`: o resumo sai com 7 atividades, duas linhas recusadas e código de saída 1. O `solucao/historico.sh` refaz o histórico do Git em uma pasta temporária.

## O serviço do bloco C

`servico.py` tem falhas de propósito. Rode-o só em 127.0.0.1, como ele já faz, e nunca com senhas reais.

## Erros

Um erro em uma solução se relata como qualquer outro, nas Issues do repositório.
