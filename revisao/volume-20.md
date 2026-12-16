# Revisão do volume 20 · Séries temporais e previsão

PDF: `20 - Series temporais e previsao.pdf`, 51 páginas. Laboratório: `volumes/20-apoio-series`, conferência com `python3 conferir.py 20`.

## O que conferir

1. As 2 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que este volume é, e o que não é

- [ ] Tabela: O quê · Por que é preciso dizer
    - Os dados · As vendas da livraria são geradas por vendas.py: tendência, dia da semana, época do ano, feriados, a semana da feira, a Black Friday, um canal novo e ruído. Nenhum número vem de uma loja real.
    - Os feriados · Os nacionais de data fixa [7, 8] e quatro datas móveis que o gerador trata como feriado: as duas de carnaval, a Sexta-feira Santa e Corpus Christi. Feriados estaduais e municipais ficam de fora, como o de 11 de junho de 2026 nos avisos da feira do volume 29.
    - Os modelos · Escritos à mão, com a biblioteca padrão, para que cada conta possa ser lida. Bibliotecas de previsão fazem o mesmo com mais opções [1].
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, no Linux.
    - Repetição em um Mac · A repetição em um Mac ainda não foi feita: os 21 comandos rodaram só na máquina da montagem. O resultado entra no arquivo VERSOES.md do repositório.
    - Sorteios · Só random(), com semente 20, e a normal calculada por Box-Muller: a mesma série em qualquer versão do Python.

Fontes citadas nesta página:

- [1] Forecasting: Principles and Practice, 3ª edição. https://otexts.com/fpp3/
- [7] Lei nº 662, de 6 de abril de 1949, com as alterações posteriores. https://www.planalto.gov.br/ccivil_03/leis/l0662.htm
- [8] Lei nº 14.759, de 21 de dezembro de 2023. https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14759.htm

## Página 11 · Os dias que fogem da regra

- [ ] Feriados vendem menos; a semana da feira e a Black Friday vendem muito mais; e, a partir de 3 de agosto de 2026, um marketplace passa a vender os livros da livraria.

Fontes citadas nesta página:

- [7] Lei nº 662, de 6 de abril de 1949, com as alterações posteriores. https://www.planalto.gov.br/ccivil_03/leis/l0662.htm
- [8] Lei nº 14.759, de 21 de dezembro de 2023. https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14759.htm

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |