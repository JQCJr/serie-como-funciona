# Revisão técnica externa

Os volumes 26 e 28 a 33 tratam de modelos de linguagem, busca, aplicações, agentes, segurança e produção, os assuntos da série que mais mudam. O volume 4 entra pelas páginas que dependem da versão do Python. Esta pasta organiza uma revisão por especialistas de fora: um roteiro por volume, com o que conferir, as afirmações datadas, as fontes e um formulário de achados.

## Como revisar

1. Escolha um volume na tabela e abra o roteiro e o PDF.
2. Confira as afirmações listadas. Elas estão nas páginas com a marca "Conferido em dezembro de 2026", e foram extraídas do texto-fonte por um programa: são as frases e tabelas com números, datas ou versões.
3. Leia também o resto do volume com olhos de especialista. Um erro conceitual ou uma afirmação geral que deixou de valer, sem marca de data, é o achado mais útil.
4. Registre cada achado na tabela do fim do roteiro ou em uma Issue com o modelo **Achado de revisão**. Diga a página, a afirmação como está, o que mudou e a fonte, com a data em que foi consultada.

Não é preciso revisar as saídas do laboratório: `python3 conferir.py` as compara com as do PDF. Uma diferença que ele aponte é um achado.

## Os roteiros

| Volume | Título | Roteiro | Páginas datadas | Itens | Fontes |
|---|---|---|---|---|---|
| 4 | Algoritmos e estruturas de dados | [`volume-4.md`](volume-4.md) | 4, 19, 25 | 8 | 3 |
| 26 | Como funciona um LLM? | [`volume-26.md`](volume-26.md) | 4, 38, 45, 62, 64, 65 | 22 | 14 |
| 28 | Embeddings e recuperação | [`volume-28.md`](volume-28.md) | 4, 31, 33, 63, 64 | 23 | 9 |
| 29 | Do laboratório ao framework: Hugging Face | [`volume-29.md`](volume-29.md) | 4, 7, 47 | 13 | 1 |
| 30 | Aplicações com modelos de linguagem | [`volume-30.md`](volume-30.md) | 4, 18, 36, 37, 38 | 14 | 5 |
| 31 | Agentes de IA na prática | [`volume-31.md`](volume-31.md) | 4, 36, 41, 46, 75, 79, 80, 81 | 20 | 4 |
| 32 | Segurança de sistemas de IA | [`volume-32.md`](volume-32.md) | 4, 8, 9, 16, 42, 64, 66 | 28 | 8 |
| 33 | Modelos em produção | [`volume-33.md`](volume-33.md) | 4, 36, 46, 68 | 11 | 2 |

## O que acontece com um achado

Um achado confirmado entra no `ERRATA.md`, com o volume, a página e o que mudou, e na edição seguinte vai para o volume corrigido.

Os roteiros são gerados a partir do texto-fonte e dos PDFs da edição; os números de página são os da 1ª edição, dezembro de 2026.
