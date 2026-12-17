def pode_entrar(idade):
    return idade >= 16

assert not pode_entrar(15)
assert pode_entrar(16)
assert pode_entrar(17)
print("OK")
