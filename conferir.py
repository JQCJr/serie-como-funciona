"""Confere as saídas impressas em um volume da Série Como funciona.

Uso, na pasta do repositório:
    python3 conferir.py 18          um volume
    python3 conferir.py 18 -v       mostra as diferenças
    python3 conferir.py lista       os volumes que têm conferencia.json

Cada volume com conferência traz o arquivo conferencia.json: os comandos
das páginas e o que eles escreveram na montagem do PDF. O programa copia
a pasta do volume para uma pasta temporária, roda cada comando e compara.
Só usa a biblioteca padrão do Python.
"""
import json, os, shlex, shutil, subprocess, sys, tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ECO = RAIZ / "ferramentas" / "echo_run.py"


def volumes():
    v = {}
    for p in sorted((RAIZ / "volumes").iterdir()):
        if (p / "conferencia.json").exists():
            v[int(p.name[:2])] = p
    return v


def ambiente(atalho):
    env = dict(os.environ)
    env.update({"PATH": str(atalho) + os.pathsep + env.get("PATH", ""), "PYTHONDONTWRITEBYTECODE": "1",
                "PYTHONHASHSEED": "0", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8",
                "TZ": "America/Sao_Paulo", "COLUMNS": "80", "NO_COLOR": "1"})
    return env


def conferir(n, pasta, verboso):
    dados = json.loads((pasta / "conferencia.json").read_text(encoding="utf-8"))
    atalho = Path(tempfile.mkdtemp())
    (atalho / "python3").symlink_to(sys.executable)
    env = ambiente(atalho)
    iguais = difs = 0
    tmp = None
    for c in dados["checks"]:
        if c["novo"] or tmp is None:
            tmp = Path(tempfile.mkdtemp()) / pasta.name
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
        got = [l.rstrip() for l in saida.replace(str(tmp), "…").split("\n")]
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
        if c["has"]:
            ok = all(any(e.strip() == g.strip() or e.strip() in g for g in got) for e in exp if e.strip())
        else:
            ok = got == exp
        ok = ok and codigo == c["code"]
        if ok:
            iguais += 1
        else:
            difs += 1
            print(f"DIFERENTE  página {c['pagina']}  {c['cmd']}")
            if verboso:
                print("   esperado:", exp[:8])
                print("   obtido:  ", got[:8])
    print(f"volume {n}: comandos {iguais + difs} | iguais {iguais} | diferentes {difs}")
    return difs


def main():
    v = volumes()
    if len(sys.argv) < 2 or sys.argv[1] == "lista":
        print("Volumes com conferência:", " ".join(str(n) for n in v))
        return
    n = int(sys.argv[1])
    if n not in v:
        sys.exit(f"O volume {n} não tem conferencia.json. Veja o LEIA-ME da pasta dele.")
    sys.exit(1 if conferir(n, v[n], "-v" in sys.argv) else 0)


if __name__ == "__main__":
    main()
