# Bloco C · O serviço da feira

Solução comentada do problema aberto do volume 13. O serviço com falhas está em `servico.py`; a versão corrigida, em `servico_corrigido.py`. O script `atacar.py` sobe os dois em portas livres de 127.0.0.1, faz os mesmos seis pedidos a cada um e imprime a tabela de `saida.txt`. Tudo usa só a biblioteca padrão e nada sai do computador.

```
python3 atacar.py
```

## As falhas

| Falha | Onde, em `servico.py` | O que um atacante consegue |
|---|---|---|
| Injeção de SQL | `GET /livros` monta o SQL com uma f-string | Ler qualquer tabela, inclusive a de usuários |
| Erro detalhado | O `except` devolve `traceback.format_exc()` | Ver o código, o caminho dos arquivos e o comando que falhou |
| Senhas em texto puro | Tabela `usuarios`, coluna `senha` | Quem lê o banco tem as senhas, que muitas pessoas repetem em outros serviços |
| Tentativas sem limite | `POST /entrar` responde 401 quantas vezes for chamado | Testar uma lista de senhas comuns contra cada usuário |
| Corpo sem limite | `self.rfile.read(tamanho)` com o tamanho que o cliente anuncia | Prender uma thread do servidor e, com muitos pedidos, a memória |
| JSON sem validação | `json.loads` fora de qualquer `try` | Derrubar a conexão com um corpo malformado |

A comparação com `==` também é uma falha, menor: o tempo de resposta varia com o número de caracteres iguais. Com senhas guardadas como resumo, ela perde o efeito, porque o atacante não controla o resumo que é comparado.

## A demonstração

| Teste | `servico.py` | `servico_corrigido.py` |
|---|---|---|
| 1 · injeção de SQL | 200, devolve as senhas | 200, lista vazia |
| 2 · aspa solta no autor | 500, devolve o traceback | 200, lista vazia |
| 3 · sete senhas erradas | responde aos 7, sem bloqueio | bloqueia no chute 6 |
| 4 · anuncia corpo de 100 MB | fica esperando (sem resposta em 3 s) | 413, recusa |
| 5 · corpo que não é JSON | derruba a conexão | 400 |
| 6 · senha certa (gerencia) | 200 | 200 |

O teste 1 envia como autor `x' UNION SELECT usuario, senha FROM usuarios --`. A aspa fecha o texto, o UNION acrescenta as linhas da tabela de usuários e o `--` transforma o resto em comentário. O teste 6 confirma que a correção não impede a entrada de quem tem a senha certa. Ele usa o usuário gerencia porque a bia já está bloqueada pelo teste 3.

## As correções

1. **Consulta parametrizada.** `WHERE autor = ?`, com o valor no segundo argumento de `execute`, como na Parte IV do volume 13. O texto do autor nunca vira parte do comando.
2. **Erro genérico.** O cliente recebe `{"erro": "falha interna"}`. O detalhe, se for preciso, vai para o registro do servidor, não para a resposta.
3. **Senhas como resumo com sal.** `hashlib.scrypt` com n = 2¹⁷, a escolha da Parte II do volume 13 quando a Argon2id não está disponível. Cada usuário tem um sal de 16 bytes. A comparação usa `hmac.compare_digest`. Um usuário que não existe também passa pelo scrypt, com um sal fixo, para que o tempo de resposta não revele quais usuários existem.
4. **Limite de tentativas.** Depois de cinco erros seguidos, o usuário fica bloqueado por 60 segundos e recebe 429. Um acerto zera a contagem.
5. **Limite do corpo.** Acima de 2.048 bytes anunciados, a resposta é 413 antes de qualquer leitura. O atributo `timeout = 10` fecha a conexão de um cliente que anuncia um tamanho e não o envia.
6. **Validação.** O corpo precisa ser JSON com `usuario` e `senha`; qualquer outra coisa recebe 400.

## O que a correção não resolve

- **O bloqueio por usuário tem um custo.** Quem conhece o nome de um usuário pode bloqueá-lo de propósito, errando cinco vezes por minuto. Serviços reais combinam o limite por usuário com um limite por endereço de origem e com um segundo fator.
- **A contagem vive na memória do processo.** Ela se perde quando o serviço reinicia e não é compartilhada entre duas cópias do serviço.
- **O token não é verificado em lugar nenhum.** O serviço entrega um token aleatório, mas nenhuma rota o exige. Uma rota de gerente teria de conferir o token e o papel a cada pedido.
- **Não há HTTPS.** Em 127.0.0.1 a senha não passa pela rede; em qualquer outro endereço, passaria às claras. A Parte III do volume 13 trata disso.
- **Outras soluções valem.** Um limite diferente, um bloqueio progressivo ou PBKDF2 com muitas iterações em vez de scrypt são respostas igualmente certas, se cada escolha estiver explicada e a demonstração mostrar a falha fechada.
