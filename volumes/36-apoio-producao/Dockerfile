# A imagem do serviço da feira. O laboratório não a constrói: pede o Docker,
# que a série não instala. Construir: docker build -t feira:1 .
FROM python:3.13-slim
# Em produção, fixe também a imagem base pelo resumo, que não muda:
# FROM python:3.13-slim@sha256:<resumo copiado de docker images --digests>

WORKDIR /app
ENV HF_HOME=/app/hf
COPY requisitos.txt .
RUN python3 -m pip install --no-cache-dir -r requisitos.txt

# O modelo base entra na imagem agora, na construção, e não quando o serviço sobe.
COPY comum.py .
RUN python3 -c "import comum; comum.pasta(comum.VETOR, rede=True)"

# O pacote montado por empacotar.py, já conferido pelo resumo.
COPY dist/servico-feira.zip .
RUN python3 -m zipfile -e servico-feira.zip . && rm servico-feira.zip

WORKDIR /app/servico-feira
ENV HF_HUB_OFFLINE=1
USER 1000
EXPOSE 8030
CMD ["python3", "servir.py", "run", "--host", "0.0.0.0", "--port", "8030"]
