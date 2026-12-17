"""O seu progresso na série: um teste por bloco, uma tarefa sem consulta e o registro do
que você leu. Só a biblioteca padrão; nada sai do seu Mac.

Uso: python3 progresso.py blocos                       (os sete blocos e seus volumes)
     python3 progresso.py teste A [--respostas abcd...] (dez questões do bloco A)
     python3 progresso.py tarefa A contar.py            (confere o seu programa)
     python3 progresso.py lido 12 [--horas 5]           (marca o volume 12 como lido)
     python3 progresso.py resumo                        (o registro inteiro)
O registro fica em progresso.json, nesta pasta. O primeiro teste de um bloco conta como
entrada; o último, como saída. A diferença é o que o bloco ensinou.
"""

import argparse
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

TAREFAS = {
    'A': ('contar.py ARQUIVO', 'Imprime as três palavras mais frequentes do arquivo, uma por linha: palavra e contagem, separadas por um espaço. Palavra é uma sequência de letras, acentuadas ou não, em minúsculas. No empate, a ordem de sorted.'),
    'B': ('bits.py N [N ...]', 'Para cada inteiro de −128 a 127, imprime o número e os seus 8 bits em complemento de dois: -1 11111111.'),
    'C': ('total.py ARQUIVO.csv', 'O arquivo tem o cabeçalho cliente,valor. Imprime cada cliente e o total gasto, com duas casas, em ordem alfabética: ana 12.50.'),
    'D': ('descida.py TAXA PASSOS', 'Minimiza f(x) = (x − 3)² + 1 por descida de gradiente, a partir de x = 0. Imprime x e f(x) com quatro casas: 2.9999 1.0000.'),
    'E': ('vizinhos.py TREINO.csv TESTE.csv', 'Os arquivos têm o cabeçalho x,y,classe. Classifica cada ponto do teste pela maioria dos 3 vizinhos mais próximos do treino, na distância comum; na distância empatada, vale a ordem do arquivo. Imprime a acurácia com três casas: 0.875.'),
    'F': ('pares.py ARQUIVO', 'Conta os pares de caracteres vizinhos dentro de cada palavra (palavras separadas por espaços). Imprime os três pares mais frequentes e a contagem; no empate, a ordem de sorted. É o primeiro passo do BPE.'),
    'G': ('qubit.py PORTAS', 'Começa em |0⟩ e aplica as portas da sequência, da esquerda para a direita: H, X ou Z. Imprime a probabilidade de medir 0 e a de medir 1, com três casas: 0.500 0.500.'),
}


# ---------- as respostas de referência das tarefas ----------

def ref_A(args, pasta):
    texto = (pasta / args[0]).read_text(encoding='utf-8').lower()
    conta = {}
    for p in re.findall(r'[^\W\d_]+', texto):
        conta[p] = conta.get(p, 0) + 1
    top = sorted(conta.items(), key=lambda c: (-c[1], c[0]))[:3]
    return [f'{p} {n}' for p, n in top]


def ref_B(args, pasta):
    return [f'{n} {int(n) & 0xFF:08b}' for n in args]


def ref_C(args, pasta):
    total = {}
    linhas = (pasta / args[0]).read_text(encoding='utf-8').strip().split('\n')[1:]
    for l in linhas:
        c, v = l.split(',')
        total[c] = total.get(c, 0.0) + float(v)
    return [f'{c} {total[c]:.2f}' for c in sorted(total)]


def ref_D(args, pasta):
    taxa, passos, x = float(args[0]), int(args[1]), 0.0
    for _ in range(passos):
        x -= taxa * 2 * (x - 3)
    return [f'{x:.4f} {(x - 3) ** 2 + 1:.4f}']


def ler_pontos(arq):
    linhas = arq.read_text(encoding='utf-8').strip().split('\n')[1:]
    return [(float(a), float(b), c) for a, b, c in (l.split(',') for l in linhas)]


def ref_E(args, pasta):
    treino, teste = ler_pontos(pasta / args[0]), ler_pontos(pasta / args[1])
    certos = 0
    for x, y, c in teste:
        perto = sorted(treino, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[:3]
        votos = [p[2] for p in perto]
        certos += max(sorted(set(votos)), key=votos.count) == c
    return [f'{certos / len(teste):.3f}']


def ref_F(args, pasta):
    conta = {}
    for p in (pasta / args[0]).read_text(encoding='utf-8').split():
        for a, b in zip(p, p[1:]):
            conta[a + b] = conta.get(a + b, 0) + 1
    top = sorted(conta.items(), key=lambda c: (-c[1], c[0]))[:3]
    return [f'{p} {n}' for p, n in top]


def ref_G(args, pasta):
    a0, a1, r = 1.0, 0.0, 2 ** -0.5
    for porta in args[0]:
        if porta == 'H':
            a0, a1 = r * (a0 + a1), r * (a0 - a1)
        elif porta == 'X':
            a0, a1 = a1, a0
        elif porta == 'Z':
            a1 = -a1
    return [f'{a0 * a0:.3f} {a1 * a1:.3f}']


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


def embaralhadas(b):
    """As questões do bloco com as opções numa ordem fixa, sorteada uma vez: a letra certa
    não fica sempre no mesmo lugar."""
    saida = []
    for n, (q, opcoes, certa, vol, pagina) in enumerate(QUESTOES[b]):
        ordem = list(range(4))
        random.Random(f'{b}{n}').shuffle(ordem)
        nova = 'abcd'[ordem.index('abcd'.index(certa))]
        saida.append((q, [opcoes[i] for i in ordem], nova, vol, pagina))
    return saida


def teste(op):
    b = op.bloco
    qs = embaralhadas(b)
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
    hist.append(sum(certas))
    gravar(r)
    fase = 'entrada' if len(hist) == 1 else 'saída'
    print(f'bloco {b}, {BLOCOS[b][0]} | {sum(certas)} de {len(qs)} | conta como {fase}')
    if fase == 'saída':
        print(f'entrada {hist[0]} de {len(qs)} | ganho {hist[-1] - hist[0]:+d}')
    for n, (ok, q) in enumerate(zip(certas, qs), 1):
        if not ok:
            print(f'  questão {n}: rever o volume {q[3]}, página "{q[4]}"')


def tarefa(op):
    b, prog = op.bloco, Path(op.programa).resolve()
    if not prog.exists():
        sys.exit(f'Não achei {op.programa}.')
    ref = globals()['ref_' + b]
    print(f'tarefa {b}: {TAREFAS[b][0]}')
    passou = True
    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d)
        for n, args in enumerate(casos(b, pasta), 1):
            esperado = ref(args, pasta)
            try:
                p = subprocess.run([sys.executable, str(prog), *args], cwd=pasta, capture_output=True,
                                   text=True, timeout=20)
                obtido = [l.strip() for l in p.stdout.strip().split('\n') if l.strip()]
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
    r['tarefas'][b] = passou or r['tarefas'].get(b, False)
    gravar(r)
    print('resultado:', 'passou' if passou else 'não passou; corrija e rode de novo')


def lido(op):
    r = ler()
    r['volumes'][str(op.volume)] = op.horas
    gravar(r)
    print(f'volume {op.volume} marcado como lido' + (f', em {op.horas:g} horas' if op.horas else ''))


def resumo(_):
    r = ler()
    print('bloco | entrada | saída | ganho | tarefa')
    for b in BLOCOS:
        h = r['testes'].get(b, [])
        ent = f'{h[0]} de 10' if h else '-'
        sai = f'{h[-1]} de 10' if len(h) > 1 else '-'
        ganho = f'{h[-1] - h[0]:+d}' if len(h) > 1 else '-'
        tar = {True: 'passou', False: 'não passou'}.get(r['tarefas'].get(b), '-')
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
    k = sub.add_parser('tarefa')
    k.add_argument('bloco', choices=list(BLOCOS))
    k.add_argument('programa')
    li = sub.add_parser('lido')
    li.add_argument('volume', type=int)
    li.add_argument('--horas', type=float, default=0)
    sub.add_parser('resumo')
    op = cli.parse_args()
    {'blocos': blocos, 'teste': teste, 'tarefa': tarefa, 'lido': lido, 'resumo': resumo}[op.cmd](op)


if __name__ == '__main__':
    main()
