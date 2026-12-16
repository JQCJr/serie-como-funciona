# Revisão do volume 25 · Como funciona um LLM?

PDF: `25 - Como funciona um LLM.pdf`, 116 páginas. Laboratório: `volumes/25-apoio-llm`, conferência com `python3 conferir.py 25`.

## O que conferir

1. As 6 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que foi conferido, e onde

- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, no Linux. Repetida com Python 3.8 a 3.12 e 3.15, com saídas iguais.
    - Repetição em um Mac · Repetida em um Mac, com macOS 27 e Python 3.15, em dezembro de 2026, com saída igual.
    - Fontes · Reabertas em 14 de dezembro de 2026 e comparadas com as frases que as citam.
- [ ] A saída do laboratório foi obtida no Linux, com Python 3.13, e repetida com Python 3.8 a 3.12 e 3.15. Repetida em um Mac, com macOS 27 e Python 3.15, em dezembro de 2026, com saída igual. Os números das páginas sobre o artigo de 2017 foram conferidos no texto integral do artigo [1].
- [ ] Em 14 de dezembro de 2026, as fontes foram reabertas e comparadas com as frases que as citam, e da 20 foi lido só um trecho, por uma busca.
- [ ] Na maioria, foi lido o resumo; os trabalhos 6, 34, 53 e 56 a 59 foram abertos no texto integral.
- [ ] As dimensões do Llama 3 vêm de cópias públicas do arquivo de configuração, e não do cartão [39].

Fontes citadas nesta página:

- [1] Attention Is All You Need. https://arxiv.org/abs/1706.03762
- [39] Llama 3 8B · cartão do modelo. https://huggingface.co/meta-llama/Meta-Llama-3-8B

## Página 38 · Modelos treinados para raciocinar

- [ ] Desde o fim de 2024, há modelos treinados para isso: aprendem, por tentativa e reward (recompensa), a gastar mais cálculo antes de responder.
- [ ] É o reinforcement learning do volume 22, com o texto gerado no lugar das jogadas.
- [ ] Um trabalho de 2025 relata que a capacidade de raciocinar pode ser incentivada só com esse tipo de treino, sem exemplos de raciocínio escritos por pessoas, e que surgem comportamentos como rever o próprio passo e conferir o resultado [51].
- [ ] Um estudo de 2024 comparou as duas e relata que, em problemas nos quais o modelo menor já tem algum sucesso, o cálculo extra na resposta pode superar um modelo 14 vezes maior, com o mesmo total de operações [52].
- [ ] O volume 30 mostra duas medições sobre isso.

Fontes citadas nesta página:

- [51] DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning. https://arxiv.org/abs/2501.12948
- [52] Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters. https://arxiv.org/abs/2408.03314

## Página 45 · Placar público ou prova própria?

- [ ] Um trabalho de 2023 registra que isso faz o modelo parecer melhor que os não contaminados naquela prova, e que a extensão do problema é desconhecida, por ser difícil de medir [50].
- [ ] O volume 30 mostra quantos casos uma prova precisa ter para distinguir dois candidatos.

Fontes citadas nesta página:

- [18] Holistic Evaluation of Language Models. https://arxiv.org/abs/2211.09110
- [50] NLP Evaluation in Trouble: On the Need to Measure LLM Data Contamination for Each Benchmark. https://arxiv.org/abs/2310.18018

## Página 62 · O que mudou desde 2017, e o que ficou

- [ ] O artigo aumenta a learning rate aos poucos nos primeiros 4.000 passos e depois a reduz [1].
- [ ] Um trabalho de 2020 explicou a necessidade desse warmup (aquecimento): com a normalização depois de cada sublayer, os gradientes perto da saída são grandes no início do treino, e uma taxa alta o desestabiliza.
- [ ] Com a normalização antes, os gradientes se comportam bem e o warmup pode ser dispensado [47].
- [ ] Que os senos permitissem lidar com textos mais longos aparece como possibilidade, e não como experimento [1].

Fontes citadas nesta página:

- [1] Attention Is All You Need. https://arxiv.org/abs/1706.03762
- [11] RoFormer: Enhanced Transformer with Rotary Position Embedding. https://arxiv.org/abs/2104.09864
- [21] Root Mean Square Layer Normalization. https://arxiv.org/abs/1910.07467
- [47] On Layer Normalization in the Transformer Architecture. https://arxiv.org/abs/2002.04745

## Página 64 · Depois da atenção

- [ ] Tabela: Nome · Ideia · O que os autores relatam
    - RWKV, 2023 · Uma rede recorrente que pode ser treinada em paralelo, como um Transformer, e usada passo a passo, com cálculo e memória constantes por token. · Modelos de até 14 bilhões de parâmetros, com desempenho no nível de Transformers do mesmo tamanho [62].
    - Mamba, 2023 · Um modelo de espaço de estados: um resumo do que já foi lido, atualizado a cada token por regras que dependem do próprio token. Sem atenção. · Custo linear no tamanho da sequência, vazão cerca de 5 vezes maior na geração e um modelo de 3 bilhões que supera Transformers do mesmo tamanho [63].
    - Jamba, 2024 · Um híbrido: layers de atenção intercaladas com layers do Mamba, e mixture of experts em parte delas. · Contexto de até 256 mil tokens, com menos memória que um Transformer comum [64].
- [ ] A rede recorrente do volume 21 guardava o passado em um vetor de tamanho fixo, e o começo do texto se perdia.

Fontes citadas nesta página:

- [62] RWKV: Reinventing RNNs for the Transformer Era. https://arxiv.org/abs/2305.13048
- [63] Mamba: Linear-Time Sequence Modeling with Selective State Spaces. https://arxiv.org/abs/2312.00752
- [64] Jamba: A Hybrid Transformer-Mamba Language Model. https://arxiv.org/abs/2403.19887

## Página 65 · Capacidades que surgem com a escala?

- [ ] Um trabalho de 2022 chamou de emergente a capacidade ausente nos modelos menores e presente nos maiores, que não se prevê prolongando a curva dos menores [65].
- [ ] Outro, de 2023, respondeu que parte desses saltos vem da medida escolhida: medidas de tudo ou nada produzem degraus, e medidas contínuas mostram melhora gradual [66].
- [ ] Tabela: Acerto por token · 50% · 70% · 80% · 90% · 95% · 99%
    - Resposta de 10 tokens toda certa · 0,1% · 2,8% · 10,7% · 34,9% · 59,9% · 90,4%
- [ ] A segunda linha é a primeira elevada a 10.

Fontes citadas nesta página:

- [65] Emergent Abilities of Large Language Models. https://arxiv.org/abs/2206.07682
- [66] Are Emergent Abilities of Large Language Models a Mirage?. https://arxiv.org/abs/2304.15004

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |