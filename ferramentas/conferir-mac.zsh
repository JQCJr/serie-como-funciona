#!/bin/zsh
# Repete num Mac com chip da Apple as partes da Série Como funciona que dependem do Mac:
# a GPU (mps e MLX), os modelos prontos, os modelos de linguagem locais, a câmera e o
# microfone. Nenhum passo pede o Homebrew.
#
# Uso:  zsh ferramentas/conferir-mac.zsh [PASTA_VOLUMES] [--modelos] [--camera] [--llamacpp] [--atualizar]
#   PASTA_VOLUMES  a pasta com os laboratórios; sem ela, a pasta volumes deste repositório.
#   (sem opção)    os programas leves e as conferências, com as versões de
#                  requisitos-mac.txt: uns 7 minutos na pasta dos laboratórios, uns 25
#                  dentro do repositório.
#   --atualizar    instala as versões mais novas dos pacotes, em vez das fixas, e lista
#                  no fim o que mudou em relação a requisitos-mac.txt.
#   --modelos      o Ollama e o MLX com o Qwen2.5 7B: baixa cerca de 5 GB no Ollama e
#                  15 GB do Hugging Face, para converter no MLX. Pede o aplicativo de
#                  ollama.com instalado e aberto.
#   --camera       a foto e a gravação de voz do volume de percepção. Na primeira vez,
#                  o macOS pede a permissão do Terminal para a câmera e o microfone.
#   --llamacpp     compila o llama.cpp do código, com o cmake do pip e o HTTPS da
#                  BoringSSL, mede o 7B do Ollama e o 0,5B em quatro tipos, e baixa o
#                  Q4_K_M do Hugging Face com -hf (cerca de 4,7 GB). Pede --modelos antes.
# Dentro do repositório, roda antes o conferir.py todos: os comandos de todas as
# páginas, comparados com o que saiu na montagem.
# O resultado vai para conferir-mac.log, ao lado da pasta dos volumes. Nenhum passo apaga
# arquivos; os programas gravam dentro das pastas dos volumes, em ~/serie-venv,
# ~/serie-modelos, ~/llama.cpp e ~/qwen05.

AQUI=${0:A:h}
BASE=${AQUI:h}/volumes
MODELOS=0; CAMERA=0; LLAMACPP=0; ATUALIZAR=0
for a in "$@"; do
  case $a in
    --modelos) MODELOS=1 ;;
    --camera) CAMERA=1 ;;
    --llamacpp) LLAMACPP=1 ;;
    --atualizar) ATUALIZAR=1 ;;
    -*) echo "opção desconhecida: $a"; exit 1 ;;
    *) BASE=${a:A} ;;
  esac
done
[[ -d $BASE ]] || { echo "pasta não encontrada: $BASE"; exit 1; }
LOG=${BASE:h}/conferir-mac.log
exec > >(tee "$LOG") 2>&1
LLAMA_SHA=26c4f74c721af944961d61e71f27a9ad41021027
OLL=http://127.0.0.1:11434/v1

if [[ ! -f ~/serie-venv/bin/activate ]]; then
  echo "== criando ~/serie-venv, o ambiente da série"
  python3 -m venv ~/serie-venv || { echo "não consegui criar ~/serie-venv"; exit 1; }
fi
source ~/serie-venv/bin/activate
python3 -m pip install -q --upgrade pip
echo "== $(date) | macOS $(sw_vers -productVersion) | $(sysctl -n machdep.cpu.brand_string) | $(python3 -V)"
echo "== memória: $(( $(sysctl -n hw.memsize) / 1073741824 )) GB | pasta: $BASE"

