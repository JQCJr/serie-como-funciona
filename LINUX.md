# A série fora do Mac

Os laboratórios foram executados primeiro no Linux, em bash, com Python 3.13, e depois repetidos em um Mac. Quatro volumes falam do Mac nos comandos: 1, 5, 12 e 13. Sete usam a GPU do Mac quando ela existe, e no Linux rodam na CPU: 23, 26, 28, 29, 30, 31 e 36. Algumas partes só existem no Mac: o MLX, nos volumes 23, 30 e 31, e a câmera e o microfone do 32. O Ollama e o llama.cpp existem para Linux, com os mesmos comandos. Nos outros volumes, os comandos são os mesmos. O Volume 0 resume este arquivo na página "Fora do Mac".

## Instalar o que os quatro volumes pedem

Em Debian e Ubuntu:

```
sudo apt install python3 git curl sqlite3 zsh
```

Em Fedora:

```
sudo dnf install python3 git curl sqlite zsh
```

O zsh é opcional. Sem ele, `python3 conferir.py` roda os scripts de conferência com o bash.

## Volume 1 · Terminal no Mac

| No Mac | No Linux |
|---|---|
| A pasta pessoal em `/Users/ana` | Em `/home/ana` |
| O grupo `staff` no `ls -l` | Em geral, um grupo com o nome do usuário |
| O zsh como shell padrão, configurado no `~/.zshrc` | Em geral, o bash, configurado no `~/.bashrc`. O zsh se instala com o gerenciador de pacotes, e `chsh -s "$(command -v zsh)"` o torna o padrão |
| `open arquivo`, `open .`, `open endereço` | `xdg-open`, com o mesmo argumento |
| `open -a TextEdit arquivo` | Um editor pelo nome, como `gedit arquivo` ou `nano arquivo` |
| `open -R arquivo`, que mostra o arquivo no Finder | `xdg-open "$(dirname arquivo)"`, que abre a pasta |
| `pbcopy`, `pbpaste` | `wl-copy`, `wl-paste` no Wayland; `xclip -selection clipboard` e `xclip -selection clipboard -o` no X11 |
| `mdfind -name agenda.txt` e o Spotlight | `locate agenda.txt`, depois de instalar o `plocate`, ou `find ~ -name agenda.txt` |
| `caffeinate -t 600` | `systemd-inhibit sleep 600` |
| `say texto` | `espeak-ng texto`, depois de instalar o pacote `espeak-ng` |
| `sw_vers` | `cat /etc/os-release` |
| `shasum -a 256 arquivo` | O mesmo comando, se o Perl estiver instalado, ou `sha256sum arquivo` |
| `xcode-select --install` | `sudo apt install build-essential git`, ou o equivalente da distribuição |
| `brew install tree` | `sudo apt install tree`. O Homebrew também existe para Linux |
| Command + C, V e T no Terminal | Ctrl + Shift + C, V e T, na maior parte dos terminais |
| Command + K, que limpa a janela | `clear`, ou Ctrl + L |
| Command + Espaço, para abrir o Terminal | Ctrl + Alt + T, no GNOME e no Ubuntu |
| Finder | O gerenciador de arquivos da distribuição |

## Volume 5 · Git

- O Git vem do gerenciador de pacotes, e não das Command Line Tools.
- Os caminhos dos exemplos começam em `/home/ana`.
- Para guardar o token do GitHub, o GitHub CLI usa o chaveiro do sistema quando há um. O Git Credential Manager, no Linux, pede que o lugar seja escolhido, por exemplo com `git config --global credential.credentialStore secretservice`.

## Volumes 23, 28, 30 e 36 · PyTorch

Os programas escolhem a GPU do Mac (`mps`) quando ela existe e, sem ela, a CPU. As saídas impressas foram obtidas na CPU, no Linux, e a conferência compara com tolerância os números que variam no arredondamento. O volume 28 roda na CPU, com uma thread, salvo com `--device mps`, e pede também o NumPy. As medições da parte V do volume 23, sobre a GPU do Mac, pedem um Mac com chip da Apple. Com uma GPU NVIDIA, o PyTorch usa `cuda`, mas os programas da série não a escolhem sozinhos, e os tempos seriam outros.

## Volume 12 · Redes, HTTP e APIs

Nada no texto depende do Mac. As saídas impressas foram obtidas no Linux, com curl 8.5. O curl pode precisar ser instalado.

## Volume 13 · Bancos de dados e SQL

O programa `sqlite3`, de linha de comando, nem sempre vem com a distribuição. O módulo `sqlite3` do Python vem com o Python e é o que o `sql.py` do anexo usa.

## Conferência no Linux

Em dezembro de 2026, sem o zsh, no Linux:

```
python3 conferir.py 1     # volume 1: quadros 53 | iguais 53 | diferentes 0
python3 conferir.py 5     # volume 5: quadros 70 | iguais 70 | diferentes 0
python3 conferir.py 12    # volume 12: quadros 42 | iguais 42 | diferentes 0
python3 conferir.py 13    # volume 13: quadros 50 | iguais 50 | diferentes 0
```

## Windows

A série não foi conferida no Windows. O caminho mais próximo é o Subsistema do Windows para Linux (WSL) com Ubuntu, e então vale o que está acima.
