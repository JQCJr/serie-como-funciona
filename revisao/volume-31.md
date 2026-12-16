# Revisão do volume 31 · Percepção aplicada: imagem e som

PDF: `31 - Percepcao aplicada.pdf`, 53 páginas. Laboratório: `volumes/31-apoio-percepcao`, conferência com `python3 conferir.py 31`.

## O que conferir

1. As 3 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que este volume é, e o que não é

- [ ] Tabela: O quê · Por que é preciso dizer
    - Os dados · Seis fotos do COCO 2017, com as caixas e as máscaras marcadas por pessoas, e oito leituras em voz alta do Multilingual LibriSpeech, com a transcrição. Seis fotos e oito leituras mostram o método; não bastam para comparar modelos com segurança.
    - Os modelos · Quatro, escolhidos por serem pequenos e de licença aberta: YOLOS tiny, UperNet com ConvNeXt tiny, Whisper tiny e Whisper base. Modelos maiores acertam mais e pedem mais memória e mais tempo.
    - A referência · O que uma pessoa marcou. Ela também erra e também deixa de marcar, e a parte II mostra o que isso faz com a medida.
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, torch 2.15 e transformers 5.27, no Linux, na CPU, com uma thread.
    - Repetição em um Mac · A repetição em um Mac ainda não foi feita: os 22 comandos rodaram só na máquina da montagem, na CPU. O resultado entra no arquivo VERSOES.md do repositório.
    - Versões · Cada modelo tem o commit fixado em comum.py: o mesmo arquivo hoje e daqui a um ano.
- [ ] Treinar ou ajustar um modelo de visão ou de fala, que segue o caminho do volume 30; reconhecimento de rostos e de pessoas; geração de imagens, que é o volume 25; e vídeo.

## Página 11 · As fotos, as leituras e as marcas

- [ ] Tabela: Conjunto · O que vem
    - Seis fotos · Do conjunto de validação do COCO 2017 [3], todas sob CC BY 2.0 [12]: quarto, gato-mesa, sala, sala-de-aula, escritorio e gato-livros. A licença de cada uma foi conferida no Flickr; autores e endereços estão em CREDITOS.txt.
    - As marcas das fotos · Uma caixa e um contorno por objeto, em 80 categorias, extraídos das anotações do COCO, sob CC BY 4.0 [4]. São 63 livros marcados um a um nas seis fotos.
    - Multidão · Onde há muitos livros juntos, como numa prateleira, a pessoa cercou o grupo inteiro e marcou multidão, sem contar os livros. Três das seis fotos têm uma.
    - Oito leituras · Trechos de 10,5 a 11 segundos, lidos por uma voz feminina, do conjunto de português do Multilingual LibriSpeech, sob CC BY 4.0 [9]. O texto é o conto As águias do norte, de Teófilo Braga, em domínio público [10].
    - As transcrições · As do conjunto, sem correção: em minúsculas, sem pontuação, e com o nome Hedwige escrito de duas formas.

Fontes citadas nesta página:

- [3] Microsoft COCO: Common Objects in Context. https://arxiv.org/abs/1405.0312
- [4] COCO · Terms of Use. https://cocodataset.org/#termsofuse
- [9] MLS: A Large-Scale Multilingual Dataset for Speech Research. https://arxiv.org/abs/2012.03411
- [10] Contos Phantasticos. https://www.gutenberg.org/ebooks/32646
- [12] Attribution 2.0 Generic (CC BY 2.0). https://creativecommons.org/licenses/by/2.0/

## Página 43 · Em outra máquina

- [ ] A repetição em um Mac ainda não foi feita: os 22 comandos rodaram só na máquina da montagem, na CPU. O resultado entra no arquivo VERSOES.md do repositório.
- [ ] Tabela: Onde · Por quê
    - Pixels · Outra versão da biblioteca que decodifica o JPEG pode mudar um ou dois níveis em alguns pixels. A conferência de pixels.py show acusa logo.
    - Confianças · A ordem das somas na CPU muda de um processador para outro. Uma confiança muda na terceira casa e cai na tolerância.
    - Contagens · Uma caixa com confiança perto de um limiar, como o gato de 0,483 no quarto, pode passar para o outro lado. Aí uma contagem inteira muda, e a conferência diz diferente.
    - Transcrições · Na geração token a token, uma probabilidade quase empatada pode virar a escolha. Uma palavra muda, e o texto seguinte pode mudar com ela.
- [ ] Os quatro modelos também rodam na GPU do Mac, como no volume 30; as saídas ali mudam nas últimas casas, e as contagens podem mudar pelo mesmo motivo da tabela.

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |