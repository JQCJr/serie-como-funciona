# Revisão do volume 29 · Do laboratório ao framework: Hugging Face

PDF: `29 - Do laboratorio ao framework Hugging Face.pdf`, 58 páginas. Laboratório: `volumes/29-apoio-huggingface`, conferência com `python3 conferir.py 29`.

## O que conferir

1. As 3 páginas abaixo levam no alto a marca "Conferido em dezembro de 2026". Para cada afirmação listada, diga se ela continua certa na data da revisão e qual fonte o mostra.
2. As fontes citadas em cada página: o link funciona, a fonte diz o que o volume atribui a ela, e há uma versão mais nova.
3. O que o volume diz como regra geral e não tem marca, mas que um especialista sabe ter mudado. Esses achados são os mais valiosos.
4. As saídas do laboratório não precisam de revisão de conteúdo: `conferir.py` já as compara. Uma diferença que ele aponte é um achado.

As afirmações foram extraídas do texto-fonte por um programa: são as frases com números, datas ou versões. Uma frase sem número também pode ter envelhecido.

## Página 4 · O que este volume é, e o que não é

- [ ] Tabela: O quê · Por que é preciso dizer
    - Os modelos · Foram escolhidos por serem pequenos e de licença aberta, Apache 2.0, e não por serem os melhores. O de linguagem tem 494 milhões de parâmetros. Os modelos servidos pelo Ollama no volume 31 são maiores, e os comerciais, muito maiores.
    - A versão · Cada modelo é baixado em um commit fixo do Hub. Se o repositório mudar, o laboratório continua baixando os mesmos arquivos.
    - As medidas · Os números de qualidade valem para estes modelos, nestes dados. As medidas de tempo dependem da máquina. As tabelas de tempo trazem uma medida no Mac da edição.
- [ ] Tabela: Condição · Valor
    - Montagem · Python 3.13, torch 2.15 e transformers 5.27, no Linux, só com a CPU.
    - Repetição em um Mac · Repetido em um Mac com chip da Apple, com macOS 27, Python 3.15, torch 2.15, transformers 5.27 e peft 0.22, em dezembro de 2026: dos 26 comandos da CPU, 23 deram saídas iguais, 2 ficaram dentro da tolerância e 1 ficou fora: a fusão do LoRA, com um resíduo de arredondamento de outro tamanho. Os 8 comandos da GPU rodaram nesse Mac, e as saídas estão nas partes IV, VI e VII.
    - Sorteios · torch.manual_seed(7), salvo indicação. A geração com sorteio usa as sementes 1, 2 e 3.

## Página 7 · O que é o Hugging Face

- [ ] Tabela: Peça · O que faz
    - Hub · O site. Cada modelo é um repositório com nome no formato dono/modelo, como Qwen/Qwen2.5-0.5B-Instruct.
    - huggingface_hub · A biblioteca que conversa com o Hub: consulta, baixa e guarda no cache.
    - transformers · A biblioteca dos modelos. Lê a configuração, monta a rede em PyTorch e carrega os weights.
    - tokenizers · O corte do texto em tokens. O transformers o usa por baixo.
    - safetensors · O formato de arquivo dos weights. A página indicada no volume abre um.
- [ ] O segundo se chama, por inteiro, paraphrase-multilingual-MiniLM-L12-v2.
- [ ] Os dois têm licença Apache 2.0.
- [ ] Tabela: Qwen2.5-0.5B-Instruct · MiniLM multilíngue
    - O que faz · Gera texto, em conversa. · Transforma um texto em um vetor de 384 números.
    - Parâmetros · 494 milhões · 118 milhões
    - Onde a série já falou disso · O modelo de linguagem do volume 26. · A busca por significado do volume 28, que mediu este mesmo modelo.

Fontes citadas nesta página:

- [1] Repositories. https://huggingface.co/docs/hub/repositories

## Página 47 · A conferência no Mac

- [ ] No Mac, o conferir.py roda também os 8 comandos da GPU e imprime as saídas inteiras.
- [ ] Dos 26 comandos da CPU, 23 iguais, 2 dentro da tolerância e 1 diferente.
- [ ] Na tolerância: o texto sozinho e em batch, e a 4ª casa da loss na primeira epoch do Qwen.
- [ ] Diferente: na fusão do LoRA, a maior diferença entre os logits deu 3,8e-06 no Mac e 4,8e-06 na montagem.
- [ ] A regra aceita 2 unidades na última casa impressa, 0,2e-06 aqui.
- [ ] As duas medidas são resíduo de arredondamento do float32, e as classes previstas são as mesmas.
- [ ] Os 8 comandos da GPU rodaram, e as saídas estão nas páginas indicada no volume.

## Formulário de achados

Um achado por linha. Situação: confirmada, desatualizada, errada ou sem fonte que a confirme. Também se pode abrir uma Issue no repositório com o modelo "Achado de revisão".

| Página | Afirmação, como está no volume | Situação | Fonte consultada, com a data | Correção proposta |
|---|---|---|---|---|
| | | | | |