TEMPOS=${BASE:h}/conferir-mac-tempos.tsv   # segundos de cada passo, para o Volume 0
print -r -- "passo	segundos" > $TEMPOS
PASSO=""; T0=$SECONDS
anotar() { [[ -n $PASSO ]] && print -r -- "$PASSO	$(( SECONDS - T0 ))" >> $TEMPOS; }
passo() { anotar; PASSO=$1; T0=$SECONDS; echo; echo "######## $1"; }
trap anotar EXIT
em() {  # em PASTA comando: roda dentro da pasta do volume, sem parar o script se falhar
  local nome=$1; shift
  local d=( $BASE/$nome(N) $BASE/[0-9][0-9]-$nome(N) )
  if (( ${#d} == 0 )); then echo "pasta não encontrada: $nome"; return; fi
  ( cd $d[1] && echo "\$ $*" && eval "$@" ) || echo "FALHOU: $*"
}
servidor() {  # servidor URL: espera até 2 minutos pela resposta
  for i in {1..120}; do curl -s "$1" >/dev/null && return 0; sleep 1; done
  echo "o servidor não respondeu: $1"; return 1
}
parar_ollama() { for m in $(ollama ps 2>/dev/null | awk 'NR>1 {print $1}'); do ollama stop $m; done; }

REQ=$AQUI/requisitos-mac.txt
VERSOES=${BASE:h}/conferir-mac-versoes.txt   # o pip freeze desta execução
if (( ATUALIZAR )) || [[ ! -f $REQ ]]; then
  python3 -m pip install -q --upgrade numpy scipy pandas pyarrow scikit-learn statsmodels matplotlib pillow \
    opencv-python torch transformers tokenizers safetensors huggingface_hub accelerate datasets \
    sentence-transformers diffusers peft mlx "mlx-lm[train]" qiskit
else
  python3 -m pip install -q -r $REQ || echo "FALHOU: pip install -r $REQ"
fi
python3 -m pip freeze > $VERSOES
echo "== $(grep -iE '^(torch|mlx|transformers|numpy)==' $VERSOES | tr '\n' ' ')"

if [[ -f ${BASE:h}/conferir.py ]]; then
  passo "todos os volumes · conferir.py todos"
  ( cd ${BASE:h} && python3 conferir.py todos 2>&1 | grep -E "^(volume|volumes com|pulados)" )
fi

passo "Python do zero · oficinas";     em apoio-python-zero 'python3 oficinas/vendas_por_dia.py; python3 oficinas/eventos_repetidos.py'
passo "memória · teto";                em apoio-memoria 'python3 lab_memoria.py ceiling --bandwidth 6; python3 lab_memoria.py ceiling --bandwidth 614'
passo "redes · verificar";             em apoio-redes 'zsh verificar-guia.zsh | tail -3'
passo "bancos · verificar";            em apoio-bancos 'zsh verificar-guia.zsh | tail -3'
passo "cálculo · PyTorch";             em apoio-calculo 'python3 extras/com_pytorch.py'
passo "estatística · casos";           em apoio-estatistica 'python3 lab_estatistica.py cases'
passo "matrizes · NumPy";              em apoio-matrizes 'for f in extras/numpy_*.py; do python3 $f; done'
passo "dados · pandas";                em apoio-dados 'for s in 1 2 3 4 5 6; do python3 extras/painel_pandas.py $s; done; python3 extras/painel_pandas.py'
passo "ML clássico · scikit-learn";    em apoio-ml 'for f in pipeline dobras grade teste; do python3 extras/skl_$f.py; done'
passo "séries · conferir";             em apoio-series 'python3 conferir.py | tail -1'
passo "recomendação · conferir";       em apoio-recomendacao 'python3 conferir.py | tail -1'
passo "rede neural · dígitos";         em apoio-rede-neural 'python3 lab_digitos.py'
passo "PyTorch · MLX";                 em apoio-pytorch 'python3 mlx_treino.py'
passo "geração de imagens · mps";      em apoio-geracao 'time python3 extras/difusao_pronta.py'
passo "GPT · tempo do treino";         em apoio-gpt 'python3 corpus.py build; python3 corpus.py dedup; python3 corpus.py split; python3 bpe.py train; python3 treinar.py --steps 750 --time --out /tmp/c.pt; python3 treinar.py --steps 750 --device mps --time --out /tmp/m.pt'
passo "busca · RAG local";             em apoio-busca 'python3 extras/rag_local.py'
passo "Hugging Face · quantização e LoRA no MLX"
em apoio-huggingface 'python3 quantizar.py; python3 extras/para_mlx.py; mlx_lm.lora -c extras/lora_mlx.yaml --model "$(python3 extras/com_mlx.py pasta)" --train --data dados_mlx --mask-prompt --num-layers 24 --batch-size 1 --iters 96 --learning-rate 3e-4 2>&1 | sed "s/\x1b\[[0-9;]*m//g"; python3 extras/com_mlx.py responder --adapter adapters'
passo "modelos locais · memória e servidor"; em apoio-modelos-locais 'python3 memoria.py macs; python3 cliente.py demo; python3 cliente.py context'
passo "percepção · conferir";          em apoio-percepcao 'python3 conferir.py | tail -1; python3 meu_mac.py audio fala/leitura1.wav'
passo "quântica · Qiskit";             em apoio-quantica 'python3 extras/bell_qiskit.py'

# Os pares do brinquedo à ferramenta e os programas novos de dezembro de 2026. Na CPU, o
# conferir.py todos já comparou as saídas com as da montagem; aqui vão a GPU do Mac (mps)
# e o tempo de cada um, que as páginas não mostram.
passo "séries · statsmodels";          em apoio-series 'python3 extras/com_statsmodels.py same; python3 extras/com_statsmodels.py fit'
passo "recomendação · BPR, CPU e mps"; em apoio-recomendacao 'python3 gerar.py >/dev/null; for d in cpu mps; do time python3 extras/bpr_torch.py batch --device $d | tail -3; done'
passo "rede neural · dígitos, CPU e mps"; em apoio-rede-neural 'python3 extras/digitos_torch.py same | tail -3; for d in cpu mps; do python3 extras/digitos_torch.py batch --device $d | tail -3; done'
passo "reforço · a tabela como rede";  em apoio-reforco 'python3 extras/q_torch.py same | tail -2; time python3 extras/q_torch.py dqn | tail -3'
passo "geração · difusão, CPU e mps";  em apoio-geracao 'python3 extras/difusao_torch.py same | tail -3; for d in cpu mps; do python3 extras/difusao_torch.py batch --device $d | tail -2; done'
passo "agentes · MCP";                 em apoio-agentes 'python3 cliente_mcp.py | tail -6'
passo "governança · conferir";          em apoio-governanca 'python3 conferir.py | tail -1'
passo "produção · batch contínuo";     em apoio-producao 'python3 continuo.py'
passo "GPT · a cadeia inteira, com o GRPO"; em apoio-gpt 'time python3 conferir.py | tail -2'
passo "GPT · GRPO com somas, cinco sementes"; em apoio-gpt 'time python3 extras/grpo_contas.py sementes'
passo "Hugging Face · QLoRA, 16 e 4 bits";  em apoio-huggingface 'python3 extras/qlora.py >/dev/null; head -11 qlora-medidas.txt'
passo "agentes · o modelo da Apple com ferramentas"
python3 -m pip install -q apple_fm_sdk 2>/dev/null   # pede o Xcode completo; sem ele, o passo é pulado
em apoio-agentes 'if python3 -c "import apple_fm_sdk" 2>/dev/null; then python3 extras/com_apple_tools.py; else echo "pulado: apple_fm_sdk não instalado (pede o Xcode completo)"; fi'

if (( CAMERA )); then
  passo "percepção · câmera e microfone, pelo pip"
  python3 -m pip install -q opencv-python sounddevice
  em apoio-percepcao 'python3 meu_mac.py devices 2>&1 | grep -v -E "WARN|^OpenCV:"; python3 meu_mac.py photo 2>&1 | grep -v -E "WARN|^OpenCV:"; python3 meu_mac.py voice --seconds 5'
fi

if (( MODELOS )); then
  passo "Ollama"
  if ! command -v ollama >/dev/null; then
    echo "falta o Ollama: instale o aplicativo de ollama.com, abra-o e rode de novo com --modelos"
  else
    ollama --version
    ollama pull qwen2.5:0.5b 2>&1 | tail -1; ollama pull qwen2.5:7b 2>&1 | tail -1
    passo "LLM · modelo real e o mesmo pedido no Ollama"
    em apoio-llm 'python3 extras/modelo_real.py; curl -s http://127.0.0.1:11434/api/generate -d "{\"model\":\"qwen2.5:0.5b\",\"prompt\":\"O gato dormiu no\",\"raw\":true,\"stream\":false,\"options\":{\"temperature\":0,\"num_predict\":8}}"; echo'
    passo "modelos locais · Ollama, Modelfile e contexto"
    em apoio-modelos-locais 'ollama run qwen2.5:7b --verbose "A feira de livros abre de segunda a" 2>&1 | tail -10; ollama ps; python3 cliente.py ask "A feira abre no domingo?" --base '$OLL' --model qwen2.5:7b; printf "FROM qwen2.5:7b\nPARAMETER num_ctx 8192\nPARAMETER temperature 0\n" > Modelfile; ollama create feira-7b -f Modelfile 2>&1 | tail -1; printf "FROM qwen2.5:7b\nPARAMETER num_ctx 256\nPARAMETER temperature 0\n" > /tmp/Modelfile-256; ollama create feira-256 -f /tmp/Modelfile-256 2>&1 | tail -1; python3 cliente.py long --base '$OLL' --model feira-256; python3 cliente.py long --base '$OLL' --model feira-7b; python3 cliente.py ask "A feira abre no domingo?" --base '$OLL' --model qwen2.5:0.5b'
    passo "modelos locais · 128 tokens, três vezes, no Ollama"
    python3 - <<'FIM'
import json, statistics, urllib.request
def gerar():
    corpo = json.dumps({"model": "qwen2.5:7b", "prompt": "A feira de livros abre de segunda a",
                        "raw": True, "stream": False,
                        "options": {"temperature": 0, "num_predict": 128}}).encode()
    r = json.load(urllib.request.urlopen("http://127.0.0.1:11434/api/generate", corpo))
    return r["eval_count"] / r["eval_duration"] * 1e9
gerar()
t = [gerar() for _ in range(3)]
print("geração, tokens/s:", " | ".join(f"{v:.1f}" for v in t), "| mediana", f"{statistics.median(t):.1f}")
FIM
    passo "busca · RAG com o 7B do Ollama";  em apoio-busca 'python3 extras/rag_local.py --base '$OLL' --model qwen2.5:7b'
    passo "aplicações · avaliação com o 7B"
    em apoio-aplicacoes 'python3 avaliar.py --prompt v4; for v in v4 v5; do python3 avaliar.py --prompt $v --local '$OLL' --model qwen2.5:7b; done; python3 comparar.py sim-pequeno-v4-dev qwen2.5:7b-v4-dev; python3 comparar.py qwen2.5:7b-v4-dev qwen2.5:7b-v5-dev'
    passo "integrador · agente com o 7B";    em apoio-integrador 'python3 ponta.py >/dev/null; python3 agente.py eval --local '$OLL' --model qwen2.5:7b'
    parar_ollama
  fi
  passo "Hugging Face · o 7B no MLX, em ~/serie-modelos"
  mkdir -p ~/serie-modelos
  for d in $BASE/*apoio-huggingface/qwen7b-4bit(N); do
    [[ -d ~/serie-modelos/qwen7b-4bit ]] || { mv "$d" ~/serie-modelos/ && echo "o 7B convertido passou para ~/serie-modelos"; }
  done
  em apoio-huggingface '[ -d ~/serie-modelos/qwen7b-4bit ] || mlx_lm.convert --hf-path Qwen/Qwen2.5-7B-Instruct --mlx-path ~/serie-modelos/qwen7b-4bit -q; for k in 1 2 3; do mlx_lm.generate --model ~/serie-modelos/qwen7b-4bit --max-tokens 128 --ignore-chat-template --prompt "A feira de livros abre de segunda a" 2>&1 | grep -E "^(Generation|Peak)"; done'
  passo "modelos locais · mlx_lm.server"
  mlx_lm.server --model ~/serie-modelos/qwen7b-4bit --port 8080 > /tmp/mlx-server.log 2>&1 &
  PID=$!
  servidor http://127.0.0.1:8080/v1/models && em apoio-modelos-locais 'python3 cliente.py ask "A feira abre no domingo?" --base http://127.0.0.1:8080/v1 --model default_model; python3 cliente.py load --base http://127.0.0.1:8080/v1 --model default_model'
  kill $PID; wait $PID 2>/dev/null
  passo "produção · os 16 pedidos no mlx_lm.server, um por vez e em lote"
  em apoio-producao 'python3 extras/lote_mlx.py'
fi

if (( LLAMACPP )); then
  passo "llama.cpp · compilar do código, com HTTPS"
  if ! xcode-select -p >/dev/null 2>&1; then
    echo "faltam as ferramentas de linha de comando da Apple: xcode-select --install"
  else
    python3 -m pip install -q cmake sentencepiece
    mkdir -p ~/llama.cpp && cd ~/llama.cpp
    [ -d .git ] || { git init -q && git remote add origin https://github.com/ggml-org/llama.cpp; }
    [ "$(git rev-parse HEAD 2>/dev/null)" = "$LLAMA_SHA" ] || { git fetch -q --depth 1 origin $LLAMA_SHA && git checkout -q FETCH_HEAD; }
    if cmake -B build -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_OPENSSL=OFF \
         -DLLAMA_BUILD_BORINGSSL=ON -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_BUILD_TESTS=OFF > build.log 2>&1 \
       && cmake --build build -j --target llama-server llama-bench llama-quantize llama-perplexity >> build.log 2>&1; then
      B=~/llama.cpp/build/bin
      BLOB=$(ls -S ~/.ollama/models/blobs/sha256-* 2>/dev/null | head -1)
      if [ -n "$BLOB" ]; then
        passo "llama.cpp · o 7B do Ollama"
        python3 $BASE/*apoio-modelos-locais/gguf.py "$BLOB" | sed "s#$BLOB#ARQUIVO#"
        $B/llama-bench -m "$BLOB" -p 512 -n 128 -r 3 2>/dev/null
        for np in 1 4; do
          $B/llama-server -m "$BLOB" -c 8192 -np $np --port 8080 > /tmp/llama-server.log 2>&1 &
          PID=$!; for i in {1..120}; do curl -s http://127.0.0.1:8080/health | grep -q ok && break; sleep 1; done
          echo "== -np $np"; em apoio-modelos-locais 'python3 cliente.py load --base http://127.0.0.1:8080/v1 --model qwen2.5:7b'
          kill $PID; wait $PID 2>/dev/null
        done
        $B/llama-server -m "$BLOB" -c 256 -np 1 --port 8080 > /tmp/llama-server.log 2>&1 &
        PID=$!; for i in {1..120}; do curl -s http://127.0.0.1:8080/health | grep -q ok && break; sleep 1; done
        em apoio-modelos-locais 'python3 cliente.py long --base http://127.0.0.1:8080/v1 --model qwen2.5:7b'
        kill $PID; wait $PID 2>/dev/null
      fi
      passo "llama.cpp · o 0,5B em quatro tipos"
      mkdir -p ~/qwen05 && cd ~/qwen05
      SNAP="$(cd $BASE/*apoio-huggingface && python3 extras/com_mlx.py pasta)"
      python3 ~/llama.cpp/convert_hf_to_gguf.py "$SNAP" --outtype f16 --outfile qwen-f16.gguf --model-name Qwen2.5-0.5B-Instruct 2>&1 | tail -1
      for q in Q8_0 Q4_K_M Q2_K; do $B/llama-quantize qwen-f16.gguf qwen-$q.gguf $q > q_$q.log 2>&1; done
      $B/llama-bench -m qwen-f16.gguf,qwen-Q8_0.gguf,qwen-Q4_K_M.gguf,qwen-Q2_K.gguf -p 128 -n 32 -r 3 2>/dev/null
      # o texto da montagem: os cinco arquivos do acervo, nesta ordem, até 6.504 bytes
      for a in avisos catalogo perguntas_frequentes regulamento regulamento_2025; do
        cat $BASE/*apoio-huggingface/acervo/$a.txt
      done | head -c 6504 > texto.txt
      for q in f16 Q8_0 Q4_K_M Q2_K; do printf "%-7s " $q; $B/llama-perplexity -m qwen-$q.gguf -f texto.txt -c 256 2>&1 | grep -o "Final estimate.*"; done
      passo "llama.cpp · llama-server -hf"
      $B/llama-server -hf Qwen/Qwen2.5-7B-Instruct-GGUF:Q4_K_M -c 8192 --port 8080 > /tmp/llama-server-hf.log 2>&1 &
      PID=$!; t0=$SECONDS
      for i in {1..2400}; do curl -s http://127.0.0.1:8080/health | grep -q ok && break; kill -0 $PID 2>/dev/null || break; sleep 1; done
      echo "pronto em $((SECONDS - t0)) s, com o download"
      em apoio-modelos-locais 'python3 cliente.py ask "A feira abre no domingo?" --base http://127.0.0.1:8080/v1 --model qwen2.5:7b'
      kill $PID; wait $PID 2>/dev/null
    else
      echo "a compilação falhou; o fim de ~/llama.cpp/build.log:"; tail -25 ~/llama.cpp/build.log
    fi
  fi
fi
anotar; PASSO=""
if (( ATUALIZAR )) && [[ -f $REQ ]]; then
  echo; echo "== versões diferentes das de requisitos-mac.txt (fixa -> instalada):"
  awk -F'==' 'NR==FNR { if ($0 !~ /^#/ && NF == 2) { n = tolower($1); sub(/\[.*/, "", n); gsub("_", "-", n); fixa[n] = $2 }; next }
              { n = tolower($1); gsub("_", "-", n); if ((n in fixa) && fixa[n] != $2) print "   " n ": " fixa[n] " -> " $2 }' $REQ $VERSOES
fi
echo; echo "== fim. O resultado está em $LOG; os tempos de cada passo, em $TEMPOS; as versões, em $VERSOES."
