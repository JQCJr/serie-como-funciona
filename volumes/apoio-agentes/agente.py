"""Execute o agente da feira com uma política por regras ou um modelo local."""

import argparse
import json
import re
from pathlib import Path
import feira
from feira import FalhaFerramenta, acoes_permitidas, concluir, ler_catalogo
from motores import ErroMotor, com_ollama, por_regras

BASE = Path(__file__).resolve().parent
TENTATIVAS = 2  # quantas vezes a mesma ferramenta pode falhar antes de desistir


def validar(proposta, tarefa, livro):
    if not isinstance(proposta, dict) or set(proposta) != {'acao', 'argumentos'}:
        raise ValueError('Proponha acao e argumentos em um objeto JSON.')
    acao = proposta['acao']
    if acao not in acoes_permitidas(tarefa):
        raise ValueError('Ação fora da lista permitida para a tarefa.')
    if proposta['argumentos'] != {'livro': livro}:
        raise ValueError('Use somente o campo livro com o ID solicitado.')
    return acao


def executar(tarefa, livro, catalogo, decidir, limite=6, observar=feira.observar):
    fatos, eventos, feitas, falhas = {}, [], set(), {}
    recusas = 0
    estado, mensagem = 'limite', 'Limite de rodadas atingido antes da conclusão.'
    for rodada in range(1, limite + 1):
        evento = {'rodada': rodada}
        try:
            proposta = decidir(tarefa, livro, fatos.copy(), list(eventos))
            acao = validar(proposta, tarefa, livro)
            evento.update(acao=acao, livro=livro)
            if acao == 'concluir':
                estado, mensagem = concluir(tarefa, livro, fatos)
                evento['resultado'] = {'estado': estado}
                eventos.append(evento)
                break
            if acao in feitas:
                raise ValueError(
                    'Consulta já realizada para este livro. Use o fato confirmado.'
                )
            observacao = observar(acao, livro, fatos, catalogo)
            fatos.update(observacao)
            feitas.add(acao)
            evento['resultado'] = observacao
            recusas = 0       # só uma observação válida zera; uma falha não
        except ErroMotor as erro:
            estado, mensagem = 'erro_motor', str(erro)
            evento['erro'] = mensagem
            eventos.append(evento)
            break
        except FalhaFerramenta as erro:
            evento['falha'] = str(erro)
            falhas[acao] = falhas.get(acao, 0) + 1
            if falhas[acao] == TENTATIVAS:
                estado = 'erro_ferramenta'
                mensagem = f'{acao} falhou {TENTATIVAS} vezes. Tarefa interrompida.'
                eventos.append(evento)
                break
        except ValueError as erro:
            evento['recusa'] = str(erro)
            recusas += 1
        eventos.append(evento)
        if recusas == 2:
            estado, mensagem = (
                'sem_progresso',
                'Duas propostas recusadas sem observação válida entre elas.',
            )
            break
    return {
        'tarefa': tarefa,
        'livro': livro,
        'fatos': fatos,
        'eventos': eventos,
        'estado': estado,
        'mensagem': mensagem,
    }


def imprimir(r):
    for e in r['eventos']:
        detalhe = e.get('resultado', e.get('recusa', e.get('falha', e.get('erro'))))
        if isinstance(detalhe, dict) and 'trecho' in detalhe:
            detalhe = dict(detalhe, trecho='…')  # o texto inteiro fica na trilha
        texto = json.dumps(detalhe, ensure_ascii=False, separators=(',', ':'))
        print(f"{e['rodada']:02} | {e.get('acao', 'proposta')} | {texto}")
    print(r['estado'], r['mensagem'], sep=' | ')


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument('livro', help='ID de três algarismos, por exemplo 001')
    cli.add_argument(
        '--task', dest='tarefa', choices=tuple(feira.ACOES), default='cobertura'
    )
    cli.add_argument(
        '--engine', dest='motor', choices=('regras', 'ollama'), default='regras'
    )
    cli.add_argument('--model', dest='modelo', help='modelo instalado no Ollama')
    cli.add_argument(
        '--api',
        choices=('format', 'tools'),
        default='format',
        help='como pedir a ação ao modelo: saída estruturada ou ferramentas',
    )
    cli.add_argument(
        '--port', dest='porta', type=int, default=11434, help='porta do serviço'
    )
    cli.add_argument(
        '--limit', dest='limite', type=int, default=6, help='máximo de propostas'
    )
    cli.add_argument(
        '--catalog', dest='catalogo', type=Path, default=BASE / 'feira.json'
    )
    cli.add_argument(
        '--trace', dest='trilha', type=Path, help='gravar o registro em JSON'
    )
    opt = cli.parse_args()
    if not re.fullmatch('[0-9]{3}', opt.livro) or not 1 <= opt.limite <= 20:
        cli.error('Use um ID de três algarismos e um limite entre 1 e 20.')
    if (opt.motor == 'ollama') != bool(opt.modelo):
        cli.error('Use --model junto com --engine ollama.')
    if opt.trilha and opt.trilha.resolve() == opt.catalogo.resolve():
        cli.error('Escolha um caminho de trilha diferente do catálogo.')
    try:
        catalogo = ler_catalogo(opt.catalogo)
        decidir = por_regras
        if opt.motor == 'ollama':
            decidir = com_ollama(opt.modelo, opt.api, opt.porta)
        r = executar(opt.tarefa, opt.livro, catalogo, decidir, opt.limite)
        r.update(motor=opt.motor, modelo=opt.modelo, limite=opt.limite)
        imprimir(r)
        if opt.trilha:
            texto = json.dumps(r, ensure_ascii=False, indent=2)
            opt.trilha.write_text(texto + '\n', encoding='utf-8')
            print('Trilha:', opt.trilha.name)
    except (OSError, ValueError) as erro:
        cli.exit(1, f'Falha ao executar: {erro}\n')
    if r['estado'] in ('erro_motor', 'erro_ferramenta'):
        cli.exit(1)
    if r['estado'] in ('limite', 'sem_progresso'):
        cli.exit(2)


if __name__ == '__main__':
    main()
