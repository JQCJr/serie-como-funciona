"""Confere um volume da Série Como funciona contra o que foi impresso no PDF.

Uso, na pasta do repositório:
    python3 conferir.py 18          um volume
    python3 conferir.py 18 -v       mostra as diferenças
    python3 conferir.py apoio-dados o mesmo volume, pelo nome da pasta (o número muda
                                    quando um volume entra no meio da série; a pasta, não)
    python3 conferir.py todos       os 39 volumes, um depois do outro
    python3 conferir.py todos --leves   só os que usam a biblioteca padrão (a conferência do GitHub Actions)
    python3 conferir.py lista       os volumes e o modo de conferência de cada um
    python3 conferir.py 28 --gravar-mac   num Mac: guarda em ferramentas/mac/ as saídas que
                                    diferem das da montagem, como referência do Mac
    python3 conferir.py todos --outro-mac   num Mac com outro chip, como o do GitHub: um comando
                                    que diferiu da montagem também no Mac da referência, e
                                    agora difere dos dois, conta como dependente da máquina

Cada pasta de volume traz um conferencia.json. Há três modos:
- comandos: o programa copia a pasta do volume para uma pasta temporária,
  roda os comandos das páginas e compara o que eles escrevem com o que
  escreveram na montagem do PDF;
- script: volumes de Terminal, Git, redes e banco de dados trazem o
  verificar-guia.zsh, que faz a mesma comparação com os comandos do shell;
  o programa roda esse script e lê o resultado;
- integridade: no volume de HTML, as telas dependem do navegador; o programa
  confere que cada arquivo é o impresso no PDF e que os links entre eles
  levam a arquivos que existem.
Num Mac, os comandos com torch, MLX ou transformers podem escrever números diferentes dos
da montagem, feita no Linux. Quando ferramentas/mac/<pasta>.json traz a saída do mesmo comando
num Mac, a conferência no Mac compara com ela: igual à referência do Mac não conta como diferença.
Só usa a biblioteca padrão do Python.
"""
import hashlib, importlib.util, json, os, re, shlex, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ECO = RAIZ / "ferramentas" / "echo_run.py"
MAC = RAIZ / "ferramentas" / "mac"   # saídas de referência num Mac, uma por pasta de volume
NO_MAC = sys.platform == "darwin"
GRAVAR_MAC = "--gravar-mac" in sys.argv
OUTRO_MAC = "--outro-mac" in sys.argv   # outro chip: o treino longo não se repete número a número


def chave(c):
    """Identifica um comando do conferencia.json entre execuções: página, comando e entrada."""
    return f"{c.get('pagina') or ''} | {c['cmd']}" + (f" | {c['stdin']}" if c.get("stdin") else "")


def volumes():
    v = {}
    for p in sorted((RAIZ / "volumes").iterdir()):
        if (p / "conferencia.json").exists():
            v[json.loads((p / "conferencia.json").read_text(encoding="utf-8"))["volume"]] = p
    return dict(sorted(v.items()))


def modo(dados):
    return "script" if "script" in dados else "integridade" if "integridade" in dados else "comandos"


def ambiente(atalho):
    env = dict(os.environ)
    env.update({"PATH": str(atalho) + os.pathsep + env.get("PATH", ""), "PYTHONDONTWRITEBYTECODE": "1",
                "PYTHONHASHSEED": "0", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8",
                "TZ": "America/Sao_Paulo", "COLUMNS": "80", "NO_COLOR": "1"})
    return env


TEMPO = re.compile(r"( ms\b|\d s \||imagens por segundo|GFLOP|^razão|^tempo)")
NUM = re.compile(r"[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?%?")
PACOTE_RESUMO = re.compile(r"(?<=-)[0-9a-f]{12}(?=\.zip)")  # o resumo no nome do pacote depende dos bits do treino


def _unidade(t):
    """Valor de uma unidade na última casa impressa: 0.01 em 1.25; 1e-07 em 4.8e-06."""
    m, _, e = t.rstrip("%").partition("e")
    casas = len(m.split(".")[1]) if "." in m else 0
    return 10.0 ** ((int(e) if e else 0) - casas)


def _perto(a, b):
    """Duas linhas iguais a menos de arredondamento: o mesmo texto; números inteiros iguais;
    números decimais a até 2 unidades na última casa impressa, ou 0,1% do valor; números abaixo
    de 0,000001 nos dois lados contam como zero (resíduo de arredondamento)."""
    if a == b or (TEMPO.search(a) and TEMPO.search(b)):
        return True
    a, b = PACOTE_RESUMO.sub("#", a), PACOTE_RESUMO.sub("#", b)
    if a == b:
        return True
    if NUM.sub("#", a) != NUM.sub("#", b):
        return False
    for x, y in zip(NUM.findall(a), NUM.findall(b)):
        if x == y:
            continue
        if "." not in x + y and "e" not in x + y:
            return False  # inteiros: contagens, números de título e de passo
        vx, vy = float(x.rstrip("%")), float(y.rstrip("%"))
        if abs(vx) < 1e-6 and abs(vy) < 1e-6:
            continue
        if abs(vx - vy) <= max(2 * _unidade(x), 1e-3 * abs(vx)) * (1 + 1e-9):
            continue
        return False
    return True

def por_comandos(pasta, dados, verboso):
    atalho = Path(tempfile.mkdtemp())
    (atalho / "python3").symlink_to(sys.executable)
    env = ambiente(atalho)
    iguais = difs = pulados = tolerancia = maquina = iguais_mac = 0
    tmp = None
    ref_arq = MAC / f"{pasta.name}.json"
    ref = json.loads(ref_arq.read_text(encoding="utf-8")) if NO_MAC and ref_arq.exists() else {"saidas": {}}
    novas = {}
    for c in dados["checks"]:
        if c.get("maquina"):
            maquina += 1
            continue
        falta = [m for m in c.get("requer", []) if importlib.util.find_spec(m) is None]
        if falta:
            pulados += 1
            print(f"pulado     {c['cmd']}  (pede {', '.join(falta)})")
            continue
        if c["novo"] or tmp is None:
            tmp = Path(tempfile.mkdtemp()) / pasta.name
            if dados.get("arquivos"):  # só o que veio no anexo: arquivos que o leitor gerou ficam de fora
                for rel in dados["arquivos"]:
                    if (pasta / rel).is_file():
                        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(pasta / rel, tmp / rel)
                tmp.mkdir(parents=True, exist_ok=True)
            else:
                shutil.copytree(pasta, tmp, ignore=shutil.ignore_patterns("conferencia.json", "__pycache__"))
        cwd = tmp / c["cwd"] if c["cwd"] else tmp
        args = shlex.split(c["cmd"])
        if args[0] == "python3":
            args[0] = sys.executable
            if c["stdin"] and args[1].endswith(".py"):
                args = [sys.executable, str(ECO)] + args[1:]
        entrada = "\n".join(c["stdin"].split("|")) + "\n" if c["stdin"] else ""
        try:
            r = subprocess.run(args, cwd=cwd, input=entrada, capture_output=True, text=True,
                               timeout=1500, env=env, encoding="utf-8")
            saida = r.stderr if c["err"] else (r.stdout if c["outonly"] else r.stdout + r.stderr)
            codigo = r.returncode
        except subprocess.TimeoutExpired:
            saida, codigo = "tempo esgotado", -1
        for caminho in (str(tmp.resolve()), "/private" + str(tmp), str(tmp)):
            saida = saida.replace(caminho, "…")
        got = [l.rstrip() for l in saida.split("\n")]
        while got and not got[-1]:
            got.pop()
        if c["tail"]:
            got = got[-int(c["tail"]):]
        if c["head"]:
            got = got[:int(c["head"])]
        if c["lines"]:
            a, b = c["lines"].split("-")
            got = got[int(a) - 1:int(b)]
        exp = c["esperado"]
        if "arquivo_json" in c:
            try:
                got = json.loads((cwd / c["arquivo_json"]).read_text(encoding="utf-8"))
            except (OSError, ValueError) as erro:
                got = str(erro)
            exp = c["esperado_json"]
            ok = got == exp
        elif c["has"]:
            ok = all(any(e.strip() == g.strip() or e.strip() in g for g in got) for e in exp if e.strip())
        else:
            ok = got == exp
        perto = False
        if not ok and not c["has"] and "arquivo_json" not in c and isinstance(got, list) and len(got) == len(exp):
            aceita = c.get("aceita", {})
            pares = list(zip(exp, got))
            if all(e == g or g in aceita.get(e, []) for e, g in pares):
                ok = True
            elif c.get("tolerancia") and all(_perto(e, g) for e, g in pares):
                ok = perto = True
        ok = ok and codigo == c["code"]
        k = chave(c)
        if not ok and NO_MAC and isinstance(got, list) and codigo == c["code"]:
            if GRAVAR_MAC:
                novas[k] = got
            r = ref["saidas"].get(k)
            if r is not None and len(r) == len(got) and all(e == g or _perto(e, g) for e, g in zip(r, got)):
                iguais_mac += 1
                if verboso: print(f"igual ao Mac  {c['cmd']}")
                continue
            if r is not None and OUTRO_MAC:
                maquina += 1
                print(f"depende do chip  {c['cmd']}  (difere da montagem e do Mac da referência, como o Mac já diferia)")
                continue
        if ok and perto:
            tolerancia += 1
        elif ok:
            iguais += 1
        else:
            difs += 1
            print(f"DIFERENTE  {c['cmd']}" + (f"  (página {c['pagina']})" if c["pagina"] else ""))
            if verboso:
                print("   esperado:", str(exp)[:400])
                print("   obtido:  ", str(got)[:400])
    texto = f"comandos {iguais + tolerancia + difs + iguais_mac} | iguais {iguais}"
    if tolerancia:
        texto += f" | iguais dentro da tolerância {tolerancia}"
    texto += f" | diferentes {difs}"
    if pulados:
        texto += f" | pulados {pulados}"
    if iguais_mac:
        texto += f" | iguais à referência do Mac {iguais_mac}"
    if maquina:
        texto += f" | não comparados, dependem da máquina {maquina}"
    if GRAVAR_MAC and NO_MAC:
        MAC.mkdir(parents=True, exist_ok=True)
        import platform
        ref_arq.write_text(json.dumps({"maquina": f"macOS {platform.mac_ver()[0]}, {platform.machine()}, Python {platform.python_version()}",
                                       "saidas": novas}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        texto += f" | {len(novas)} saídas gravadas em ferramentas/mac/{ref_arq.name}"
    return texto, difs


def por_script(pasta, dados, verboso):
    shell = shutil.which("zsh") or shutil.which("bash")
    if not shell:
        return "sem zsh nem bash nesta máquina", 1
    tmp = Path(tempfile.mkdtemp()) / pasta.name
    shutil.copytree(pasta, tmp, ignore=shutil.ignore_patterns("conferencia.json"))
    r = subprocess.run([shell, dados["script"]], cwd=tmp, capture_output=True, text=True, timeout=1500)
    saida = r.stdout + r.stderr
    m = re.search(r"Quadros iguais: (\d+)\. Diferentes: (\d+)\.", saida)
    linhas = [l for l in saida.splitlines() if l.strip()]
    if not m:
        print("\n".join(linhas)[-3000:])
    elif verboso and int(m.group(2)):  # tudo, sem cortar: as diferenças podem estar no começo
        print("\n".join(linhas))
    elif verboso:
        print("\n".join(linhas)[-3000:])
    elif int(m.group(2)):  # só o que diferiu, com o diff de cada quadro; os iguais ficam de fora
        print("\n".join(l for l in linhas if not l.startswith("igual ")))
    if not m:
        return "o script não chegou ao fim", 1
    i, d = int(m.group(1)), int(m.group(2))
    return f"quadros {i + d} | iguais {i} | diferentes {d}", d


class _Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        self.refs += [v for k, v in attrs if k in ("href", "src") and v]


def por_integridade(pasta, dados, verboso):
    difs = 0
    for nome, resumo in dados["integridade"].items():
        f = pasta / nome
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != resumo:
            difs += 1
            print("DIFERENTE ", nome, "(falta)" if not f.exists() else "(conteúdo mudou)")
    links = quebrados = 0
    for f in sorted(pasta.rglob("*.html")):
        p = _Refs()
        p.feed(f.read_text(encoding="utf-8"))
        for ref in p.refs:
            alvo = ref.split("#")[0].split("?")[0]
            if not alvo or alvo.startswith("/") or re.match(r"^[a-z]+:", alvo):
                continue
            links += 1
            if not (f.parent / alvo).exists():
                quebrados += 1
                print("LINK QUEBRADO", f.relative_to(pasta), ref)
    return (f"arquivos {len(dados['integridade'])} | iguais {len(dados['integridade']) - difs} | diferentes {difs}"
            f" | links internos {links}, quebrados {quebrados}"), difs + quebrados


def conferir(n, pasta, verboso):
    dados = json.loads((pasta / "conferencia.json").read_text(encoding="utf-8"))
    f = {"comandos": por_comandos, "script": por_script, "integridade": por_integridade}[modo(dados)]
    texto, ruins = f(pasta, dados, verboso)
    print(f"{'Comece aqui' if n == -1 else f'volume {n}'}: {texto}")
    return ruins


def main():
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except AttributeError:
        pass
    v = volumes()
    if len(sys.argv) < 2 or sys.argv[1] == "lista":
        for n, p in v.items():
            print(f"{n:2d}  {modo(json.loads((p / 'conferencia.json').read_text(encoding='utf-8'))):12s} {p.name}")
        return
    if sys.argv[1] == "todos":
        if "--leves" in sys.argv:
            pesados = {n for n, p in v.items() if json.loads((p / "conferencia.json").read_text(encoding="utf-8")).get("pacotes")}
            if pesados: print("pulados, pedem pacotes fora da biblioteca padrão:", " ".join(map(str, sorted(pesados))))
            v = {n: p for n, p in v.items() if n not in pesados}
        ruins = [n for n, p in v.items() if conferir(n, p, "-v" in sys.argv)]
        print("volumes com diferença:", " ".join(map(str, ruins)) if ruins else "nenhum")
        sys.exit(1 if ruins else 0)
    alvo = sys.argv[1]
    nomes = {p.name: n for n, p in v.items()}
    n = int(alvo) if alvo.isdigit() else nomes.get(alvo.rstrip("/").split("/")[-1], -1)
    if n not in v:
        sys.exit(f"O volume {n} não tem conferencia.json.")
    sys.exit(1 if conferir(n, v[n], "-v" in sys.argv) else 0)


if __name__ == "__main__":
    main()
