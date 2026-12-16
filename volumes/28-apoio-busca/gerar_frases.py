"""Produz treino/frases.txt: frases sobre a rotina de uma feira de livros, montadas por moldes.

Em cada molde, uma lacuna entre chaves é preenchida por uma das palavras de um grupo. Palavras do
mesmo grupo aparecem, por isso, nos mesmos contextos. É o que um texto grande oferece de graça a
um modelo real, e que aqui precisa ser fabricado, porque o acervo tem só 46 trechos.
"""

import random
from pathlib import Path

from base import RAIZ, SEMENTE

GRUPOS = {
    "retirar": ["retirar", "buscar", "pegar"],
    "retirada": ["retirada", "busca"],
    "reserva": ["reserva", "encomenda"],
    "reservar": ["reservar", "encomendar"],
    "reservei": ["reservei", "encomendei"],
    "livro": ["livro", "exemplar", "título", "volume"],
    "banca": ["banca", "barraca"],
    "prazo": ["prazo", "limite"],
    "devolucao": ["devolução", "reembolso", "estorno"],
    "arrependeu": ["se arrependeu", "desistiu"],
    "arrependi": ["me arrependi", "desisti"],
    "desconto": ["desconto", "abatimento"],
    "estudante": ["estudante", "aluno", "universitário"],
    "defeito": ["defeito", "dano", "problema"],
    "rasgadas": ["rasgadas", "soltas", "manchadas", "amassadas"],
    "folhas": ["folhas", "páginas", "capas"],
    "animal": ["animal", "cachorro", "cão", "gato", "bicho"],
    "entrega": ["entrega", "remessa"],
    "mandar": ["mandar", "enviar", "entregar"],
    "mandam": ["mandam", "enviam", "entregam"],
    "casa": ["casa", "residência", "moradia"],
    "comer": ["comer", "lanchar", "almoçar"],
    "lanche": ["lanche", "almoço", "café"],
    "carro": ["carro", "automóvel", "veículo"],
    "parar": ["parar", "estacionar"],
    "bebe": ["bebê", "neném"],
    "fraldario": ["fraldário", "trocador"],
    "wifi": ["wifi", "sinal"],
    "internet": ["internet", "rede"],
    "conectar": ["conectar", "ligar"],
    "menor": ["menor", "filho", "menino", "garoto"],
    "sozinho": ["sozinho", "desacompanhado"],
    "responsavel": ["responsável", "adulto", "acompanhante"],
    "autor": ["autor", "escritor", "poeta"],
    "assinar": ["assinar", "autografar"],
    "autografos": ["autógrafos", "assinaturas", "dedicatórias"],
    "esqueci": ["esqueci", "perdi", "deixei"],
    "objeto": ["casaco", "guarda-chuva", "celular", "chapéu", "objeto"],
    "achados": ["achados", "perdidos", "encontrados"],
    "acabou": ["acabou", "esgotou", "sumiu"],
    "esgotado": ["esgotado", "indisponível", "em falta"],
    "pagar": ["pagar", "quitar"],
    "dinheiro": ["dinheiro", "cartão", "pix"],
    "abre": ["abre", "funciona", "atende"],
    "fecha": ["fecha", "encerra"],
    "dia": ["segunda", "terça", "quarta", "quinta", "sexta"],
    "hora": ["10h", "11h", "12h", "16h", "17h", "18h"],
    "pessoa": ["pessoa", "cliente", "visitante", "leitora"],
    "recepcao": ["recepção", "portaria"],
    "embrulho": ["embrulho", "pacote"],
    "transporte": ["metrô", "ônibus", "trem"],
    "genero": ["poesia", "ficção", "arte", "culinária", "história", "viagem", "jardinagem"],
    "tecnico": ["técnico", "didático"],
    "infantil": ["infantil", "ilustrado"],
}

