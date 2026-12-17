"""O par de Bell no Qiskit, a biblioteca de computação quântica da IBM, ao lado do
simulador deste volume.

Uso: python3 extras/bell_qiskit.py
Pede: python3 -m pip install qiskit
Nenhum computador quântico é chamado: o Qiskit também simula, no próprio Mac.
"""
import sys
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from estados import distribuicao  # noqa: E402


def circuito(base):
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)                     # A é o qubit 0, B é o qubit 1
    if base == 'X':
        qc.h(0)
        qc.h(1)
    return qc


def comparar(base):
    qc = circuito(base)
    p = Statevector.from_instruction(qc).probabilities_dict()
    rotulos, ideal = distribuicao('bell', base=base)
    print(f'par de Bell, base {base}')
    print('saída | este volume | Qiskit')
    for r, v in zip(rotulos, ideal):
        print(f'{r} | {v:.4f} | {p.get(r[::-1], 0.0):.4f}')   # o Qiskit escreve B antes de A


def main():
    print(circuito('Z').draw(output='text'))
    comparar('Z')
    comparar('X')
    so_a = QuantumCircuit(2)
    so_a.x(0)                       # X só em A: no volume, a saída é 10
    saida = [str(k) for k in Statevector.from_instruction(so_a).probabilities_dict()]
    print('X só em A | este volume escreve 10; o Qiskit escreve', saida[0])


if __name__ == '__main__':
    main()
