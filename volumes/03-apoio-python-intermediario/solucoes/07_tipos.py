def menor(valores: list[int]) -> int | None:
    return min(valores, default=None)

for caso in [[], [480, 0, 650], [350]]:
    print(menor(caso))
