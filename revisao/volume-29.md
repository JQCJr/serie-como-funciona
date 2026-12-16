# Revisão do volume 29 · Embeddings e recuperação

PDF: `29 - Embeddings e recuperacao.pdf`, 88 páginas. Laboratório: `volumes/29-apoio-busca`, conferência com `python3 conferir.py 29`.

## O que conferir

1. As 5 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que foi conferido, e onde

- [ ] Tabela: O quê · Por que é preciso dizer
    - O acervo · Os 50 chunks foram escritos para este volume. São curtos e limpos. Documentos reais têm tabelas, repetições e erros.
    - As perguntas · As 36 perguntas e seu gabarito também. Um terço usa as palavras dos documentos, um terço usa outras, um terço pede nomes ou códigos.
    - O texto de treino dos vetores · Um modelo real aprende vetores em bilhões de palavras. Aqui, 3000 frases são montadas por moldes em que sinônimos ocupam o mesmo lugar. A página indicada no volume mostra os moldes.
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, no Linux. Repetida com Python 3.8 a 3.12 e 3.15, no Linux, com saídas iguais.
    - Pasta extras · com_sklearn.py rodou com scikit-learn 1.9.1. com_sbert.py rodou uma vez, com sentence-transformers 6.3, e sua saída está na página indicada no volume. com_modelo.py rodou uma vez, em um Mac, com o Ollama, e o resultado está na página indicada no volume.
    - Repetição em um Mac · Repetido em um Mac, com macOS 27 e Python 3.15, em dezembro de 2026: os 34 comandos, já em inglês, deram saídas iguais, incluídos o do scikit-learn e o do modelo real. Os seis comandos da parte VIII, acrescentados depois, ainda não foram repetidos no Mac.

## Página 31 · O que um modelo real faz diferente

- [ ] Tabela: Neste volume · Em um modelo de embeddings atual
    - O texto de treino · 3000 frases de moldes · Bilhões de palavras de texto real
    - O vetor de uma palavra · Um só, fixo · Um para cada ocorrência, calculado a partir da frase inteira
    - O vetor de um texto · Média dos vetores das palavras · Saída de uma rede que lê o texto em ordem
- [ ] Os que dependem da frase chamam-se contextuais [6].
- [ ] Um trabalho de 2019 adaptou um modelo de linguagem para produzir vetores de frases comparáveis pelo cosseno [9].
- [ ] Outro, de 2020, treinou um codificador com pares de pergunta e chunk e superou o BM25 em vários conjuntos de perguntas [10].
- [ ] Um segundo programa, extras/com_modelo.py, pede os vetores a um modelo servido pelo Ollama, pelo endereço /api/embed [18].
- [ ] Rodou em um Mac, com o Ollama 0.40.22 e o modelo nomic-embed-text, de 768 coordenadas.
- [ ] Acertou as 12 perguntas com as mesmas palavras, 4 das 14 com outras palavras e 9 das 10 com nome ou código.
- [ ] O programa enviou os textos sem os prefixos de tarefa que a ficha do modelo exige, e a ficha traz só o inglês como idioma [21].

Fontes citadas nesta página:

- [6] Embeddings. https://web.stanford.edu/~jurafsky/slp3/5.pdf
- [8] Efficient Estimation of Word Representations in Vector Space. https://arxiv.org/abs/1301.3781
- [9] Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. https://arxiv.org/abs/1908.10084
- [10] Dense Passage Retrieval for Open-Domain Question Answering. https://arxiv.org/abs/2004.04906
- [18] Generate embeddings. https://docs.ollama.com/api/embed
- [21] nomic-embed-text-v1.5. https://huggingface.co/nomic-ai/nomic-embed-text-v1.5

## Página 33 · Um modelo real, medido

- [ ] As mesmas 36 perguntas e os mesmos 46 chunks, com os vetores de um modelo treinado em texto real.
- [ ] Uma rede da família do trabalho citado na página indicada no volume, que transforma frases e parágrafos em vetores de 384 coordenadas e atende 50 idiomas [20].
- [ ] Nas perguntas feitas com outras palavras, o modelo real acerta 8 de 14.
- [ ] Os vetores deste volume acertam as 14.
- [ ] Para “título 014”, traz o aviso e a ficha certos em primeiro e segundo.
- [ ] Para a pergunta da capa, traz REG-3 em segundo lugar.
- [ ] A soma com o BM25 acerta 30 das 36, contra 33 da soma da página indicada no volume.
- [ ] Um modelo pequeno, de uso geral, sem ajuste, em 36 perguntas.
- [ ] A saída veio de sentence-transformers 6.3 com PyTorch 2.15, no Linux, e não é refeita a cada montagem do PDF.

Fontes citadas nesta página:

- [9] Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. https://arxiv.org/abs/1908.10084
- [20] paraphrase-multilingual-MiniLM-L12-v2. https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

## Página 63 · Duas perguntas que a busca por chunks não responde

- [ ] Um trabalho de 2024 trata esse caso em etapas [23]:
- [ ] Em perguntas globais sobre coleções da ordem de um milhão de tokens, os autores relatam respostas mais abrangentes e mais variadas que as da busca comum [23].
- [ ] Tabela: Caminho · Como funciona
    - Descrever na preparação · O modelo lê cada página como imagem e escreve uma descrição, que é indexada como texto.
    - Buscar pela imagem · A página é indexada pelo próprio visual, sem extrair texto. Um trabalho de 2024 gera os vetores diretamente da imagem de cada página e relata resultado bem superior ao dos sistemas que primeiro extraem o texto, com preparação mais simples [24].

Fontes citadas nesta página:

- [23] From Local to Global: A Graph RAG Approach to Query-Focused Summarization. https://arxiv.org/abs/2404.16130
- [24] ColPali: Efficient Document Retrieval with Vision Language Models. https://arxiv.org/abs/2407.01449

## Página 64 · O que não foi executado

- [ ] Tabela: O que falta · Como medir
    - Outros modelos de embeddings · A página indicada no volume mediu um. extras/com_modelo.py repete a medida com um modelo servido pelo Ollama [18].
    - A resposta redigida · Envie o texto da página indicada no volume a um modelo e confira, pergunta a pergunta, se a fonte citada é do gabarito e se a resposta diz o que o chunk diz.
    - A recusa do modelo · Use as oito perguntas de fora e as perguntas em que a busca falha. Conte quantas vezes o modelo admite que os chunks não respondem.

Fontes citadas nesta página:

- [18] Generate embeddings. https://docs.ollama.com/api/embed

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |