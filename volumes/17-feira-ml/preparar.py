"""Construa a base da feira de junho com Python 3.8+ e a biblioteca padrão."""

import argparse
import csv
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
INICIO = date(2026, 6, 1)
PREVISAO = date(2026, 6, 29)
UM_DIA = timedelta(days=1)
CHAVE = ['data_alvo', 'id_livro']
ATRIBUTOS = ['sabado', 'lag_7d', 'tem_lag_7d', 'media_7d', 'n_dias_7d']
ALVO = 'y_exemplares'


def ler(entrada, nome, campos):
    with (entrada / (nome + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        leitor = csv.DictReader(f, strict=True)
        if leitor.fieldnames != campos:
            raise ValueError(
                f'{nome}: confira o cabeçalho e a vírgula como separador'
            )
        linhas = []
        for row in leitor:
            if nome == 'vendas':
                evento = row['id_evento']
                if evento is None or not re.fullmatch(r'V[0-9]{4}', evento):
                    raise ValueError(
                        f"vendas.csv, linha {leitor.line_num}: id_evento={evento!r}. "
                        "Use V maiúsculo e quatro algarismos de 0 a 9, sem espaços."
                    )
            if None in row or any(v is None or not v.strip() for v in row.values()):
                raise ValueError(
                    f'{nome}.csv, linha {leitor.line_num}: campo ausente ou extra'
                )
            linhas.append(row)
    return linhas


def indexar(linhas, chave):
    indice = {}
    for linha in linhas:
        k = linha[chave]
        if k in indice and indice[k] != linha:
            raise ValueError(f'{chave}={k}: duas versões conflitantes')
        indice[k] = linha
    return indice


def texto_data(d):
    return d.isoformat()


def datas(inicio, fim):
    d = inicio
    while d <= fim:
        yield d
        d += UM_DIA


def ler_fontes(entrada):
    catalogo = ler(entrada, 'catalogo', ['id_livro', 'titulo', 'genero'])
    livros = indexar(catalogo, 'id_livro')
    if not livros or any(
        len(i) != 3 or not i.isascii() or not i.isdigit() for i in livros
    ):
        raise ValueError('catálogo: use IDs de três algarismos, como 001')
    calendario = ler(entrada, 'calendario', ['data', 'aberta', 'caixa'])
    dias = indexar(calendario, 'data')
    if len(dias) != len(calendario) or set(dias) != {
        texto_data(d) for d in datas(INICIO, PREVISAO)
    }:
        raise ValueError(
            'calendário: exige uma linha por dia entre 1 e 29 de junho'
        )
    for d, linha in dias.items():
        par = (linha['aberta'], linha['caixa'])
        permitidos = (
            {('1', 'pendente')}
            if d == texto_data(PREVISAO)
            else {('0', 'dispensado'), ('1', 'ausente'), ('1', 'completo')}
        )
        if par not in permitidos:
            raise ValueError(f'{d}: combinação de abertura e caixa inválida')
    vendas = ler(entrada, 'vendas', ['id_evento', 'data', 'id_livro', 'quantidade'])
    eventos = indexar(vendas, 'id_evento')
    totais = Counter()
    for ev in eventos.values():
        d, livro, q = ev['data'], ev['id_livro'], ev['quantidade']
        if livro not in livros:
            raise ValueError(f'{ev["id_evento"]}: livro desconhecido {livro}')
        if not q.isascii() or not q.isdigit() or int(q) <= 0:
            raise ValueError(
                f'{ev["id_evento"]}: quantidade deve ser inteira e positiva'
            )
        if d not in dias or dias[d]['caixa'] != 'completo':
            raise ValueError(
                f'{ev["id_evento"]}: confira a data e a cobertura do caixa'
            )
        totais[d, livro] += int(q)
    auditoria = {
        'linhas_catalogo': len(catalogo),
        'livros': len(livros),
        'linhas_vendas': len(vendas),
        'eventos_unicos': len(eventos),
        'exemplares_observados': sum(totais.values()),
    }
    return sorted(livros), dias, totais, auditoria


def formar_painel(livros, dias, totais):
    linhas = []
    historico = {}
    for d in datas(INICIO, PREVISAO):
        data = texto_data(d)
        caixa = dias[data]['caixa']
        for livro in livros:
            y = totais[data, livro] if caixa == 'completo' else None
            if y is not None:
                historico[d, livro] = y
            linhas.append(
                {
                    'data_alvo': data,
                    'id_livro': livro,
                    'aberta': dias[data]['aberta'],
                    'caixa': caixa,
                    ALVO: y,
                }
            )
    return linhas, historico


def atributos(d, livro, historico):
    # As chaves consultadas são estritamente anteriores ao dia previsto.
    janela = [
        historico[d - timedelta(days=k), livro]
        for k in range(1, 8)
        if (d - timedelta(days=k), livro) in historico
    ]
    semana = historico.get((d - timedelta(days=7), livro))
    return {
        'sabado': int(d.isoweekday() == 6),
        'lag_7d': semana if semana is not None else 0,
        'tem_lag_7d': int(semana is not None),
        'media_7d': round(sum(janela) / len(janela), 4) if janela else 0,
        'n_dias_7d': len(janela),
    }


def particao(d):
    if d <= date(2026, 6, 14):
        return 'treino'
    if d <= date(2026, 6, 21):
        return 'validacao'
    return 'teste'


def montar(entrada):
    livros, dias, totais, resumo = ler_fontes(entrada)
    painel, hist = formar_painel(livros, dias, totais)
    tabelas = {k: [] for k in ('treino', 'validacao', 'teste', 'prever')}
    for linha in painel:
        d, i = date.fromisoformat(linha['data_alvo']), linha['id_livro']
        if d != PREVISAO and linha[ALVO] is None:
            continue
        reg = {'data_alvo': texto_data(d), 'id_livro': i, **atributos(d, i, hist)}
        if d == PREVISAO:
            tabelas['prever'].append(reg)
        else:
            reg[ALVO] = linha[ALVO]
            tabelas[particao(d)].append(reg)
    resumo['linhas_painel'] = len(painel)
    resumo['linhas_por_saida'] = {k: len(v) for k, v in tabelas.items()}
    resumo['zeros_observados'] = sum(r[ALVO] == 0 for r in painel)
    verificado = sum(
        r[ALVO] for k, rows in tabelas.items() if k != 'prever' for r in rows
    )
    if verificado != resumo['exemplares_observados']:
        raise ValueError('divergência entre as unidades dos eventos e as partições')
    return painel, tabelas, resumo


def gravar(path, campos, linhas):
    with path.open('w', encoding='utf-8', newline='') as f:
        out = csv.DictWriter(f, fieldnames=campos, lineterminator='\n')
        out.writeheader()
        out.writerows(linhas)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--input', dest='entrada', type=Path, default=RAIZ / 'dados')
    cli.add_argument('--output', dest='saida', type=Path, default=RAIZ / 'saida')
    opt = cli.parse_args()
    try:
        painel, tabelas, resumo = montar(opt.entrada)
        opt.saida.mkdir(parents=True, exist_ok=True)
        gravar(opt.saida / 'painel.csv', CHAVE + ['aberta', 'caixa', ALVO], painel)
        for nome, linhas in tabelas.items():
            campos = CHAVE + ATRIBUTOS + ([] if nome == 'prever' else [ALVO])
            gravar(opt.saida / (nome + '.csv'), campos, linhas)
        texto = json.dumps(resumo, ensure_ascii=False, indent=2)
        (opt.saida / 'resumo.json').write_text(texto + '\n', encoding='utf-8')
        print(texto)
    except (OSError, ValueError, csv.Error) as erro:
        cli.exit(1, f'Falha ao preparar a feira: {erro}\n')


if __name__ == '__main__':
    main()
