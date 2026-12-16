# Bloco A · Uma agenda que aceita erros

Solução comentada do problema aberto do volume 5. Os arquivos estão em `solucao/`, e os três arquivos dos voluntários, em `entrada/`.

## 1. O programa em Python

`juntar.py` lê todos os arquivos `agenda-*.txt` da pasta, na ordem dos nomes. Para cada linha:

| Caso | O que o programa faz |
|---|---|
| Linha em branco | Ignora, sem aviso. |
| Número de campos diferente de três | Recusa e relata o arquivo e a linha. |
| Horário fora do formato 10h | Recusa e relata. |
| Pavilhão em minúsculas | Corrige: `norte` vira `Norte`. |
| Pavilhão desconhecido | Recusa e relata. |
| Linha repetida, no mesmo arquivo ou em outro | Entra uma vez. |

As linhas válidas viram tuplas (hora, pavilhão, atividade) em um conjunto, o que resolve as repetições, e são gravadas em ordem de horário. A hora é guardada como número para que 9h venha antes de 10h, o que uma ordenação de texto erraria. O programa sai com código 1 quando recusa alguma linha.

Com as três entradas do repositório:

```
agenda-bia.txt, linha 3: horário '15' sem o formato 10h
agenda-caio.txt, linha 4: esperava 3 campos, achei 2
agenda.txt: 7 atividades; 2 linhas recusadas
```

## 2. O script do Terminal

`atualizar.zsh` roda o `juntar.py`, guarda o código de saída em `estado`, gera `resumo.txt` com a contagem do `contagem.py` do volume 5 e devolve o mesmo código. Assim, quem chama o script, inclusive outro script, sabe que houve linhas recusadas. Para rodar: copie `solucao/` para uma pasta nova, ponha ali as três agendas de `entrada/` e rode `zsh atualizar.zsh`. As mensagens de erro vão para a tela, e não para o resumo: é a separação entre saída e saída de erro do volume 1.

## 3. O histórico no Git

`historico.sh` refaz o histórico proposto em uma pasta temporária. A saída está em `historico-saida.txt`:

```
*   Funde o formato 24 horas
|\
| * Escreve os horários no formato 24 horas na agenda final
|/
* Acrescenta as agendas recebidas
* Acrescenta o script que gera o resumo
* Junta as agendas dos voluntários e recusa linhas inválidas
* Começa o relatório da feira com a contagem por pavilhão
```

Três decisões:

- `agenda.txt` e `resumo.txt` estão no `.gitignore`. São gerados a partir dos arquivos versionados: guardá-los repetiria informação e criaria conflitos a cada atualização.
- As agendas dos voluntários entram no histórico. São a matéria-prima, e o histórico mostra quando cada uma chegou.
- A mudança de formato foi feita em um branch e fundida com `--no-ff`. O commit de fusão deixa registrado que houve um trabalho separado, como no volume 5.

## Outras soluções certas

Ordenar por pavilhão e depois por horário, aceitar `10:00` na entrada ou recusar o arquivo inteiro ao primeiro erro são escolhas defensáveis, se o programa disser o que fez. O que não pode faltar: nenhuma linha recusada em silêncio, e um código de saída que diga se tudo deu certo.
