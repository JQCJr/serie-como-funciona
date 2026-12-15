"""Compara o TF-IDF de busca.py com o do scikit-learn, usando o mesmo preparo de texto.

Requer: python3 -m pip install scikit-learn
"""

import sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from base import ler_acervo, ler_perguntas, termos  # noqa: E402
from busca import Lexica                             # noqa: E402

acervo = ler_acervo()
textos = [t["titulo"] + ". " + t["texto"] for t in acervo]
vetorizador = TfidfVectorizer(analyzer=termos)
matriz = vetorizador.fit_transform(textos)
nossa = Lexica(acervo, "tfidf")

pergunta = "Qual é o prazo de retirada dos livros reservados?"
da_biblioteca = (matriz @ vetorizador.transform([pergunta]).T).toarray().ravel()
do_programa = nossa.pontos(pergunta)
print("palavras distintas | scikit-learn", len(vetorizador.vocabulary_), "| busca.py", len(nossa.df))
for ident in ("REG-3", "REG-4", "REG-6"):
    i = nossa.ids.index(ident)
    print(f"{ident} | scikit-learn {da_biblioteca[i]:.4f} | busca.py {do_programa[i]:.4f}")
maior = max(abs(a - b) for p in ler_perguntas()
            for a, b in zip((matriz @ vetorizador.transform([p["texto"]]).T).toarray().ravel(), nossa.pontos(p["texto"])))
print(f"maior diferença nas 36 perguntas e 46 trechos | {maior:.6f}")
