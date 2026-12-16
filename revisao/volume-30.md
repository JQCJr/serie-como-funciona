# Revisão do volume 30 · Agentes de IA na prática

PDF: `30 - Agentes de IA na pratica.pdf`, 121 páginas. Laboratório: `volumes/30-laboratorio-agentes`, conferência com `python3 conferir.py 30`.

## O que conferir

1. As 8 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que foi executado, e com quê

- [ ] Tabela: Seletor · O que é · Executado aqui?
    - Regras · A função por_regras, com condicionais escritas à mão. Determinística. · Sim. Todas as trilhas das partes II, III, V e VI.
    - Serviço de ensaio · Um programa do laboratório que imita a API do Ollama e responde com personas programadas. Não é um modelo de linguagem. · Sim. As trilhas e a medição da parte IV.
    - Modelo de linguagem · Um modelo local servido pelo Ollama, como qwen2.5:3b. · Em um Mac, com qwen2.5:3b, e repetido em outro. Só a tabela da página indicada no volume.
- [ ] Tabela: Afirmação do guia · Sustentação
    - O executor recusa propostas fora da tarefa, repetidas ou cedo demais · Executado, com regras e com o serviço de ensaio.
    - Os adaptadores montam pedidos no formato da documentação do Ollama · Conferido contra a documentação, o serviço de ensaio e o Ollama 0.40.22, que aceitou os dois modos.
    - Um modelo real varia a ordem das ações e às vezes erra · Medido com um modelo, em dois Macs: página indicada no volume. Para medir o seu: página indicada no volume.
- [ ] As trilhas com regras e com o serviço de ensaio foram obtidas no Linux, com Python 3.13, e repetidas com Python 3.8 a 3.12 e 3.15. Os 27 comandos conferidos foram repetidos em um Mac, com macOS 27 e Python 3.15, em dezembro de 2026, com saídas iguais, já com os comandos em inglês.

## Página 36 · Rode com um modelo local

- [ ] Se desejar usar o modelo de exemplo abaixo e ele ainda não estiver instalado, ollama pull qwen2.5:3b faz um download e requer espaço em disco.
- [ ] O adaptador envia um POST para 127.0.0.1:11434/api/chat, solicita uma resposta completa e usa temperatura zero.
- [ ] O adaptador usa espera de rede de 60 segundos.

## Página 41 · Qual dos dois modos usar?

- [ ] Um nome que o serviço não reconhece recebe HTTP 404, como um modelo não instalado, e o agente termina em erro_motor.

## Página 46 · O que um modelo real fez

- [ ] A medição da página anterior foi feita para este guia em dezembro de 2026: qwen2.5:3b, Ollama 0.40.22, em um Mac com macOS 27.
- [ ] Tabela: Caso · format, sem a frase final · format, como está · tools
    - demanda maior · 0/5 · 5/5 · 5/5
    - no limiar · 0/5 · 5/5 · 5/5
    - histórico ausente · 5/5 · 0/5 · 5/5
    - ID ausente · 5/5 · 5/5 · 5/5
    - estoque zero · 0/5 · 5/5 · 5/5
    - quantidade exata · 0/5 · 5/5 · 5/5
    - zero observado · 0/5 · 0/5 · 0/5
    - Total · 10/35 · 25/35 · 30/35
- [ ] Com modelo carregado, cada execução levou de 0,3 a 1,6 segundo.
- [ ] Todas as 40 execuções sem acerto terminaram em sem_progresso.

## Página 75 · Por que equipes de agentes falham

- [ ] Pesquisadores descreveram 14 modos de falha, em três grupos, e publicaram mais de 1.600 execuções anotadas de sete sistemas de vários agentes [13]:
- [ ] A taxonomia nasceu da leitura de cerca de 150 execuções.

Fontes citadas nesta página:

- [2] Building effective agents. https://www.anthropic.com/research/building-effective-agents
- [13] Why Do Multi-Agent LLM Systems Fail?. https://arxiv.org/abs/2503.13657

## Página 79 · ReAct, ferramentas e MCP

- [ ] O artigo da referência 3, de 2022, propôs intercalar raciocínio e ação em um modelo de linguagem: o modelo escreve o que pensa, propõe uma ação, recebe a observação e repete.

## Página 80 · Harness: o programa em volta do modelo

- [ ] Um texto de engenharia da Anthropic, de 2026, separa um agente em três componentes [11].

Fontes citadas nesta página:

- [11] Scaling Managed Agents: Decoupling the brain from the hands. https://www.anthropic.com/engineering/managed-agents

## Página 81 · O mesmo modelo, outro harness

- [ ] Tabela: Harness · Modelo · Casos certos
    - Structured output, sem a frase final · qwen2.5:3b · 10 de 35
    - Structured output, com a frase final · qwen2.5:3b · 25 de 35
    - Tool calling · qwen2.5:3b · 30 de 35
- [ ] Uma frase na instrução e a troca do modo de pedir levaram o mesmo modelo de 10 para 30 acertos.
- [ ] Um projeto público de avaliação de modelos de linguagem leva a palavra no nome, e reúne mais de 60 conjuntos de teste acadêmicos [12].
- [ ] Com o modelo seguinte, o comportamento sumiu, e os reinícios viraram peso morto [11].
- [ ] Existe porque o qwen2.5:3b não concluía sem ela.

Fontes citadas nesta página:

- [11] Scaling Managed Agents: Decoupling the brain from the hands. https://www.anthropic.com/engineering/managed-agents
- [12] Language Model Evaluation Harness. https://github.com/EleutherAI/lm-evaluation-harness

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |