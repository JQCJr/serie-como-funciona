# Revisão do volume 29 · Aplicações com modelos de linguagem

PDF: `29 - Aplicacoes com modelos de linguagem.pdf`, 50 páginas. Laboratório: `volumes/29-apoio-aplicacoes`, conferência com `python3 conferir.py 29`.

## O que conferir

1. As 5 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que este volume é, e o que não é

- [ ] Tabela: O quê · Por que é preciso dizer
    - O simulador · Imita a API e alguns comportamentos de um modelo com regras escritas à mão. Não é um modelo de linguagem. Os números das partes II a VI dizem como a aplicação reage a esses comportamentos.
    - Os preços · Os dos modelos simulados são inventados. Os de um fornecedor real estão na página indicada no volume, com a data em que foram conferidos.
    - A API · O formato do pedido segue a Messages API da Anthropic [1]. Outros fornecedores usam formatos parecidos; o cliente.py é o único arquivo que mudaria.
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, no Linux, com o simulador. Nenhum pedido a uma API real.
    - Repetição em um Mac · Repetido em 16 de dezembro de 2026, num Mac com Python 3.15.2, com o simulador: os 23 comandos comparados deram as mesmas saídas. Os pedidos à API real não foram feitos.
    - Sorteios · O simulador sorteia com uma semente tirada do próprio pedido: o mesmo pedido dá a mesma resposta.
- [ ] Agentes e ferramentas, que são o volume 30; ataques ao prompt, que são o volume 31; servir um modelo próprio, que é o volume 32; e streaming, cache de prompt e processamento em lote.

Fontes citadas nesta página:

- [1] Create a Message. https://platform.claude.com/docs/en/api/messages/create

## Página 18 · O esquema no pedido

- [ ] Com ele, a resposta sai em JSON válido que segue o esquema [2].
- [ ] A garantia vem de restringir a geração: a cada token, só são permitidos os que mantêm o texto dentro do que o esquema aceita [7].
- [ ] Tabela: Caso · Por quê
    - Resposta cortada · Se a resposta bate no max_tokens, o JSON fica incompleto. A página indicada no volume mostra isso.
    - Conteúdo errado · O esquema garante o formato, e não que a fonte ou o número estejam certos.
    - Recusa · O modelo pode recusar o pedido; a resposta então não segue o esquema [2].

Fontes citadas nesta página:

- [2] Structured outputs. https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- [7] Efficient Guided Generation for Large Language Models. https://arxiv.org/abs/2307.09702

## Página 36 · A chave e o pedido real

- [ ] O 429 diz que a conta passou de um limite; o 529, que o serviço está sobrecarregado [4].
- [ ] Nos dois, as linhas 59 a 65 do cliente.py tentam de novo duas vezes, com espera, e depois param com a mensagem do serviço.

Fontes citadas nesta página:

- [1] Create a Message. https://platform.claude.com/docs/en/api/messages/create
- [4] Errors. https://platform.claude.com/docs/en/api/errors

## Página 37 · Modelos e preços

- [ ] Dois modelos da Anthropic, com os preços por milhão de tokens conferidos em dezembro de 2026 [3].
- [ ] Tabela: Modelo, identificador na API · Entrada · Saída · Leitura de cache
    - Claude Haiku 5.5, claude-haiku-5-5 · US$ 0,10 · US$ 0,50 · US$ 0,01
    - Claude Sonnet 5.5, claude-sonnet-5-5 · US$ 2 · US$ 10 · US$ 0,10
- [ ] Tabela: Detalhe · O que diz
    - Prompt longo · No Haiku 5.5, os preços da tabela valem para pedidos de até 100 mil tokens de entrada. Acima disso, sobem para US$ 0,50 e US$ 2,50.
    - Lote · A API de lotes cobra metade, para pedidos que podem esperar a resposta.
    - Tokenizer · Os modelos a partir do Claude 4.7 usam um tokenizer que produz cerca de 30% mais tokens para o mesmo texto que o anterior.
- [ ] Com as contagens do simulador, 269 tokens de entrada e 29 de saída por pergunta, as 96 perguntas custariam cerca de meio centavo de dólar no Haiku 5.5 e oito centavos no Sonnet 5.5.

Fontes citadas nesta página:

- [3] Pricing. https://platform.claude.com/docs/en/about-claude/pricing

## Página 38 · O roteiro no Mac

- [ ] Tabela: Passo · O que faz
    - 1 · Põe a chave na sessão do Terminal; ela some quando a janela fecha.
    - 2 · Uma pergunta, para ver o pedido funcionar.
    - 3 · Os 48 casos de desenvolvimento, com o esquema.
    - 4 · O simulador contra o modelo real, caso a caso. Pede antes o avaliar.py --prompt v4 --schema, sem --real.
    - 5 · A medida final, uma vez.
- [ ] Repetido em 16 de dezembro de 2026, num Mac com Python 3.15.2, com o simulador: os 23 comandos comparados deram as mesmas saídas. Os pedidos à API real não foram feitos.

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |