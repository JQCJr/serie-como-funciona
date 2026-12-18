"""O seu progresso na série: um teste por bloco, uma tarefa sem consulta e o registro do
que você leu. Só a biblioteca padrão; nada sai do seu Mac.

Uso: python3 progresso.py blocos                       (os sete blocos e seus volumes)
     python3 progresso.py teste A [--respostas abcd...] (dez questões do bloco A)
     python3 progresso.py tarefa A                      (o enunciado da tarefa A)
     python3 progresso.py tarefa A contar.py            (confere o seu programa)
     python3 progresso.py lido 12 [--horas 5]           (marca o volume 12 como lido)
     python3 progresso.py resumo                        (o registro inteiro)
O registro fica em progresso.json, nesta pasta. O primeiro teste de um bloco conta como
entrada, com a forma 1 das questões; os seguintes, como saída, com a forma 2, que cobre as
mesmas páginas com outras questões. A diferença descreve a mudança; não a prova sozinha.
"""

import argparse
import hashlib
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REGISTRO = AQUI / 'progresso.json'

BLOCOS = {
    'A': ('Ferramentas', '1 a 5'),
    'B': ('Máquina', '6 a 10; o 7 e o 10 são aprofundamento'),
    'C': ('Rede, dados e segurança', '11 a 14'),
    'D': ('Matemática', '15 a 17'),
    'E': ('Aprendizado de máquina', '18 a 26'),
    'F': ('Linguagem, agentes e segurança', '27 a 38'),
    'G': ('Outra forma de computar', '39'),
}

# Cada questão: enunciado, quatro opções, a letra certa, o volume e a página para rever.
QUESTOES = {
    'A': [
        ('No Terminal, o que faz cd .. ?', ['Volta para a pasta pessoal', 'Sobe para a pasta de cima', 'Lista o conteúdo da pasta', 'Apaga a pasta atual'], 'b', '1', 'Navegue e organize'),
        ('O que o comando pwd mostra?', ['Os arquivos da pasta', 'O caminho da pasta em que você está', 'O usuário que está logado', 'Os comandos já digitados'], 'b', '1', 'Onde o comando vai agir?'),
        ('Em Python, quanto vale len([3, 1, 2])?', ['2', '6', '3', '1'], 'c', '2', 'Guarde uma sequência em uma lista'),
        ("Em Python, quanto vale 'feira'[1:3]?", ["'fe'", "'eir'", "'ir'", "'ei'"], 'd', '2', 'Limpe e combine textos'),
        ("Com d = {'a': 1}, o que acontece em d['b']?", ['Devolve None', 'Devolve 0', 'Um erro KeyError', 'Cria a chave b com valor vazio'], 'c', '2', 'Encontre a causa de um erro'),
        ('Para que serve um ambiente virtual do Python?', ['Rodar o Python mais depressa', 'Guardar os pacotes de um projeto separados dos do sistema', 'Esconder o código de outros usuários', 'Rodar programas sem o Terminal'], 'b', '3', 'Crie um ambiente virtual'),
        ('Numa lista ordenada de 1.024 itens, a busca binária precisa de cerca de quantas comparações?', ['10', '100', '512', '1.024'], 'a', '4', 'Busca binária'),
        ('Ordenar n itens com um bom algoritmo por comparações custa, no pior caso, da ordem de:', ['n', 'n log n', 'n ao quadrado', '2 elevado a n'], 'b', '4', 'Busca e ordenação'),
        ('O que um commit grava?', ['Só os arquivos que mudaram desde o último push', 'Uma versão do projeto com o que foi preparado por git add', 'Uma cópia do repositório no GitHub', 'A lista de comandos digitados'], 'b', '5', 'O que há dentro de um commit'),
        ('Para anular um commit já compartilhado, sem apagar a história, usa-se:', ['git reset --hard', 'git rm', 'git revert', 'git stash'], 'c', '5', 'Anule um commit sem apagar a história'),
    ],
    'B': [
        ('Quantos valores diferentes cabem em 8 bits?', ['8', '64', '255', '256'], 'd', '6', 'Como uma letra vira número?'),
        ('Em binário, quanto é 1 + 1?', ['2', '10', '11', '01'], 'b', '6', 'Como portas somam'),
        ('A porta NÃO-E (NAND) é especial porque:', ['É a mais rápida', 'Com ela se montam todas as outras', 'Não gasta energia', 'Guarda um bit sozinha'], 'b', '6', 'Uma porta que basta'),
        ('Como um circuito de portas guarda um bit?', ['Com uma porta só, ligada à bateria', 'Com portas ligadas em laço, uma alimentando a outra', 'Com um capacitor dentro da porta', 'Não guarda: só a memória RAM guarda'], 'b', '6', 'Como portas lembram'),
        ('Em complemento de dois, com 8 bits, como se escreve −1?', ['10000001', '00000001', '11111111', '11111110'], 'c', '8', 'O que é uma instrução?'),
        ('O que faz o pipeline de um processador?', ['Executa uma instrução por vez, do começo ao fim', 'Põe várias instruções em etapas diferentes ao mesmo tempo', 'Copia instruções para a GPU', 'Guarda instruções no disco'], 'b', '8', 'Uma linha de montagem para instruções'),
        ('Por que redes neurais rodam bem na GPU?', ['A GPU tem mais memória que a CPU', 'São produtos de matrizes: a mesma conta repetida em muitos núcleos', 'A GPU entende Python', 'A GPU usa números inteiros'], 'b', '8', 'Por que redes neurais cabem tão bem na GPU'),
        ('Por que percorrer uma matriz na ordem em que está na memória costuma ser mais rápido?', ['A cache traz os vizinhos junto com cada número lido', 'O processador pula os números repetidos', 'A memória fica mais fria', 'O Python compila o loop'], 'a', '8', 'O produto de matrizes e a ordem dos loops'),
        ('Num Mac com chip da Apple, memória unificada quer dizer que:', ['A memória não pode ser trocada', 'CPU e GPU usam a mesma memória', 'O disco funciona como memória', 'Cada programa tem uma memória separada'], 'b', '9', 'A memória unificada do seu Mac'),
        ('O que é um endereço de memória?', ['O valor guardado numa posição', 'O número que localiza uma posição', 'O nome de uma variável', 'O tamanho da memória'], 'b', '9', 'O endereço localiza, o valor descreve'),
    ],
    'C': [
        ('Qual elemento do HTML faz um link?', ['<link>', '<a href="...">', '<p>', '<img>'], 'b', '11', 'Como um link encontra outro arquivo?'),
        ('Numa resposta HTTP, o código 404 quer dizer:', ['Tudo certo', 'O servidor falhou', 'O recurso não foi encontrado', 'Falta autorização'], 'c', '12', 'Os códigos de status'),
        ('Qual método do HTTP costuma enviar dados para criar alguma coisa?', ['GET', 'POST', 'HEAD', 'OPTIONS'], 'b', '12', 'Os métodos'),
        ('Qual destes textos é JSON válido?', ["{'nome': 'Ana'}", '{nome: "Ana"}', '{"nome": "Ana", "idade": 30}', '("nome", "Ana")'], 'c', '12', 'Erros de JSON'),
        ('O que o DNS faz?', ['Cifra a conexão', 'Traduz um nome em um endereço IP', 'Guarda as páginas visitadas', 'Escolhe a porta do servidor'], 'b', '12', 'Nome, endereço e porta'),
        ('Qual consulta conta as linhas da tabela compras?', ['SELECT SUM(*) FROM compras', 'SELECT COUNT(*) FROM compras', 'COUNT compras', 'SELECT * FROM compras LIMIT 1'], 'b', '13', 'Contar e somar'),
        ('Para que serve um JOIN?', ['Apagar linhas repetidas', 'Combinar linhas de duas tabelas por uma coluna em comum', 'Ordenar o resultado', 'Criar uma tabela nova'], 'b', '13', 'JOIN: juntar duas tabelas'),
        ('Por que um sistema guarda o resumo da senha, com sal, e não a senha?', ['Para ocupar menos espaço', 'Para que um vazamento não entregue as senhas prontas', 'Para a senha valer em outros sites', 'Para o usuário poder recuperá-la'], 'b', '14', 'Nunca guarde a senha'),
        ('Com a chave pública de uma pessoa, você pode:', ['Ler as mensagens que ela recebeu', 'Cifrar uma mensagem que só a chave privada dela abre', 'Descobrir a chave privada', 'Assinar em nome dela'], 'b', '14', 'Duas chaves'),
        ('Como se evita a injeção de SQL?', ['Escondendo o nome das tabelas', 'Separando o comando dos valores, em consultas com parâmetros', 'Usando senhas longas', 'Desligando o banco à noite'], 'b', '14', 'O conserto: comando e valor separados'),
    ],
    'D': [
        ('Qual é a derivada de x ao quadrado em x = 3?', ['3', '6', '9', '2'], 'b', '15', 'Somar derivadas e derivar potências'),
        ('Qual é a derivada de (2x + 1) ao quadrado?', ['2(2x + 1)', '4(2x + 1)', '(2x + 1)', '4x'], 'b', '15', 'A regra da cadeia em três escalas'),
        ('Com f(x) = x ao quadrado, x = 1 e taxa 0,1, onde fica x depois de um passo de descida?', ['0,9', '0,8', '1,2', '0,2'], 'b', '15', 'Um passo de descida na layer'),
        ('Qual é a mediana de 1, 2 e 100?', ['2', '34,3', '1', '100'], 'a', '16', 'Média e mediana contam histórias diferentes'),
        ('Qual é o desvio padrão de 5, 5, 5 e 5?', ['5', '1', '0', '2,5'], 'c', '16', 'Do desvio padrão ao erro padrão'),
        ('Duas moedas honestas: qual a probabilidade de duas caras?', ['1/2', '1/3', '1/4', '2/3'], 'c', '16', 'Construir probabilidades com contagens'),
        ('Um teste por permutação dá p = 0,03. Isso quer dizer que:', ['Há 97% de chance de o efeito existir', 'Sem efeito nenhum, um resultado tão extremo apareceria em cerca de 3% dos sorteios', 'O efeito é de 3%', 'O teste errou 3 vezes'], 'b', '16', 'Um teste por permutação'),
        ('Qual é o produto escalar de (1, 2) e (3, 4)?', ['10', '11', '(3, 8)', '14'], 'b', '17', 'Produto escalar é uma previsão'),
        ('Uma matriz 2 × 3 vezes uma 3 × 4 dá uma matriz de que forma?', ['3 × 3', '2 × 4', '4 × 2', 'Não se multiplicam'], 'b', '17', 'O produto e a regra das formas'),
        ('Uma matriz 3 × 2 tem:', ['3 linhas e 2 colunas', '2 linhas e 3 colunas', '6 linhas', '3 números'], 'a', '17', 'Ler a forma de uma matriz'),
    ],
    'E': [
        ('A média usada para padronizar os dados deve vir de onde?', ['De todos os dados', 'Só do treino', 'Só do teste', 'De outro conjunto qualquer'], 'b', '18', 'Ajuste transformações só no treino'),
        ('O que é um vazamento de dados?', ['Um arquivo perdido', 'Informação do teste ou do futuro que entra no treino', 'Um erro de digitação na planilha', 'Dados apagados por engano'], 'b', '18', 'Meça um vazamento de propósito'),
        ('Acerto alto no treino e baixo na validação é sinal de:', ['Dados demais', 'Overfitting: o modelo decorou', 'Um modelo simples demais', 'Uma validação errada, sempre'], 'b', '19', 'Decorar não é aprender'),
        ('Para validar um modelo que prevê o futuro, a divisão deve:', ['Sortear os dias', 'Treinar com o passado e medir no que vem depois', 'Usar o mesmo período nos dois lados', 'Medir só no treino'], 'b', '19', 'A validação que anda no tempo'),
        ('O que mede o recall@10 de um recomendador?', ['Em quantos clientes o item escolhido depois estava entre os 10 sugeridos', 'Quantos itens o catálogo tem', 'A nota média dos 10 primeiros', 'Quanto tempo leva para sugerir 10 itens'], 'a', '21', 'Recall, NDCG e cobertura'),
        ('Várias layers lineares, sem função de ativação entre elas, equivalem a:', ['Uma rede profunda', 'Uma única layer linear', 'Uma árvore de decisão', 'Nada: não funcionam'], 'b', '22', 'Escolher uma função de ativação'),
        ('No PyTorch, por que se zera o gradiente a cada passo?', ['Para liberar memória', 'Porque backward soma ao gradiente que já está lá', 'Porque o otimizador pede', 'Para mudar a taxa'], 'b', '23', 'Gradientes que se somam'),
        ('O que faz um filtro de convolução?', ['Desliza sobre a imagem e reconhece o mesmo traço em qualquer posição', 'Reduz as cores da imagem', 'Junta várias imagens', 'Escolhe a melhor imagem'], 'a', '24', 'Um filtro desliza sobre a imagem'),
        ('O que o Q-learning aprende?', ['O mapa do ambiente', 'O valor de cada ação em cada estado, por tentativa', 'A probabilidade de cada estado', 'A recompensa de cada estado, só'], 'b', '25', 'Q-learning: o programa'),
        ('Num modelo de difusão, o que a rede aprende a prever?', ['A imagem final, de uma vez', 'O ruído que foi somado ao dado', 'O rótulo da imagem', 'O próximo pixel'], 'b', '26', 'Sujar um ponto'),
    ],
    'F': [
        ('Como um modelo de linguagem escreve uma resposta?', ['Escolhe a frase inteira de um banco de respostas', 'Prevê o próximo token, um de cada vez', 'Busca a resposta na internet', 'Traduz a pergunta'], 'b', '27', 'Qual token vem agora?'),
        ('O que a atenção faz com cada token?', ['Apaga os tokens pouco usados', 'Mistura informação dos outros tokens, com pesos calculados por semelhança', 'Conta as letras', 'Ordena os tokens'], 'b', '27', 'A atenção, vista de perto'),
        ('Uma temperatura mais alta no sorteio de tokens deixa as respostas:', ['Mais curtas', 'Mais variadas', 'Mais corretas', 'Iguais'], 'b', '27', 'Quais opções entram no sorteio?'),
        ('O que um sistema de RAG faz?', ['Treina o modelo com os documentos', 'Recupera trechos dos documentos e os põe no contexto do modelo', 'Resume a internet', 'Apaga o que o modelo inventa'], 'b', '29', 'Recuperar e depois gerar'),
        ('Um modelo de 7 bilhões de parâmetros, em 4 bits, ocupa cerca de quanto de memória só nos weights?', ['1 GB', '3,5 GB', '14 GB', '28 GB'], 'b', '31', 'A conta da memória'),
        ('O que o LoRA treina?', ['Todos os weights do modelo', 'Matrizes pequenas somadas aos weights, que ficam congelados', 'Só a última layer', 'O tokenizador'], 'b', '30', 'LoRA à mão'),
        ('O que caracteriza um agente?', ['Um modelo maior', 'Um modelo que decide chamar ferramentas, vê o resultado e decide de novo', 'Um modelo sem regras', 'Um modelo que roda na nuvem'], 'b', '34', 'O que é um agente de IA?'),
        ('O que é injeção de instruções?', ['Um vírus no modelo', 'Texto de um documento ou página que tenta dar ordens ao modelo', 'Treinar o modelo com instruções', 'Um erro de digitação no pedido'], 'b', '35', 'Injeção de instruções'),
        ('Para que serve o KV cache?', ['Guardar as respostas antigas', 'Guardar keys e values dos tokens anteriores, para não recalcular', 'Guardar os weights no disco', 'Guardar as senhas do servidor'], 'b', '36', 'O KV cache'),
        ('O que o GRPO faz com um grupo de respostas à mesma pergunta?', ['Escolhe a mais longa', 'Reforça as que receberam recompensa acima da média do grupo', 'Apaga as erradas do conjunto', 'Mede a velocidade'], 'b', '28', 'O passo do GRPO'),
    ],
    'G': [
        ('Um qubit com amplitudes iguais para 0 e 1 é medido. Qual a chance de dar 0?', ['0', '1/4', '1/2', '1'], 'c', '39', 'De amplitudes a probabilidades'),
        ('A porta Hadamard aplicada duas vezes a |0⟩ dá:', ['|1⟩', '|0⟩', 'Metade 0, metade 1', 'Um estado aleatório'], 'b', '39', 'A porta Hadamard'),
        ('Por que amplitudes podem se cancelar?', ['Porque têm sinal ou fase: é a interferência', 'Porque a medição apaga', 'Porque o qubit esquenta', 'Não podem'], 'a', '39', 'Varra a fase e veja a interferência'),
        ('O teste CHSH serve para mostrar que:', ['Dois qubits podem ser copiados', 'Certas correlações não se explicam por valores combinados de antemão', 'A medição é sempre igual', 'O qubit guarda dois bits'], 'b', '39', 'Bell ou correlação clássica?'),
        ('Quantas amplitudes descrevem 3 qubits?', ['3', '6', '8', '9'], 'c', '39', 'Quatro endereços para dois qubits'),
        ('Para estimar a chance de medir 0 num qubit, é preciso:', ['Medir uma vez e ler a amplitude', 'Preparar e medir muitas vezes, e contar', 'Olhar o circuito', 'Medir sem preparar'], 'b', '39', 'O que 64 medidas conseguem dizer?'),
        ('Numa busca entre N itens, o algoritmo de Grover precisa de cerca de:', ['N consultas', 'N/2 consultas', 'raiz de N consultas', '1 consulta'], 'c', '39', 'O que o ganho de Grover compara?'),
        ('O algoritmo de Shor ameaça qual tipo de criptografia?', ['A de chave pública baseada em fatoração, como o RSA', 'Todas', 'Só as senhas', 'Nenhuma'], 'a', '39', 'Shor e a busca por um período'),
        ('Por que um qubit lógico usa muitos qubits físicos?', ['Para ir mais rápido', 'Para detectar e corrigir erros sem ler o dado', 'Para guardar mais bits', 'Para esfriar o chip'], 'b', '39', 'Um qubit físico e um qubit lógico'),
        ('No teletransporte, o que precisa ir por um canal comum?', ['Nada', 'Dois bits clássicos', 'O qubit inteiro', 'Uma cópia do estado'], 'b', '39', 'Teletransporte: o que a tabela mostra'),
    ],
}

QUESTOES2 = {
    'A': [
        ('No Terminal, o que faz mkdir notas ?', ['Cria uma pasta chamada notas', 'Abre a pasta notas', 'Apaga a pasta notas', 'Lista a pasta notas'], 'a', '1', 'Navegue e organize'),
        ('Depois de cd Documentos, onde o comando ls procura?', ['Na pasta Documentos', 'Na pasta pessoal', 'Na raiz do disco', 'Em todas as pastas'], 'a', '1', 'Onde o comando vai agir?'),
        ('Em Python, depois de x = [5, 7] e x.append(9), quanto vale x?', ['[5, 7]', '[5, 7, 9]', '[9, 5, 7]', '[5, 7, [9]]'], 'b', '2', 'Guarde uma sequência em uma lista'),
        ("Em Python, quanto vale ' Feira '.strip().lower()?", ["'feira'", "' feira '", "'FEIRA'", "'Feira'"], 'a', '2', 'Limpe e combine textos'),
        ("O que acontece em int('doze')?", ['Devolve 12', 'Um erro ValueError', 'Devolve 0', 'Devolve None'], 'b', '2', 'Encontre a causa de um erro'),
        ('Com o ambiente ~/serie-venv ativo, para onde vai um pip install?', ['Para o ambiente serie-venv', 'Para o Python do sistema', 'Para a pasta atual', 'Para o iCloud'], 'a', '3', 'Crie um ambiente virtual'),
        ('A busca binária só funciona se a lista estiver:', ['Ordenada', 'Sem repetidos', 'Com menos de mil itens', 'Na ordem em que os itens entraram'], 'a', '4', 'Busca binária'),
        ('Procurar um item numa lista desordenada de n itens custa, no pior caso, da ordem de:', ['log n', 'n', 'n log n', '1'], 'b', '4', 'Busca e ordenação'),
        ('Qual comando prepara um arquivo para entrar no próximo commit?', ['git push', 'git add', 'git log', 'git clone'], 'b', '5', 'O que há dentro de um commit'),
        ('O que git revert faz com um commit?', ['Apaga o commit da história', 'Cria um commit novo que desfaz o anterior', 'Muda a mensagem do commit', 'Envia o commit ao GitHub'], 'b', '5', 'Anule um commit sem apagar a história'),
    ],
    'B': [
        ('Quantos bits tem um byte?', ['4', '8', '16', '10'], 'b', '6', 'Como uma letra vira número?'),
        ('Em binário, quanto é 10 + 01?', ['11', '100', '01', '12'], 'a', '6', 'Como portas somam'),
        ('A saída de uma porta NÃO-E com as duas entradas em 1 é:', ['1', '0', 'Depende do relógio', 'Indefinida'], 'b', '6', 'Uma porta que basta'),
        ('O que faz um circuito que lembra, como um trinco?', ['Mantém o último valor até receber outro', 'Soma dois bits', 'Inverte o bit', 'Conta o tempo'], 'a', '6', 'Como portas lembram'),
        ('Em complemento de dois, com 8 bits, quanto vale 11111110?', ['254', '−2', '−1', '−127'], 'b', '8', 'O que é uma instrução?'),
        ('Num pipeline cheio, no melhor caso, quantas instruções terminam a cada ciclo?', ['Tantas quantas as etapas', 'Uma', 'Meia', 'Nenhuma'], 'b', '8', 'Uma linha de montagem para instruções'),
        ('O que a GPU tem a mais que a CPU?', ['Núcleos mais rápidos, um a um', 'Muito mais núcleos, mais simples', 'Mais cache por núcleo', 'Um relógio mais rápido'], 'b', '8', 'Por que redes neurais cabem tão bem na GPU'),
        ('O que é um acerto de cache?', ['O dado pedido já está na cache', 'A cache foi apagada', 'O programa acertou o resultado', 'A memória encheu'], 'a', '8', 'O produto de matrizes e a ordem dos loops'),
        ('Por que a memória unificada ajuda a rodar modelos grandes no Mac?', ['A GPU usa a mesma memória da CPU, sem copiar o modelo', 'O modelo fica no SSD', 'A memória fica mais rápida que a cache', 'O macOS comprime o modelo'], 'a', '9', 'A memória unificada do seu Mac'),
        ('Uma variável que guarda o endereço de outro dado guarda:', ['O próprio dado', 'Onde o dado está', 'O tamanho do dado', 'O tipo do dado'], 'b', '9', 'O endereço localiza, o valor descreve'),
    ],
    'C': [
        ('Num link <a href="precos.html">, onde o navegador procura precos.html?', ['Na mesma pasta da página atual', 'Na raiz do disco', 'Num buscador', 'Na pasta Downloads'], 'a', '11', 'Como um link encontra outro arquivo?'),
        ('Numa resposta HTTP, o código 500 quer dizer:', ['Tudo certo', 'O recurso mudou de lugar', 'Erro no servidor', 'Falta autorização'], 'c', '12', 'Os códigos de status'),
        ('Qual método do HTTP só lê, sem mudar nada no servidor?', ['POST', 'DELETE', 'GET', 'PUT'], 'c', '12', 'Os métodos'),
        ('Em JSON, como se escreve um valor que falta?', ['None', 'null', 'vazio', 'undefined'], 'b', '12', 'Erros de JSON'),
        ('O que o número da porta, como :443, indica?', ['Qual programa do servidor recebe a conexão', 'O país do servidor', 'A velocidade da rede', 'O usuário'], 'a', '12', 'Nome, endereço e porta'),
        ('Qual consulta soma a coluna valor da tabela compras?', ['SELECT SUM(valor) FROM compras', 'SELECT COUNT(valor) FROM compras', 'SELECT valor FROM compras', 'SUM compras'], 'a', '13', 'Contar e somar'),
        ('Um JOIN entre compras e clientes, pela coluna cliente_id, devolve:', ['Só os clientes', 'Cada compra com os dados do seu cliente', 'Só as compras sem cliente', 'As duas tabelas, uma depois da outra'], 'b', '13', 'JOIN: juntar duas tabelas'),
        ('O que o sal faz no resumo de uma senha?', ['Faz senhas iguais terem resumos diferentes em usuários diferentes', 'Permite ler a senha depois', 'Encurta a senha', 'Guarda a senha em dois lugares'], 'a', '14', 'Nunca guarde a senha'),
        ('Para assinar uma mensagem, a pessoa usa:', ['A própria chave privada', 'A chave pública de quem recebe', 'A própria chave pública', 'Uma senha combinada'], 'a', '14', 'Duas chaves'),
        ('Por que montar uma consulta SQL colando o texto do usuário é perigoso?', ['O texto pode virar parte do comando', 'A consulta fica lenta', 'Gasta memória', 'O banco não aceita acentos'], 'a', '14', 'O conserto: comando e valor separados'),
    ],
    'D': [
        ('Qual é a derivada de x ao cubo em x = 2?', ['6', '8', '12', '3'], 'c', '15', 'Somar derivadas e derivar potências'),
        ('Qual é a derivada de (3x) ao quadrado?', ['6x', '18x', '9x', '3x'], 'b', '15', 'A regra da cadeia em três escalas'),
        ('Com f(x) = x ao quadrado, por que a descida de gradiente para em x = 0?', ['A derivada é zero ali', 'A taxa acaba', 'x não pode ser negativo', 'O computador arredonda'], 'a', '15', 'Um passo de descida na layer'),
        ('Qual é a média de 1, 2 e 100?', ['2', '34,3', '33', '51'], 'b', '16', 'Média e mediana contam histórias diferentes'),
        ('Somar 10 a todos os valores muda o desvio padrão?', ['Não', 'Soma 10', 'Multiplica por 10', 'Zera'], 'a', '16', 'Do desvio padrão ao erro padrão'),
        ('Um dado honesto: qual a probabilidade de sair um número par?', ['1/6', '1/3', '1/2', '2/3'], 'c', '16', 'Construir probabilidades com contagens'),
        ('Num teste por permutação, o que se embaralha?', ['Os rótulos dos grupos', 'As medidas de cada pessoa entre si', 'A ordem das perguntas', 'Os nomes das variáveis'], 'a', '16', 'Um teste por permutação'),
        ('Se o produto escalar de dois vetores dá zero, eles são:', ['Iguais', 'Perpendiculares', 'Paralelos', 'Vazios'], 'b', '17', 'Produto escalar é uma previsão'),
        ('Uma matriz 4 × 2 vezes um vetor de 2 números dá:', ['Um vetor de 4 números', 'Um vetor de 2 números', 'Uma matriz 2 × 4', 'Não se multiplicam'], 'a', '17', 'O produto e a regra das formas'),
        ('Quantos números tem uma matriz 3 × 4?', ['7', '12', '34', '3'], 'b', '17', 'Ler a forma de uma matriz'),
    ],
    'E': [
        ('Por que não padronizar com a média de todos os dados, antes de dividir?', ['Informação do teste vaza para o treino', 'Fica mais lento', 'A média muda de sinal', 'O modelo não aceita'], 'a', '18', 'Ajuste transformações só no treino'),
        ('Para prever se um cliente vai cancelar, qual atributo vaza a resposta?', ['A data em que o cliente cancelou', 'A idade do cliente', 'As compras do ano anterior', 'A cidade'], 'a', '18', 'Meça um vazamento de propósito'),
        ('O que costuma reduzir o overfitting?', ['Mais dados de treino', 'Mais épocas, sem parar', 'Mais parâmetros', 'Medir só no treino'], 'a', '19', 'Decorar não é aprender'),
        ('Por que sortear dias para a validação engana, numa série temporal?', ['O modelo vê o futuro durante o treino', 'Os dias ficam fora de ordem no gráfico', 'Sobra pouco dado', 'O sorteio é lento'], 'a', '19', 'A validação que anda no tempo'),
        ('Um recomendador com recall@10 de 0,40 acertou:', ['Em 40% dos clientes, o item escolhido estava entre os 10', '40 itens', '10% dos itens', '4 de cada 10 sugestões'], 'a', '21', 'Recall, NDCG e cobertura'),
        ('Para que serve a função de ativação numa rede?', ['Deixar a rede representar curvas, e não só retas', 'Acelerar o treino', 'Normalizar os dados', 'Escolher a taxa'], 'a', '22', 'Escolher uma função de ativação'),
        ('No PyTorch, qual é a ordem de um passo de treino, depois de calcular a perda?', ['zero_grad, backward, step', 'step, backward, zero_grad', 'backward, zero_grad, step', 'step, zero_grad, backward'], 'a', '23', 'Gradientes que se somam'),
        ('Por que uma convolução usa menos weights que uma layer densa na mesma imagem?', ['O mesmo filtro é reaproveitado em todas as posições', 'A imagem é reduzida antes', 'Os weights são inteiros', 'Ela ignora as cores'], 'a', '24', 'Um filtro desliza sobre a imagem'),
        ('No Q-learning, o que é o epsilon?', ['A chance de escolher uma ação ao acaso, para explorar', 'A taxa de aprendizado', 'O desconto do futuro', 'A recompensa final'], 'a', '25', 'Q-learning: o programa'),
        ('Para gerar, um modelo de difusão começa de:', ['Ruído puro, que tira passo a passo', 'Uma imagem do treino', 'Um texto', 'Uma imagem em branco'], 'a', '26', 'Sujar um ponto'),
    ],
    'F': [
        ('O que é um token?', ['Um pedaço de texto: palavra, parte de palavra ou sinal', 'Uma frase inteira', 'Uma senha', 'Um parâmetro do modelo'], 'a', '27', 'Qual token vem agora?'),
        ('Na atenção, a nota entre dois tokens vem de:', ['O produto escalar entre a query de um e a key do outro', 'A distância entre eles no texto', 'O tamanho das palavras', 'Um sorteio'], 'a', '27', 'A atenção, vista de perto'),
        ('Com temperatura zero, o sorteio de tokens:', ['Escolhe sempre o token mais provável', 'Escolhe ao acaso', 'Para a geração', 'Repete o pedido'], 'a', '27', 'Quais opções entram no sorteio?'),
        ('Por que o RAG ajuda contra a invenção?', ['O modelo responde com o trecho do documento no contexto', 'O modelo é treinado de novo', 'O modelo fica maior', 'O RAG apaga as respostas erradas'], 'a', '29', 'Recuperar e depois gerar'),
        ('Um modelo de 3 bilhões de parâmetros, em 16 bits, ocupa cerca de quanto, só nos weights?', ['1,5 GB', '6 GB', '3 GB', '12 GB'], 'b', '31', 'A conta da memória'),
        ('Por que o LoRA cabe num Mac quando o ajuste completo não cabe?', ['Treina poucos parâmetros e guarda gradientes só deles', 'Usa a nuvem', 'Apaga parte do modelo', 'Treina sem dados'], 'a', '30', 'LoRA à mão'),
        ('Num agente, quem executa a ferramenta?', ['O programa em volta do modelo', 'O próprio modelo, dentro dos weights', 'O usuário, sempre', 'O servidor do fabricante'], 'a', '34', 'O que é um agente de IA?'),
        ('Qual defesa contra injeção de instruções não depende do modelo obedecer?', ['Limitar o que as ferramentas podem fazer e pedir confirmação nas ações', 'Pedir ao modelo que ignore ordens de documentos', 'Usar um modelo maior', 'Esconder o prompt'], 'a', '35', 'Injeção de instruções'),
        ('O KV cache cresce com:', ['O número de tokens do contexto', 'O número de usuários cadastrados', 'O tamanho do disco', 'A temperatura'], 'a', '36', 'O KV cache'),
        ('No laboratório de GRPO do volume, quem dá a recompensa?', ['Um programa que confere a resposta', 'Uma pessoa que dá nota', 'Outro modelo de linguagem', 'O tamanho da resposta'], 'a', '28', 'O passo do GRPO'),
    ],
    'G': [
        ('Um qubit tem amplitude 0,6 para 0 e 0,8 para 1. Qual a chance de medir 1?', ['0,8', '0,64', '0,36', '0,6'], 'b', '39', 'De amplitudes a probabilidades'),
        ('Uma Hadamard aplicada a |0⟩ dá:', ['|1⟩', 'Amplitudes iguais para 0 e 1', 'Só 0', 'Um estado com fase sorteada'], 'b', '39', 'A porta Hadamard'),
        ('A partir de |0⟩, as portas H, Z e H, nessa ordem, dão:', ['|0⟩', '|1⟩', 'Metade 0, metade 1', 'Um estado indefinido'], 'b', '39', 'Varra a fase e veja a interferência'),
        ('Num par de Bell, os dois qubits medidos na mesma base dão:', ['Resultados iguais', 'Resultados sempre opostos', 'Resultados independentes', 'Sempre 0'], 'a', '39', 'Bell ou correlação clássica?'),
        ('Quantas amplitudes descrevem 10 qubits?', ['10', '20', '100', '1.024'], 'd', '39', 'Quatro endereços para dois qubits'),
        ('Com mais medidas, a estimativa da chance de medir 0:', ['Fica mais precisa, devagar, com a raiz do número de medidas', 'Fica exata com duas medidas', 'Não muda', 'Piora'], 'a', '39', 'O que 64 medidas conseguem dizer?'),
        ('Para N = 1.000.000 itens, o Grover precisa de cerca de quantas consultas?', ['1.000.000', '1.000', '20', '500.000'], 'b', '39', 'O que o ganho de Grover compara?'),
        ('O que o algoritmo de Shor procura para fatorar um número?', ['O período de uma função', 'A raiz quadrada do número', 'O maior primo conhecido', 'A soma dos dígitos'], 'a', '39', 'Shor e a busca por um período'),
        ('Quando um qubit lógico erra menos que os físicos que o formam?', ['Quando os físicos erram abaixo de um limiar', 'Sempre', 'Nunca', 'Só com um qubit físico'], 'a', '39', 'Um qubit físico e um qubit lógico'),
        ('O teletransporte quântico manda informação mais rápido que a luz?', ['Sim', 'Não: sem os dois bits clássicos, o outro lado não tem nada útil', 'Só a curta distância', 'Só com dois qubits'], 'b', '39', 'Teletransporte: o que a tabela mostra'),
    ],
}

