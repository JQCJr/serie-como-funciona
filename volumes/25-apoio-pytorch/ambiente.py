"""Mostra as versões e o dispositivo que os outros programas vão usar.

Uso: python3 ambiente.py
"""
import platform

import torch

from dispositivo import escolher


def main():
    print(f'Python {platform.python_version()} | torch {torch.__version__}')
    print(f'sistema: {platform.system()} {platform.machine()}')
    print(f'CPU: {torch.get_num_threads()} threads para as contas')
    mps = torch.backends.mps
    sim = lambda v: 'sim' if v else 'não'
    print(f'MPS: compilado {sim(mps.is_built())} | disponível {sim(mps.is_available())}')
    print(f'dispositivo escolhido: {escolher()}')


if __name__ == '__main__':
    main()
