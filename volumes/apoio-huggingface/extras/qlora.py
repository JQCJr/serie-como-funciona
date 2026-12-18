"""QLoRA no Mac: o mesmo LoRA da página do MLX, treinado sobre o modelo de 16 bits e sobre
uma cópia de 4 bits, com três sementes cada.

Uso: python3 extras/qlora.py [--iters 96] [--sementes 0 1 2]
Pede: python3 -m pip install "mlx-lm[train]" (só em Mac com Apple Silicon), o modelo no
cache (python3 hub.py download) e os dados (python3 extras/para_mlx.py).
Grava a cópia de 4 bits em ~/serie-modelos/qwen05b-4bit, os adaptadores em adapters_q/ e
o relatório em qlora-medidas.txt, na pasta do volume.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

AQUI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AQUI / "extras"))
from com_mlx import pasta  # noqa: E402
from para_mlx import INSTRUCAO, REGRAS, TESTE  # noqa: E402

Q4 = Path.home() / "serie-modelos" / "qwen05b-4bit"
# O que cada resposta precisa ter para contar como certa: o sim ou o não, e o dia do prazo.
CRITERIO = [("começa com Não", lambda r: r.startswith("Não")),
            ("cita a sexta-feira", lambda r: "sexta" in r.lower()),
            ("começa com Não", lambda r: r.startswith("Não")),
            ("começa com Sim", lambda r: r.startswith("Sim"))]
saida = []


def dizer(texto=""):
    print(texto, flush=True)
    saida.append(texto)


def tamanho(pasta_modelo):
    return sum(f.stat().st_size for f in Path(pasta_modelo).glob("*.safetensors")) / 1e9


def converter():
    if (Q4 / "config.json").exists():
        return
    from mlx_lm import convert
    Q4.parent.mkdir(parents=True, exist_ok=True)
    convert(pasta(), mlx_path=str(Q4), quantize=True, q_bits=4, q_group_size=64)


def treinar(modelo, destino, semente, iters):
    """Roda o mlx_lm.lora num processo à parte, para o pico de memória ser só deste treino."""
    args = ["-c", str(AQUI / "extras" / "lora_mlx.yaml"), "--model", modelo, "--train",
            "--data", str(AQUI / "dados_mlx"), "--mask-prompt", "--num-layers", "24",
            "--batch-size", "1", "--iters", str(iters), "--learning-rate", "3e-4",
            "--seed", str(semente), "--adapter-path", str(destino)]
    Path(destino).mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, __file__, "--um", *args], capture_output=True,
                       text=True, check=False)
    segundos = time.perf_counter() - t0
    (Path(destino) / "treino.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    linha = [x for x in r.stdout.splitlines() if x.startswith("@@")]
    if r.returncode or not linha:
        sys.exit(f"o treino falhou; o log está em {destino}/treino.log")
    m = json.loads(linha[-1][2:])
    treino = [x for x in m["registro"] if x[0] == "treino"]
    val = [x for x in m["registro"] if x[0] == "val"]
    return {"treino": (treino[0][2], treino[-1][2]), "val": (val[0][2], val[-1][2]),
            "pico": m["pico"], "parametros": m["parametros"], "segundos": segundos}


def um_treino(args):
    """Dentro do processo à parte: o main() do mlx_lm.lora, com um registro das losses."""
    import mlx.core as mx
    from mlx_lm import lora
    registro = []

    class Registro:
        def on_train_loss_report(self, info):
            registro.append(("treino", info["iteration"], info["train_loss"]))

        def on_val_loss_report(self, info):
            registro.append(("val", info["iteration"], info["val_loss"]))

    original = lora.train

    def train(*a, **k):
        k["training_callback"] = Registro()
        return original(*a, **k)

    lora.train = train
    sys.argv = ["mlx_lm.lora", *args]
    lora.main()
    pico = getattr(mx, "get_peak_memory", None) or mx.metal.get_peak_memory
    pesos = mx.load(str(Path(args[args.index("--adapter-path") + 1]) / "adapters.safetensors"))
    print("@@" + json.dumps({"registro": registro, "pico": pico() / 1e9,
                             "parametros": sum(v.size for v in pesos.values())}))


def responder(modelo, adaptador):
    from mlx_lm import generate, load
    m, tok = load(modelo, adapter_path=str(adaptador))
    respostas = []
    for pergunta, _ in TESTE:
        mensagens = [{"role": "system", "content": INSTRUCAO + REGRAS},
                     {"role": "user", "content": pergunta}]
        ids = tok.apply_chat_template(mensagens, add_generation_prompt=True)
        respostas.append(" ".join(generate(m, tok, ids, max_tokens=40).split()))
    return respostas


def main():
    cli = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    cli.add_argument("--iters", type=int, default=96)
    cli.add_argument("--sementes", type=int, nargs="+", default=[0, 1, 2])
    if sys.argv[1:2] == ["--um"]:
        return um_treino(sys.argv[2:])
    opt = cli.parse_args()
    if not (AQUI / "dados_mlx" / "train.jsonl").exists():
        sys.exit("faltam os dados. Rode antes: python3 extras/para_mlx.py")
    converter()
    modelos = [("16 bits", pasta()), ("4 bits", str(Q4))]
    dizer(f"QLoRA | {opt.iters} iterações | sementes {' '.join(map(str, opt.sementes))}")
    for nome, caminho in modelos:
        dizer(f"modelo de {nome}: {tamanho(caminho):.2f} GB em disco")
    dizer()
    dizer("modelo  | semente | parâmetros | treino 1º e último | validação antes e depois"
          " | pico de memória | tempo | certas")
    exemplos = {}
    for nome, caminho in modelos:
        for s in opt.sementes:
            destino = AQUI / "adapters_q" / f"{nome.split()[0]}bits_s{s}"
            m = treinar(caminho, destino, s, opt.iters)
            respostas = responder(caminho, destino)
            certas = sum(ok(r) for (_, ok), r in zip(CRITERIO, respostas))
            exemplos[(nome, s)] = respostas
            par = f"{m['parametros']:,}".replace(",", ".")
            dizer(f"{nome:7} | {s:7} | {par} | "
                  f"{m['treino'][0]:.2f} e {m['treino'][1]:.2f} | "
                  f"{m['val'][0]:.2f} e {m['val'][1]:.2f} | {m['pico']:.2f} GB | "
                  f"{m['segundos']:.0f} s | {certas} de 4")
    for chave, respostas in exemplos.items():
        dizer()
        dizer(f"{chave[0]}, semente {chave[1]}")
        for (pergunta, _), (regra, ok), r in zip(TESTE, CRITERIO, respostas):
            dizer(f"   {pergunta} -> {r}  [{'certa' if ok(r) else 'errada'}: {regra}]")
    (AQUI / "qlora-medidas.txt").write_text("\n".join(saida) + "\n", encoding="utf-8")
    print("\nrelatório gravado em qlora-medidas.txt")


if __name__ == "__main__":
    main()
