from functools import reduce
from itertools import accumulate, chain, islice

manha, tarde = [650, 350], [480, 900]
dia = list(chain(manha, tarde))
print(dia)
print(list(accumulate(dia)))
print(list(islice(dia, 1, 3)))
print(reduce(max, dia))
