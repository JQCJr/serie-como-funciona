def debitar(saldo, valor):
    saldo = saldo - valor
    return saldo

saldo = 20
novo = debitar(saldo, 6)
print(saldo, novo)
