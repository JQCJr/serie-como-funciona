def mostrar(valores, formatar):
    return formatar(sum(valores))

def centavos(total):
    return f"{total} ct"

def reais(total):
    return f"R$ {total // 100},{total % 100:02d}"

compras = [650, 480]
print(mostrar(compras, centavos))
print(mostrar(compras, reais))
