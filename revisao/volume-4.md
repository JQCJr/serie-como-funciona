# Revisão do volume 4 · Algoritmos e estruturas de dados

PDF: `04 - Algoritmos e estruturas de dados.pdf`, 55 páginas. Laboratório: `volumes/04-apoio-algoritmos`, conferência com `python3 conferir.py 4`.

## O que conferir

1. As 3 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que este volume é, e o que não é

- [ ] Tabela: O quê · Por que é preciso dizer
    - Os dados · O catalogo.py gera 20.000 títulos com uma semente fixa. Os nomes, preços e vendas são inventados.
    - O que se mede · O número de comparações, de multiplicações ou de itens movidos. É o que se repete em qualquer máquina, e o que a notação O resume.
    - O Python · As estruturas do Python, como dict, set e sorted, são escritas em C e são muito mais rápidas que as versões em Python do volume. O volume escreve as suas para contar os passos, não para substituí-las.
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, no Linux. Só a biblioteca padrão.
    - Repetição em um Mac · A repetição em um Mac ainda não foi feita: os 27 comandos rodaram só na máquina da montagem. O resultado entra no arquivo VERSOES.md do repositório.
    - Sorteios · Sementes fixas. O hash de textos do Python muda a cada execução; o volume usa uma função de dispersão própria, que não muda.

## Página 19 · O sorted do Python

- [ ] O sorted e o list.sort usam uma ordenação por intercalação que aproveita trechos que já estão em ordem, e é estável: itens empatados mantêm a ordem que tinham [2].
- [ ] Numa lista já em ordem, ou ao contrário, o sorted compara cada vizinho uma vez: n − 1.
- [ ] Em ordem de chegada, fica perto do limite log2(n!).
- [ ] A primeira coluna muda com a versão do Python: a forma de escolher o tamanho dos trechos ordenados por inserção mudou em 2025 [2].

Fontes citadas nesta página:

- [2] listsort.txt. https://github.com/python/cpython/blob/main/Objects/listsort.txt

## Página 25 · O set e o dict do Python

- [ ] Desde o Python 3.3, o hash de str e de bytes recebe um valor aleatório a cada execução, como defesa contra chaves escolhidas para colidir [5].
- [ ] Por isso o volume usa a FNV-1a: com ela, os baldes são os mesmos em toda execução, e as saídas podem ser conferidas.

Fontes citadas nesta página:

- [1] Time complexity of operations on built-in types. https://docs.python.org/3.15/builtins/time-complexity.html
- [5] PYTHONHASHSEED. https://docs.python.org/3/using/cmdline.html#envvar-PYTHONHASHSEED

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |