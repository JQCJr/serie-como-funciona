import builtins, runpy, sys
_in = builtins.input
def _echo(prompt=""):
    try:
        s = _in(prompt)
    except EOFError:
        print(); raise
    print(s); return s
builtins.input = _echo
sys.argv = sys.argv[1:]
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(sys.argv[0])))
runpy.run_path(sys.argv[0], run_name="__main__")
