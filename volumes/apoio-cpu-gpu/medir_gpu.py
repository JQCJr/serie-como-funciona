# medir_gpu.py: a mesma multiplicação de matrizes na CPU e, se houver, na GPU do Mac.
# Exige o PyTorch: python3 -m pip install torch
import time, torch
n = 4096
a, b = torch.rand(n, n), torch.rand(n, n)
t = time.perf_counter(); c = a @ b
print("CPU:", time.perf_counter() - t, "segundos")
if torch.backends.mps.is_available():
    t = time.perf_counter()
    a, b = a.to("mps"), b.to("mps"); torch.mps.synchronize()
    print("conversão para mps:", time.perf_counter() - t, "segundos")
    t = time.perf_counter()
    c = a @ b; torch.mps.synchronize()
    print("GPU:", time.perf_counter() - t, "segundos")
