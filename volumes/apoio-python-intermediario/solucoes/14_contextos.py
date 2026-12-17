from contextlib import contextmanager

@contextmanager
def etapa():
    print("Início")
    try:
        yield
    finally:
        print("Fim")

try:
    with etapa():
        raise ValueError("preço inválido")
except ValueError as erro:
    print(erro)