TAREFAS = {
    'A': ('contar.py ARQUIVO', 'Imprime as três palavras mais frequentes do arquivo, uma por linha: palavra e contagem, separadas por um espaço. Palavra é uma sequência de letras, acentuadas ou não, em minúsculas. No empate, a ordem de sorted.'),
    'B': ('bits.py N [N ...]', 'Para cada inteiro de −128 a 127, imprime o número e os seus 8 bits em complemento de dois: -1 11111111.'),
    'C': ('total.py ARQUIVO.csv', 'O arquivo tem o cabeçalho cliente,valor. Imprime cada cliente e o total gasto, com duas casas, em ordem alfabética: ana 12.50.'),
    'D': ('descida.py TAXA PASSOS', 'Minimiza f(x) = (x − 3)² + 1 por descida de gradiente, a partir de x = 0. Imprime x e f(x) com quatro casas: 2.9999 1.0000.'),
    'E': ('vizinhos.py TREINO.csv TESTE.csv', 'Os arquivos têm o cabeçalho x,y,classe. Classifica cada ponto do teste pela maioria dos 3 vizinhos mais próximos do treino, na distância comum; na distância empatada, vale a ordem do arquivo. Imprime a acurácia com três casas: 0.875.'),
    'F': ('pares.py ARQUIVO', 'Conta os pares de caracteres vizinhos dentro de cada palavra (palavras separadas por espaços). Imprime os três pares mais frequentes e a contagem; no empate, a ordem de sorted. É o primeiro passo do BPE.'),
    'G': ('qubit.py PORTAS', 'Começa em |0⟩ e aplica as portas da sequência, da esquerda para a direita: H, X ou Z. Imprime a probabilidade de medir 0 e a de medir 1, com três casas: 0.500 0.500.'),
}


