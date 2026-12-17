def em_reais(centavos):
    return f"R$ {centavos // 100},{centavos % 100:02d}"

class Relatorio:
    def __init__(self, formatar):
        self.formatar = formatar

    def linha(self, valores):
        return self.formatar(sum(valores))

tela = Relatorio(em_reais)
print(tela.linha([650, 350]))
