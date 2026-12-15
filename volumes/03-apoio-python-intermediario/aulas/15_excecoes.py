class PrecoInvalido(ValueError):
    pass

def converter(texto, linha):
    try:
        return int(texto)
    except ValueError as erro:
        raise PrecoInvalido(f"Linha {linha}: {texto!r}") from erro

try:
    converter("seis", 4)
except PrecoInvalido as erro:
    print(erro)
    print(type(erro.__cause__).__name__)