PALAVRAS = ('feira livro livros livraria leitor leitora autor capa página poema conto '
            'romance editora preço banca lista').split()


def casos(bloco, pasta):
    """Três entradas por tarefa, as mesmas em qualquer Mac."""
    s = random.Random('serie-' + bloco)
    saida = []
    for n in range(3):
        if bloco == 'A':
            arq = pasta / f'texto{n}.txt'
            palavras = [s.choice(PALAVRAS[:6 + n]) for _ in range(60)]
            arq.write_text(' '.join(w.capitalize() if s.random() < 0.3 else w for w in palavras) + '.\nFim, fim.\n', encoding='utf-8')
            saida.append([arq.name])
        elif bloco == 'B':
            saida.append([str(v) for v in ([0, 1, -1, 127, -128], [5, -5, 64], [s.randint(-128, 127) for _ in range(6)])[n]])
        elif bloco == 'C':
            arq = pasta / f'compras{n}.csv'
            arq.write_text('cliente,valor\n' + ''.join(f'{s.choice(["ana", "bia", "caio", "davi", "eva"][:3 + n])},{s.randint(100, 9999) / 100}\n' for _ in range(12)), encoding='utf-8')
            saida.append([arq.name])
        elif bloco == 'D':
            saida.append([('0.1', '50'), ('0.3', '10'), ('0.01', '100')][n])
        elif bloco == 'E':
            def pontos(k):
                pts = []
                for _ in range(k):
                    c = s.choice('ab')
                    cx, cy = (0, 0) if c == 'a' else (2, 1.5)
                    pts.append(f'{cx + s.gauss(0, 1):.2f},{cy + s.gauss(0, 1):.2f},{c}')
                return 'x,y,classe\n' + '\n'.join(pts) + '\n'
            (pasta / f'treino{n}.csv').write_text(pontos(40), encoding='utf-8')
            (pasta / f'teste{n}.csv').write_text(pontos(16), encoding='utf-8')
            saida.append([f'treino{n}.csv', f'teste{n}.csv'])
        elif bloco == 'F':
            arq = pasta / f'corpus{n}.txt'
            arq.write_text(' '.join(s.choice(PALAVRAS) for _ in range(40 + 20 * n)) + '\n', encoding='utf-8')
            saida.append([arq.name])
        elif bloco == 'G':
            saida.append([('H', 'HZH', 'XHZ')[n]])
    return saida


