"""
For Lab 12.

Usage:
    python3 ntt.py              runs the tests in tests.txt
    python3 ntt.py xyz.txt      runs the tests in another file (xyz.txt)
"""

import argparse
import sys
from pathlib import Path
import time

# ---------------------------------------------------------------------------
# Some helper functions that you should not need to change:
# ---------------------------------------------------------------------------

def read_tests(path):
    """ The tests in the file, as a list of dictionaries with keys a, b and perhaps c and n. """
    tests, current = [], {}
    for number, raw in enumerate(Path(path).read_text().splitlines(), start=1):
        line = raw.split("#")[0].strip()
        if not line:
            if current:
                tests.append(current)
                current = {}
            continue
        key, equals, values = line.partition("=")
        key = key.strip().lower()
        if not equals or key not in ("a", "b", "c", "n"):
            sys.exit(f"{path}, line {number}: expected a line like  a = 3 9 4  but found: {raw}")
        try:
            numbers = [int(x) for x in values.split()]
        except ValueError:
            sys.exit(f"{path}, line {number}: these are not all whole numbers: {values.strip()}")
        current[key] = numbers[0] if key == "n" and numbers else numbers
    if current:
        tests.append(current)
    for test in tests:
        if not test.get("a") or not test.get("b"):
            sys.exit(f"{path}: every test needs a line for a and a line for b")
    return tests

def default_length(a, b):
    """ The smallest power of two that is at least len(a) + len(b). """
    n = 1
    while n < len(a) + len(b):
        n *= 2
    return n

def pad(xs, n):
    """ xs followed by enough zeros to make it n long. """
    return xs + [0] * (n - len(xs))

def trim(xs):
    """ xs without the zeros at its end. """
    xs = list(xs)
    while xs and xs[-1] == 0:
        xs.pop()
    return xs

def show(xs):
    """ The numbers with spaces between them; a long list is cut short. """
    if len(xs) > 16:
        return " ".join(str(x) for x in xs[:12]) + f" ... ({len(xs)} numbers)"
    return " ".join(str(x) for x in xs)

def is_prime(m):
    """ True if m is prime. """
    if m < 2:
        return False
    d = 2
    while d * d <= m:
        if m % d == 0:
            return False
        d += 1
    return True

# ---------------------------------------------------------------------------
# The function that performs NTT:
# ---------------------------------------------------------------------------

def fast_cyclic_convolution(a, b, w, p):
    A = evaluate_at_roots(a, w, p)
    B = evaluate_at_roots(b, w, p)
    print(f"A = {A}")
    print(f"B = {B}")
    C = [x * y % p for x, y in zip(A, B)]
    return recover_coefficients(C, w, p)

# ---------------------------------------------------------------------------
# Your functions to write:
# ---------------------------------------------------------------------------

def choose_prime(n, limit):
    k = limit // n
    p = k * n + 1
    while not is_prime(p):
        k += 1
        p = k * n + 1
    return p

def root_of_unity(n, p):
    t = 2
    while not pow(t, (p - 1) // 2, p) == p - 1:
        t += 1
    return pow(t, (p - 1) // n, p)

def evaluate_at_roots(a, w, p):
    # Put or write your recursive code here.  It should set n = len(a), and
    # the lists evens and odds that come back from the two recursive calls.
    n = len(a)
    evens = [0] * (n // 2)
    odds = [0] * (n // 2)
    x = 1
    for k in range(n // 2):
        e = evaluate_recursively(a[::2], pow(x, 2, p), p)
        o = evaluate_recursively(a[1::2], pow(x, 2, p), p)
        evens[k] = e
        odds[k] = o
        x = x * w % p

    values = [0] * n
    x = 1                                        # w^k
    for k in range(n // 2):
        t = x * odds[k] % p
        values[k] = (evens[k] + t) % p           # A(x)
        values[k + n // 2] = (evens[k] - t) % p  # A(-x)
        x = x * w % p
    return values

def evaluate_recursively(a, x, p):
    if len(a) == 1:
        return a[0] % p
    elif len(a) == 2:
        return (a[0] + a[1] * x) % p
    return evaluate_recursively(a[::2], pow(x, 2, p), p) + x * evaluate_recursively(a[1::2], pow(x, 2, p), p)


def recover_coefficients(values, w, p):
    pass

def run_test(number, test):
    """ Run one test from the file and print what happened. True if it passed. """
    a, b = test["a"], test["b"]
    n = test.get("n", default_length(a, b))
    print(f"Test {number}")
    print(f"  a = {show(a)}")
    print(f"  b = {show(b)}")
    a, b = pad(a, n), pad(b, n)

    start = time.perf_counter()
    # Uncomment these as you progress:
    p = choose_prime(n, n * max(a) * max(b))
    w = root_of_unity(n, p)
    c = fast_cyclic_convolution(a, b, w, p)
    end = time.perf_counter()
    print(f"time elapsed: {end - start:.6f} s")
    print(f"  c = {show(c)}")
    # if trim(c) == trim(test["c"]):
    #     print(f"  PASSED")
    #     return True
    # print(f"  FAILED: expected {show(test['c'])}")
    return False

# ---------------------------------------------------------------------------
# Do not change anything below this line.
# ---------------------------------------------------------------------------

def main():
    here = Path(__file__).parent
    parser = argparse.ArgumentParser(description="Cyclic convolution by the Number Theoretic Transform.")
    parser.add_argument("file", nargs="?", default=here / "tests.txt",
                        help="text file of tests (default: tests.txt)")
    args = parser.parse_args()

    tests = read_tests(args.file)
    passed = 0
    for number, test in enumerate(tests, start=1):
        if run_test(number, test):
            passed += 1
        print()
    print(f"{passed} of {len(tests)} tests passed")

main()
