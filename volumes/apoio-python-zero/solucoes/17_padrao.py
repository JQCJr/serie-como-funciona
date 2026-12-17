def com_taxa(valor, taxa=10):
    return valor + valor * taxa // 100

print(com_taxa(1000))
print(com_taxa(1000, taxa=5))