ESPERADO = {  # a saída certa de cada caso, sem o programa que a produz
    'A': [["livros 12", "feira 11", "leitor 11"], ["feira 15", "livros 12", "leitor 9"], ["leitor 11", "livros 10", "autor 8"]],
    'B': [["0 00000000", "1 00000001", "-1 11111111", "127 01111111", "-128 10000000"], ["5 00000101", "-5 11111011", "64 01000000"], ["14 00001110", "14 00001110", "-45 11010011", "-79 10110001", "-7 11111001", "19 00010011"]],
    'C': [["ana 294.05", "bia 178.39", "caio 93.00"], ["ana 132.83", "bia 111.27", "caio 122.82", "davi 185.64"], ["ana 169.45", "bia 103.00", "caio 132.08", "eva 150.07"]],
    'D': [["3.0000 1.0000"], ["2.9997 1.0000"], ["2.6021 1.1583"]],
    'E': [["0.875"], ["0.938"], ["0.938"]],
    'F': [["to 10", "or 9", "ei 8"], ["li 20", "to 20", "or 17"], ["to 26", "li 20", "ra 20"]],
    'G': [["0.500 0.500"], ["0.000 1.000"], ["0.500 0.500"]],
}

# ---------- o registro ----------

def ler():
    if REGISTRO.exists():
        return json.loads(REGISTRO.read_text(encoding='utf-8'))
    return {'testes': {}, 'tarefas': {}, 'volumes': {}}


def gravar(r):
    REGISTRO.write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


# ---------- os comandos ----------

def blocos(_):
    print('bloco | assunto | volumes | tarefa')
    for b, (nome, vols) in BLOCOS.items():
        print(f'{b} | {nome} | {vols} | {TAREFAS[b][0].split()[0]}')


# Na forma 2, a letra certa de cada questão: cada letra 2 ou 3 vezes por bloco, nunca repetida em
# questões seguidas.
ALVO2 = {'A': 'bdacbcadab', 'B': 'cabdadcbca', 'C': 'dbcabdacbd', 'D': 'acbdcabdbc',
         'E': 'bdcadbacdb', 'F': 'cadbcdbacb', 'G': 'dbacadcbad'}


def embaralhadas(b, forma=1):
    """As questões do bloco com as opções numa ordem fixa, sorteada uma vez: a letra certa
    não fica sempre no mesmo lugar. A forma 2 cobre as mesmas páginas com outras questões."""
    saida = []
    banco = QUESTOES[b] if forma == 1 else QUESTOES2[b]
    for n, (q, opcoes, certa, vol, pagina) in enumerate(banco):
        ordem = list(range(4))
        random.Random(f'{b}{n}' if forma == 1 else f'{b}{n}-2').shuffle(ordem)
        if forma == 2:
            p, alvo = ordem.index('abcd'.index(certa)), 'abcd'.index(ALVO2[b][n])
            ordem[p], ordem[alvo] = ordem[alvo], ordem[p]
        nova = 'abcd'[ordem.index('abcd'.index(certa))]
        saida.append((q, [opcoes[i] for i in ordem], nova, vol, pagina))
    return saida


def acertos(x):
    return x if isinstance(x, int) else x['acertos']


def teste(op):
    b = op.bloco
    hist0 = ler()['testes'].get(b, [])
    forma = op.forma or (1 if not hist0 else 2)
    qs = embaralhadas(b, forma)
    if op.respostas:
        dadas = list(op.respostas.lower())
        if len(dadas) != len(qs):
            sys.exit(f'São {len(qs)} respostas, uma letra por questão.')
    else:
        dadas = []
        for n, (q, opcoes, *_rest) in enumerate(qs, 1):
            print(f'\n{n}. {q}')
            for letra, o in zip('abcd', opcoes):
                print(f'   {letra}) {o}')
            r = ''
            while r not in ('a', 'b', 'c', 'd'):
                r = input('resposta: ').strip().lower()
            dadas.append(r)
    certas = [d == q[2] for d, q in zip(dadas, qs)]
    r = ler()
    hist = r['testes'].setdefault(b, [])
    hist.append({'forma': forma, 'acertos': sum(certas)})
    gravar(r)
    fase = 'entrada' if len(hist) == 1 else 'saída'
    print(f'bloco {b}, {BLOCOS[b][0]} | forma {forma} | {sum(certas)} de {len(qs)} | conta como {fase}')
    if fase == 'saída':
        print(f'entrada {acertos(hist[0])} de {len(qs)} | ganho {sum(certas) - acertos(hist[0]):+d}')
    for n, (ok, q) in enumerate(zip(certas, qs), 1):
        if not ok:
            print(f'  questão {n}: rever o volume {q[3]}, página "{q[4]}"')


def tarefas_de(r, b):
    """As tentativas da tarefa; um registro antigo guardava só passou ou não."""
    t = r['tarefas'].get(b, [])
    return [{'passou': t}] if isinstance(t, bool) else t


def tarefa(op):
    b = op.bloco
    if op.programa is None:
        print(f'tarefa {b}: {TAREFAS[b][0]}')
        print(TAREFAS[b][1])
        return
    prog = Path(op.programa).resolve()
    if not prog.exists():
        sys.exit(f'Não achei {op.programa}.')
    print(f'tarefa {b}: {TAREFAS[b][0]}')
    passou = True
    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d)
        for n, args in enumerate(casos(b, pasta), 1):
            esperado = ESPERADO[b][n - 1]
            try:
                p = subprocess.run([sys.executable, str(prog), *args], cwd=pasta, capture_output=True,
                                   text=True, timeout=20)
                obtido = [l.strip() for l in p.stdout.strip().split('\n') if l.strip()]
                if p.returncode != 0:
                    obtido.append(f'(código de saída {p.returncode})')
            except subprocess.TimeoutExpired:
                obtido = ['(passou de 20 segundos)']
            if obtido == esperado:
                print(f'  caso {n}: passou')
            else:
                passou = False
                print(f'  caso {n}: não passou | argumentos: {" ".join(args)}')
                print(f'    esperado: {" / ".join(esperado)}')
                print(f'    obtido:   {" / ".join(obtido) or "(nada)"}')
                break
    r = ler()
    tentativas = tarefas_de(r, b)
    versao = hashlib.sha256(prog.read_bytes()).hexdigest()[:8]   # que versão do programa
    tentativas.append({'passou': passou, 'versao': versao})
    r['tarefas'][b] = tentativas
    gravar(r)
    print('resultado:', 'passou' if passou else 'não passou; corrija e rode de novo')


def lido(op):
    r = ler()
    r['volumes'][str(op.volume)] = op.horas
    gravar(r)
    print(f'volume {op.volume} marcado como lido' + (f', em {op.horas:g} horas' if op.horas else ''))


def resumo(_):
    r = ler()
    print('bloco | entrada | saída | ganho | tarefa: primeira, última, melhor, tentativas')
    for b in BLOCOS:
        h = [acertos(x) for x in r['testes'].get(b, [])]
        ent = f'{h[0]} de 10' if h else '-'
        sai = f'{h[-1]} de 10' if len(h) > 1 else '-'
        ganho = f'{h[-1] - h[0]:+d}' if len(h) > 1 else '-'
        ts = tarefas_de(r, b)
        nome = lambda t: 'passou' if t['passou'] else 'não passou'
        melhor = {'passou': any(t['passou'] for t in ts)}
        tar = f'{nome(ts[0])}, {nome(ts[-1])}, {nome(melhor)}, {len(ts)}' if ts else '-'
        print(f'{b} | {ent} | {sai} | {ganho} | {tar}')
    v = r['volumes']
    horas = sum(x for x in v.values() if x)
    lista = ', '.join(sorted(v, key=int)) or 'nenhum'
    print(f'volumes lidos: {len(v)} ({lista}) | horas anotadas: {horas:g}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = cli.add_subparsers(dest='cmd', required=True)
    sub.add_parser('blocos')
    t = sub.add_parser('teste')
    t.add_argument('bloco', choices=list(BLOCOS))
    t.add_argument('--respostas')
    t.add_argument('--forma', type=int, choices=[1, 2],
                   help='sem esta opção: a forma 1 na primeira vez, a 2 depois')
    k = sub.add_parser('tarefa')
    k.add_argument('bloco', choices=list(BLOCOS))
    k.add_argument('programa', nargs='?', help='sem ele, mostra o enunciado')
    li = sub.add_parser('lido')
    li.add_argument('volume', type=int)
    li.add_argument('--horas', type=float, default=0)
    sub.add_parser('resumo')
    op = cli.parse_args()
    {'blocos': blocos, 'teste': teste, 'tarefa': tarefa, 'lido': lido, 'resumo': resumo}[op.cmd](op)


if __name__ == '__main__':
    main()
