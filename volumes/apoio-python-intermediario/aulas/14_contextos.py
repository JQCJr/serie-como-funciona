from io import StringIO

with StringIO("650\n350\n") as entrada:
    total = sum(int(linha) for linha in entrada)
    print(total, entrada.closed)
print(entrada.closed)