MOLDES = [
    # retirada e reserva
    "a {pessoa} pode {retirar} a {reserva} na {banca} até sexta",
    "para {retirar} o {livro} leve o comprovante da {reserva}",
    "o {prazo} para {retirar} a {reserva} termina na sexta às 18h",
    "{reservei} um {livro} e quero {retirar} na {banca}",
    "a {retirada} da {reserva} é feita na {banca} com o comprovante",
    "quem não {retirar} o {livro} no {prazo} perde a {reserva}",
    "cada {pessoa} pode {reservar} dois exemplares do mesmo {livro}",
    "é possível {reservar} o {livro} na {banca} ou pelo site",
    "o {livro} que {reservei} já chegou e posso {retirar}",
    "depois do {prazo} a {reserva} é cancelada e o {livro} volta ao estoque",
    "até quando posso {retirar} o que {reservei}",
    # devolução
    "a {pessoa} {arrependeu} da compra e pediu {devolucao}",
    "{arrependi} do {livro} e quero {devolucao}",
    "não há {devolucao} depois que o {livro} foi retirado",
    "só existe {devolucao} do valor quando o {livro} tem {defeito}",
    "quem {arrependeu} depois de {retirar} o {livro} não tem {devolucao}",
    "pedi {devolucao} porque {arrependi} da compra",
    "comprei, {arrependi} e pedi {devolucao}",
    # defeito
    "o {livro} veio com {folhas} {rasgadas} e tem {defeito}",
    "{livro} com {folhas} {rasgadas} é substituído sem custo",
    "um {defeito} de impressão deixa as {folhas} {rasgadas}",
    "a {banca} substitui o {livro} com {defeito} enquanto houver estoque",
    "se o {livro} tem {defeito} e não há estoque o valor é restituído",
    "as {folhas} vieram {rasgadas} e pedi a substituição por {defeito}",
    # desconto
    "o {estudante} tem {desconto} de dez por cento com comprovante",
    "há {desconto} para {estudante} e para professor",
    "o {desconto} do {estudante} não se soma a promoções",
    "mostrei a carteira de {estudante} e ganhei {desconto}",
    "professor e {estudante} pagam menos por causa do {desconto}",
    # animais
    "não é permitido entrar com {animal} na feira",
    "o {animal} não pode entrar, só cães-guia",
    "a {pessoa} deixou o {animal} fora do pavilhão",
    "quero levar meu {animal} mas a entrada de animais é proibida",
    "apenas o cão-guia entra, outro {animal} fica do lado de fora",
    # entrega
    "a feira não faz {entrega} em domicílio",
    "não {mandam} o {livro} para a {casa} da {pessoa}",
    "quem quer {mandar} o {livro} para {casa} precisa {retirar} na {banca}",
    "não existe {entrega} em domicílio, toda {reserva} é retirada na {banca}",
    "perguntei se {mandam} a {reserva} para a minha {casa}",
    "a {entrega} em domicílio levaria o {livro} até a {casa}",
    # alimentação
    "a praça de alimentação fica no segundo piso",
    "para {comer} um {lanche} suba à praça de alimentação",
    "a {pessoa} foi {comer} na praça de alimentação",
    "o {lanche} é servido na praça de alimentação até as 17h",
    "não se pode {comer} perto das estantes, só na praça de alimentação",
    "quero {comer} um {lanche} antes de ver os livros",
    "onde posso {comer} um {lanche} no pavilhão",
    # estacionamento
    "o estacionamento do pavilhão é pago e tem duzentas vagas",
    "quem vem de {carro} pode {parar} no estacionamento",
    "há vagas para {parar} o {carro} no estacionamento",
    "vim de {carro} e procurei onde {parar}",
    "o {carro} fica no estacionamento e a bicicleta no bicicletário",
    # fraldário
    "o {fraldario} fica no primeiro piso ao lado do espaço infantil",
    "para trocar o {bebe} use o {fraldario}",
    "há um {fraldario} para trocar a fralda do {bebe}",
    "a mãe procurou o {fraldario} para trocar o {bebe}",
    "o {bebe} pode ser trocado no {fraldario} do primeiro piso",
    # internet
    "a rede sem fio feiralivros é aberta e não pede senha",
    "para {conectar} o celular no {wifi} escolha a rede feiralivros",
    "o {wifi} da feira não tem senha",
    "a {internet} sem fio da feira é aberta",
    "a {pessoa} quis {conectar} o celular na {internet}",
    "o {wifi} é a {internet} sem fio do pavilhão",
    # crianças
    "o {menor} de até doze anos entra com um {responsavel}",
    "um {menor} não pode ficar {sozinho} na feira",
    "meu {menor} de oito anos precisa de um {responsavel}",
    "o {responsavel} acompanha a criança no espaço infantil",
    "nenhum {menor} entra {sozinho}, sempre com um {responsavel}",
    "menores de doze anos não ficam sozinhos",
    # autógrafos
    "o {autor} vai {assinar} os livros no sábado às 16h",
    "a sessão de {autografos} acontece no auditório",
    "o {autor} dá {autografos} no sábado",
    "quero que o {autor} venha {assinar} meu {livro}",
    "a fila para {autografos} do {autor} segue a ordem de chegada",
    "no sábado o {autor} vai {assinar} no auditório",
    # achados e perdidos
    "{esqueci} meu {objeto} no pavilhão e fui à {recepcao}",
    "objetos {achados} ficam na {recepcao} por trinta dias",
    "quem perdeu um {objeto} procura os {achados} na {recepcao}",
    "a {recepcao} guarda o {objeto} que alguém perdeu",
    "{esqueci} o {objeto} e ele estava nos {achados}",
    # esgotado
    "o {livro} {acabou} e entrei na lista de espera",
    "quando o {livro} está {esgotado} há lista de espera",
    "o {livro} que eu queria {acabou}",
    "um {livro} {esgotado} volta quando há reposição",
    "a {pessoa} é avisada por e-mail quando o {livro} {esgotado} chega",
    "se o {livro} {acabou}, peça para entrar na lista de espera",
    # pagamento
    "o pagamento pode ser em {dinheiro}",
    "é possível {pagar} com {dinheiro} na {banca}",
    "a {reserva} do site exige {pagar} no ato",
    "na {banca} dá para {pagar} na {retirada}",
    "aceitamos {dinheiro} como pagamento",
    # funcionamento
    "a feira {abre} na {dia} às {hora}",
    "a feira {fecha} às 18h",
    "na {dia} a feira {abre} das 10h às 18h",
    "aos domingos a feira não {abre}",
    "o espaço infantil {fecha} às 17h",
    # presente e nota
    "o {embrulho} para presente é gratuito na {banca}",
    "pedi um {embrulho} porque o {livro} é um presente",
    "a nota fiscal sai no ato da compra",
    "a segunda via da nota é pedida na {banca} com o cpf",
    "guarde a nota da compra do {livro}",
    # transporte e acesso
    "dá para chegar de {transporte} ao pavilhão",
    "a estação do {transporte} fica perto da entrada",
    "a rampa e o elevador levam ao segundo piso",
    "cadeiras de rodas são emprestadas na {recepcao}",
    "quem usa cadeira de rodas sobe pela rampa",
    # catálogo
    "um {livro} de {genero} com muitas páginas",
    "o {livro} {tecnico} explica com exemplos",
    "um {livro} {infantil} com ilustrações para a criança",
    "procuro um {livro} de {genero} para presente",
    "o {livro} de {genero} está na estante do fundo",
]


def gerar(n=3000, semente=SEMENTE):
    sorteio = random.Random(semente)
    frases = []
    for _ in range(n):
        molde = sorteio.choice(MOLDES)
        frase = molde
        while "{" in frase:
            a = frase.index("{"); b = frase.index("}")
            frase = frase[:a] + sorteio.choice(GRUPOS[frase[a + 1:b]]) + frase[b + 1:]
        frases.append(frase)
    return frases


if __name__ == "__main__":
    frases = gerar()
    pasta = RAIZ / "treino"; pasta.mkdir(exist_ok=True)
    (pasta / "frases.txt").write_text("\n".join(frases) + "\n", encoding="utf-8")
    print("moldes |", len(MOLDES), "| grupos |", len(GRUPOS), "| frases |", len(frases))
    print("palavras |", sum(len(f.split()) for f in frases))
    for f in frases[:5]:
        print("  " + f)
