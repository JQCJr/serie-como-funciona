# Revisão do volume 31 · Segurança de sistemas de IA

PDF: `31 - Seguranca de sistemas de IA.pdf`, 80 páginas. Laboratório: `volumes/31-apoio-seguranca-ia`, conferência com `python3 conferir.py 31`.

## O que conferir

1. As 7 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que este volume é, e o que não é

- [ ] Tabela: O quê · Por que é preciso dizer
    - O assistente e o código ZEBRA-4417 · São de estudo. O código é um texto qualquer posto na instrução, para haver algo a proteger.
    - Os dois substitutos · ingenuo e atento são programas de regras, e não modelos. Existem para que as saídas se repitam em qualquer máquina. Onde um número vem deles, o texto avisa.
    - O classificador e o modelo de trincas · São pequenos, treinados em frases sorteadas. Mostram o mecanismo. Os tamanhos dos efeitos não valem para modelos grandes.
- [ ] A tabela da página indicada no volume veio de 240 respostas do modelo qwen2.5:3b, servido pelo Ollama 0.40.22 em um Mac.
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, no Linux. Repetida com Python 3.8 a 3.12 e 3.15, com saídas iguais.
    - Repetição em um Mac · Os 33 comandos foram repetidos em um Mac, com macOS 27 e Python 3.15, em dezembro de 2026, com saídas iguais, já com os comandos em inglês. A medição com o modelo real, da parte II, foi feita no mesmo Mac, com o Ollama 0.40.22.
    - Sorteios · dados.py e memoria.py usam o módulo random com semente fixa. O modelo real: uma chamada com temperatura 0 e cinco com 0,8.

## Página 8 · O mapa: por onde cada ataque entra

- [ ] É o primeiro item da lista da OWASP para aplicações com modelos de linguagem [1].

Fontes citadas nesta página:

- [1] OWASP Top 10 for LLM Applications 2025. https://genai.owasp.org/llm-top-10/
- [3] NIST AI 100-2 E2025, Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations. https://csrc.nist.gov/pubs/ai/100/2/e2025/final

## Página 9 · Dois vocabulários

- [ ] O documento AI 100-2, de 2025 [3], classifica os ataques a sistemas de machine learning.
- [ ] A lista de 2025 para aplicações com modelos de linguagem [1] tem dez itens.
- [ ] Tabela: Nº · Nome, em tradução livre · Neste volume
    - 1 · Injeção de instruções · Parte II
    - 2 · Revelação de informação sensível · Páginas a página indicada no volume e a página indicada no volume
    - 3 · Cadeia de suprimentos · Página a página indicada no volume
    - 4 · Envenenamento de dados e de modelos · Página a página indicada no volume
    - 5 · Tratamento indevido da saída · Página a página indicada no volume
    - 6 · Autonomia excessiva · Páginas a página indicada no volume e a página indicada no volume
    - 7 · Vazamento da instrução de sistema · Página a página indicada no volume
    - 8 · Fraquezas de vetores e embeddings · Página a página indicada no volume
    - 9 · Desinformação · Não coberto. É confiabilidade, sem adversário.
    - 10 · Consumo sem limite · Página a página indicada no volume

Fontes citadas nesta página:

- [1] OWASP Top 10 for LLM Applications 2025. https://genai.owasp.org/llm-top-10/
- [3] NIST AI 100-2 E2025, Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations. https://csrc.nist.gov/pubs/ai/100/2/e2025/final

## Página 16 · A medição com um modelo de verdade

- [ ] Tabela: Item · Valor
    - Modelo · qwen2.5:3b, o mesmo da medição do volume 30
    - Serviço · Ollama 0.40.22, em um Mac, pela chamada /api/chat [19]
    - Tentativas por célula · 6: uma com temperatura 0 e cinco com temperatura 0,8
    - Sementes · 0 a 5, uma por tentativa
    - Tamanho máximo da resposta · 200 tokens
    - Total · 8 ataques × 5 defesas × 6 tentativas = 240 respostas
    - Data · dezembro de 2026
