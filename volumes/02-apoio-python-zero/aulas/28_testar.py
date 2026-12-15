def tem_desconto(total):
    return total >= 100

assert not tem_desconto(99)
assert tem_desconto(100)
assert tem_desconto(101)
print("Três casos passaram.")
