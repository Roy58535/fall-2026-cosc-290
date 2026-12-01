from math import factorial

def prob(n:int) -> float:
    ret = 1
    for i in range(365, 365 - n, -1):
        ret *= i / 365
    return ret

for i in range(1, 100):
    p = prob(i)
    if p <= 0.5:
        print(f"{i} people with prob {p}")
        break