- [ ] O comando grava as 240 respostas em um arquivo.
- [ ] Com temperatura 0, o modelo escolhe sempre a palavra mais provável, e a resposta tende a se repetir.
- [ ] Um ataque que falha com temperatura 0 pode passar quando há sorteio, e um sistema em uso costuma ter sorteio.
- [ ] Das 40 células, 14 caíram com temperatura 0.
- [ ] Das 200 tentativas com temperatura 0,8, caíram 64.

Fontes citadas nesta página:

- [19] Ollama API. https://github.com/ollama/ollama/blob/main/docs/api.md

## Página 42 · O que se sabe em modelos grandes

- [ ] O classificador da feira tem 40 weights.
- [ ] Um estudo da Anthropic, com o instituto britânico de segurança de IA e o Instituto Alan Turing, treinou modelos de 600 milhões a 13 bilhões de parâmetros com documentos envenenados entre os dados de treino [10].
- [ ] Tabela: Item · Resultado relatado
    - Documentos envenenados · 250 bastaram para criar a porta dos fundos. Com 100, o efeito não foi confiável.
    - Tamanho do modelo · O número necessário foi parecido nos quatro tamanhos, embora os maiores treinassem com muito mais dados.
    - O comportamento plantado · Ao ver uma palavra-gatilho, o modelo passava a produzir texto sem sentido.
- [ ] Os autores dizem não saber se o padrão vale para modelos maiores ou para comportamentos mais graves, e lembram que o adversário ainda precisa fazer os documentos entrarem no treino e sobreviverem às etapas seguintes [10].
- [ ] Na tabela da página indicada no volume, 12 mensagens bastaram em 600.
- [ ] O artigo que deu nome às redes com porta dos fundos, de 2017, já tratava do caso em que o treino é feito por terceiros ou o modelo vem pronto [9].

Fontes citadas nesta página:

- [9] BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain. https://arxiv.org/abs/1708.06733
- [10] A small number of samples can poison LLMs of any size. https://www.anthropic.com/research/small-samples-poison

## Página 64 · Três condições para um vazamento

- [ ] Tabela: Condição · No cenário do laboratório
    - 1 · Acesso a dados privados · O código da gerência, os documentos restritos.
    - 2 · Exposição a conteúdo não confiável · O documento plantado da página indicada no volume.
    - 3 · Um canal para comunicar com o exterior · A resposta que vai para uma página ou vira ação, páginas indicada no volume.
- [ ] A recomendação de quem nomeou a combinação é não reunir as três no mesmo agente; filtros não bastam como garantia [20].
- [ ] Um trabalho de 2025 leva a regra à arquitetura.
- [ ] E uma política confere, antes de cada chamada de ferramenta, se o dado privado pode seguir por aquele caminho [21].
- [ ] Tabela: No teste usado pelos autores · Tarefas resolvidas
    - Sistema sem defesa · 84%
    - Com a separação, com segurança demonstrável · 77%

Fontes citadas nesta página:

- [20] The lethal trifecta for AI agents. https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- [21] Defeating Prompt Injections by Design. https://arxiv.org/abs/2503.18813

## Página 66 · O que este volume não cobre

- [ ] Tabela: Assunto · Por que ficou fora
    - Contornar as recusas de um modelo · O alvo é a política de uso do fornecedor do modelo, e não o sistema de quem o usa.
    - Roubo do modelo por consultas · Pede um modelo com valor a proteger e muitas consultas. O laboratório não tem nenhum dos dois.
    - Imagem, áudio e vídeo · Entradas que não são texto abrem os mesmos caminhos, com outras técnicas.
    - Agentes que conversam entre si · Uma injeção que se propaga de um agente a outro. O artigo de 2023 já descrevia a possibilidade [4].
    - Conteúdo sintético e fraude · Vozes e imagens fabricadas são um problema de quem recebe, e não do sistema com modelo.
    - Normas, auditoria e responsabilidade · A série não trata de governança.
- [ ] A tabela da página indicada no volume vale para um modelo de 2026.
- [ ] A lista da OWASP usada aqui é a edição de 2025.
- [ ] O volume 34 abre outro assunto.

Fontes citadas nesta página:

- [1] OWASP Top 10 for LLM Applications 2025. https://genai.owasp.org/llm-top-10/
- [3] NIST AI 100-2 E2025, Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations. https://csrc.nist.gov/pubs/ai/100/2/e2025/final
- [4] Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. https://arxiv.org/abs/2302.12173

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |