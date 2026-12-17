"""Uma tentativa da tarefa A que quase passa: conta certo, mas esquece o empate."""
import re
import sys

texto = open(sys.argv[1], encoding='utf-8').read().lower()
conta = {}
for p in re.findall(r'[^\W\d_]+', texto):
    conta[p] = conta.get(p, 0) + 1
for p, n in sorted(conta.items(), key=lambda c: -c[1])[:3]:
    print(p, n)
