def evaluate_recursively(a, x):
    if len(a) == 1:
        return a[0]
    elif len(a) == 2:
        return a[0] + a[1] * x
    return evaluate_recursively(a[::2], x ** 2) + x * evaluate_recursively(a[1::2], x ** 2)

print(evaluate_recursively([2, 1, 1, 2], 25))
print(evaluate_recursively([1, 2, 2, 1], 25))