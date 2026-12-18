def reais_para_centavos(texto):
    reais, separador, fracao = texto.strip().partition(",")
    if not reais.isdecimal():
        raise ValueError("Informe os reais em algarismos.")
    if separador:
        if not fracao.isdecimal() or len(fracao) > 2:
            raise ValueError("Use uma ou duas casas decimais.")
    return int(reais) * 100 + int(fracao.ljust(2, "0"))

for texto in ["6", "6,5", "6,05", "6,"]:
    try:
        print(reais_para_centavos(texto))
    except ValueError as erro:
        print(erro)
