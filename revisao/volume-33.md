# Revisão do volume 33 · Modelos em produção

PDF: `33 - Modelos em producao.pdf`, 83 páginas. Laboratório: `volumes/33-apoio-producao`, conferência com `python3 conferir.py 33`.

## O que conferir

1. As 4 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que este volume é, e o que não é

- [ ] Tabela: O quê · Por que é preciso dizer
    - O serviço · É escrito com o http.server, da biblioteca padrão. A documentação do Python não o recomenda para produção [1]. Serve para ver as peças; um serviço de verdade usa um servidor feito para isso, com as mesmas peças.
    - As medidas · Tempos, percentis e vazão dependem da máquina e do momento. As tabelas de tempo trazem a máquina da montagem, com 2 núcleos, e o Mac da edição. As proporções tendem a se repetir; os números, não.
    - A escala · Um classificador pequeno, em uma máquina. Serviços grandes repetem as mesmas questões em muitas máquinas ao mesmo tempo, e acrescentam outras.
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, torch 2.15 e transformers 5.27, no Linux, com 2 núcleos e sem GPU.
    - Repetição em um Mac · Repetido em um Mac com chip da Apple, com macOS 27, Python 3.15 e torch 2.15, em 15 de dezembro de 2026: os 11 comandos comparados das partes I a VI deram saídas iguais, e as medidas de tempo da CPU e da GPU estão na página indicada no volume. Os 9 comandos das partes VII a X, acrescentados depois, ainda não foram repetidos no Mac.
    - Sorteios · Semente 7, salvo indicação.

Fontes citadas nesta página:

- [1] http.server: HTTP servers. https://docs.python.org/3/library/http.server.html

## Página 36 · O contêiner

- [ ] Tabela: Trecho · O que faz
    - FROM python:3.13-slim · A imagem base: um Linux pequeno com Python. A etiqueta 3.13-slim pode apontar para outra imagem amanhã; o resumo, @sha256:…, não [10].
    - pip install -r · As bibliotecas com as versões de requisitos.txt.
    - comum.pasta(…, rede=True) · O MiniLM entra na imagem na construção. Ao servir, HF_HUB_OFFLINE=1 proíbe a rede.
    - COPY dist/servico-feira.zip · O mesmo pacote da página indicada no volume, conferido pelo resumo.
    - USER 1000 · O serviço não roda como administrador do contêiner.
    - --host 0.0.0.0 · Dentro do contêiner, o serviço precisa aceitar pedidos de fora dele. Fora do contêiner, o padrão continua 127.0.0.1.

Fontes citadas nesta página:

- [10] Building best practices. https://docs.docker.com/build/building/best-practices/

## Página 46 · O arquivo da esteira

- [ ] Tabela: Trecho · O que faz
    - on: [push, pull_request] · Roda a cada envio e a cada pedido de incorporação de mudanças.
    - runs-on: ubuntu-latest · Uma máquina Linux limpa, criada para a esteira e apagada depois.
    - setup-python · O Python 3.13 da montagem.
    - --extra-index-url · O torch sem CUDA: a esteira roda na CPU, e a versão com CUDA ocupa gigabytes.
    - modelo.py train e ci.py · Treina a cabeça, como o leitor faz na página indicada no volume, e roda os cinco passos.

## Página 68 · A conferência no Mac

- [ ] Num MacBook Pro com chip da Apple, Python 3.15 e torch 2.15, em 15 de dezembro de 2026: os 11 comandos comparados das partes I a VI deram saídas iguais às da montagem.
- [ ] Os 9 das partes VII a X ainda não foram repetidos no Mac.
- [ ] Tabela: Clientes, forma · p50 · p95 · p99 · Vazão · Batch médio
    - 1, um por vez · 4,6 · 4,9 · 5,0 · 218 · 1,0
    - 1, em batches · 12,6 · 13,5 · 13,9 · 80 · 1,0
    - 4, um por vez · 17,2 · 17,7 · 18,3 · 232 · 1,0
    - 4, em batches · 12,8 · 14,2 · 15,5 · 309 · 4,0
    - 16, um por vez · 68,9 · 70,6 · 71,2 · 231 · 1,0
    - 16, em batches · 16,7 · 18,2 · 19,0 · 966 · 16,0
- [ ] O padrão da página indicada no volume se repete com mais folga: com 16 clientes, os batches dão um p99 de 19 ms contra 71 ms e quatro vezes a vazão.
- [ ] Tabela: Medida · CPU do Mac · GPU, mps
    - Textos por segundo, batch de 1 · 246 · 202
    - Textos por segundo, batch de 256 · 1.622 · 6.358
    - Qwen: até o primeiro pedaço · 59 ms · 23 ms
    - Qwen: tokens por segundo depois dele · 59,2 · 152,2
    - Qwen: 48 tokens, KV cache ligado e desligado · não medido · 327 e 967 ms
- [ ] Com um texto por chamada, a GPU perde para a CPU; com 256, faz quase quatro vezes mais.
- [ ] É a varredura do volume 25: a GPU só compensa quando há trabalho para dividir.

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |