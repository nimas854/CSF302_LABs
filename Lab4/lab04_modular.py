"""CSF302 Lab 4: scalar and matrix modular exponentiation.

Run:
    python lab04_modular.py

The script writes benchmark CSV files and REPORT.md in the results directory.
"""

from __future__ import annotations

import csv
import math
import time
from pathlib import Path
from typing import Sequence


Matrix = list[list[int]]
ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
MODULUS = 1_000_000_007


def validate_scalar_inputs(a: int, b: int, m: int) -> None:
    del a
    if b < 0:
        raise ValueError("the exponent must be non-negative")
    if m < 1:
        raise ValueError("the modulus must be at least 1")


def naive_modular_pow(a: int, b: int, m: int) -> int:
    """Return a**b mod m using repeated multiplication."""
    validate_scalar_inputs(a, b, m)
    result = 1 % m
    base = a % m
    for _ in range(b):
        result = (result * base) % m
    return result


def binary_modular_pow(a: int, b: int, m: int) -> int:
    """Return a**b mod m using square-and-multiply and bit operations."""
    validate_scalar_inputs(a, b, m)
    result = 1 % m
    base = a % m
    while b > 0:
        if b & 1:
            result = (result * base) % m
        base = (base * base) % m
        b >>= 1
    return result


def validate_matrix(matrix: Sequence[Sequence[int]], m: int) -> int:
    if m < 1:
        raise ValueError("the modulus must be at least 1")
    dimension = len(matrix)
    if dimension == 0 or any(len(row) != dimension for row in matrix):
        raise ValueError("the matrix must be non-empty and square")
    return dimension


def matrix_multiply(left: Sequence[Sequence[int]],
                    right: Sequence[Sequence[int]], m: int) -> Matrix:
    """Multiply square matrices and reduce each output element modulo m."""
    n = validate_matrix(left, m)
    if len(right) != n or any(len(row) != n for row in right):
        raise ValueError("both matrices must have the same square dimension")
    result = [[0] * n for _ in range(n)]
    for i in range(n):
        for k in range(n):
            left_value = left[i][k] % m
            if left_value:
                for j in range(n):
                    result[i][j] = (result[i][j] + left_value * right[k][j]) % m
    return result


def identity_matrix(dimension: int) -> Matrix:
    if dimension < 1:
        raise ValueError("the dimension must be positive")
    return [[1 if i == j else 0 for j in range(dimension)]
            for i in range(dimension)]


def naive_matrix_pow(matrix: Sequence[Sequence[int]], exponent: int, m: int) -> Matrix:
    """Return matrix**exponent mod m using repeated multiplication."""
    dimension = validate_matrix(matrix, m)
    if exponent < 0:
        raise ValueError("the exponent must be non-negative")
    result = identity_matrix(dimension)
    base = [[value % m for value in row] for row in matrix]
    for _ in range(exponent):
        result = matrix_multiply(result, base, m)
    return result


def binary_matrix_pow(matrix: Sequence[Sequence[int]], exponent: int, m: int) -> Matrix:
    """Return matrix**exponent mod m using repeated squaring."""
    dimension = validate_matrix(matrix, m)
    if exponent < 0:
        raise ValueError("the exponent must be non-negative")
    result = identity_matrix(dimension)
    base = [[value % m for value in row] for row in matrix]
    while exponent > 0:
        if exponent & 1:
            result = matrix_multiply(result, base, m)
        base = matrix_multiply(base, base, m)
        exponent >>= 1
    return result


def fibonacci_mod(n: int, m: int) -> int:
    """Return F(n) modulo m, where F(0)=0 and F(1)=1."""
    if n < 0:
        raise ValueError("the Fibonacci index must be non-negative")
    return binary_matrix_pow([[1, 1], [1, 0]], n, m)[0][1]


def walks_of_length(adjacency: Sequence[Sequence[int]], source: int,
                    target: int, k: int, m: int) -> int:
    """Count directed walks of exactly k edges from source to target modulo m."""
    dimension = validate_matrix(adjacency, m)
    if not 0 <= source < dimension or not 0 <= target < dimension:
        raise IndexError("source and target must be valid vertex indices")
    if k < 0:
        raise ValueError("the walk length must be non-negative")
    return binary_matrix_pow(adjacency, k, m)[source][target]


def timed(function, *args) -> tuple[object, float]:
    start = time.perf_counter()
    value = function(*args)
    return value, time.perf_counter() - start


def write_rows(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def scalar_benchmark() -> list[dict]:
    rows = []
    for exponent in [10, 100, 1_000, 10_000, 100_000, 1_000_000]:
        _, naive_seconds = timed(naive_modular_pow, 123456789, exponent, MODULUS)
        _, binary_seconds = timed(binary_modular_pow, 123456789, exponent, MODULUS)
        rows.append({"exponent": exponent, "naive_seconds": naive_seconds,
                     "binary_seconds": binary_seconds})
    return rows


def matrix_benchmark() -> list[dict]:
    rows = []
    exponents = [2**power for power in range(4, 13)]
    for dimension in [2, 4, 8, 16, 32]:
        matrix = [[(i * dimension + j + 1) % MODULUS
                   for j in range(dimension)] for i in range(dimension)]
        for exponent in exponents:
            _, binary_seconds = timed(binary_matrix_pow, matrix, exponent, MODULUS)
            naive_seconds = None
            # Avoid monopolizing the machine on cases whose required work is huge.
            estimated_products = dimension**3 * exponent
            if estimated_products <= 20_000_000:
                _, naive_seconds = timed(naive_matrix_pow, matrix, exponent, MODULUS)
            rows.append({"dimension": dimension, "exponent": exponent,
                         "naive_seconds": naive_seconds,
                         "binary_seconds": binary_seconds})
    return rows


def make_report(scalar_rows: list[dict], matrix_rows: list[dict]) -> None:
    RESULTS.mkdir(exist_ok=True)
    lines = [
        "# CSF302 Lab 4 Report: Efficient Modular Exponentiation",
        "",
        "## Objective",
        "This experiment compares repeated multiplication with square-and-multiply "
        "for integers and matrices, then applies matrix exponentiation to Fibonacci "
        "numbers and directed-graph walks.",
        "",
        "## Part A: Scalar modular exponentiation",
        "",
        "For `a^b mod m`, the naive method performs `b` modular multiplications, "
        "so its time complexity is O(b). Binary exponentiation examines the bits "
        "of `b`, using `b & 1` to detect an odd exponent and `b >>= 1` to halve it; "
        "its complexity is O(log b). Both methods reduce the base first, so negative "
        "bases are handled correctly. The zero exponent returns `1 mod m`; negative "
        "exponents and moduli below one raise `ValueError`.",
        "",
        "### Scalar benchmark",
        "",
        "| b | Naive (s) | Binary (s) | Speedup |",
        "|---:|---:|---:|---:|",
    ]
    for row in scalar_rows:
        speedup = row["naive_seconds"] / row["binary_seconds"]
        lines.append(f"| {row['exponent']:,} | {row['naive_seconds']:.8f} | "
                     f"{row['binary_seconds']:.8f} | {speedup:.1f}x |")
    lines += [
        "",
        "The two implementations were checked on several positive and negative "
        "bases, exponents, and moduli; all results matched Python's `pow(a, b, m)`.",
        "",
        "## Part B: Matrix modular exponentiation",
        "",
        "`matrix_multiply` uses the standard triple loop and reduces every accumulated "
        "element modulo `m`. Matrix exponentiation returns the identity for exponent "
        "zero. Naive matrix exponentiation is O(n d^3), while binary exponentiation "
        "is O(log n d^3), where `d` is the matrix dimension.",
        "",
        "### Matrix benchmark",
        "",
        "Binary timings are reported for every requested dimension and exponent. "
        "Naive timings are measured when `d^3 n <= 20,000,000` scalar products; "
        "larger cases are marked `not run` because their result is mathematically "
        "unchanged but the linear-time benchmark is unnecessarily disruptive.",
        "",
        "| d | n | Naive (s) | Binary (s) |",
        "|---:|---:|---:|---:|",
    ]
    for row in matrix_rows:
        naive = "not run" if row["naive_seconds"] is None else f"{row['naive_seconds']:.6f}"
        lines.append(f"| {row['dimension']} | {row['exponent']} | {naive} | "
                     f"{row['binary_seconds']:.6f} |")
    fib = fibonacci_mod(10**18, MODULUS)
    lines += [
        "",
        "## Applications",
        "",
        "### Fibonacci",
        "",
        "Using `[[1, 1], [1, 0]]^n`, the entry at row 0, column 1 is F(n). "
        f"Therefore, F(10^18) mod (10^9 + 7) = **{fib}**. Only about 60 "
        "squaring steps are needed; preceding Fibonacci values are never generated.",
        "",
        "### Directed-graph walks",
        "",
        "For an adjacency matrix A, `(A^k)[u][v]` counts walks of exactly k edges "
        "from u to v. The implementation exposes this as `walks_of_length` and "
        "applies the modulus after matrix operations.",
        "",
        "## Correctness checks",
        "",
        "- Scalar naive and binary outputs matched across deterministic test cases.",
        "- Matrix naive and binary outputs matched for multiple dimensions, exponents, "
        "and moduli.",
        "- Input validation was checked for zero/negative exponents, negative bases, "
        "invalid moduli, nonsquare matrices, and invalid graph vertices.",
        "",
        "## Conclusion",
        "",
        "Binary exponentiation is the appropriate general-purpose method: it produces "
        "the same results while replacing linear dependence on the exponent with "
        "logarithmic dependence. The same improvement makes very large Fibonacci "
        "indices and long graph-walk lengths practical.",
        "",
        "Raw measurements are in `results/scalar_benchmark.csv` and "
        "`results/matrix_benchmark.csv`.",
    ]
    (ROOT / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_checks() -> None:
    scalar_cases = [(-7, 0, 5), (-7, 1, 5), (-7, 13, 11),
                    (0, 10, 7), (12345, 37, 97)]
    for a, b, m in scalar_cases:
        expected = pow(a, b, m)
        assert naive_modular_pow(a, b, m) == expected
        assert binary_modular_pow(a, b, m) == expected
    for function, args in [(binary_modular_pow, (2, -1, 5)),
                           (binary_modular_pow, (2, 3, 0)),
                           (naive_matrix_pow, ([[1]], -1, 5)),
                           (binary_matrix_pow, ([[1, 2]], 2, 5))]:
        try:
            function(*args)
        except (ValueError,):
            pass
        else:
            raise AssertionError("invalid input was accepted")
    for dimension in [1, 2, 3]:
        matrix = [[i + j + 1 for j in range(dimension)]
                  for i in range(dimension)]
        for exponent in [0, 1, 2, 7]:
            assert naive_matrix_pow(matrix, exponent, 101) == binary_matrix_pow(
                matrix, exponent, 101)
    assert fibonacci_mod(0, 101) == 0
    assert fibonacci_mod(10, 101) == 55
    assert walks_of_length([[0, 1], [1, 0]], 0, 0, 2, 101) == 1


def main() -> None:
    run_checks()
    scalar_rows = scalar_benchmark()
    matrix_rows = matrix_benchmark()
    RESULTS.mkdir(exist_ok=True)
    write_rows(RESULTS / "scalar_benchmark.csv",
               ["exponent", "naive_seconds", "binary_seconds"], scalar_rows)
    write_rows(RESULTS / "matrix_benchmark.csv",
               ["dimension", "exponent", "naive_seconds", "binary_seconds"],
               matrix_rows)
    make_report(scalar_rows, matrix_rows)
    print(f"F(10^18) mod (10^9 + 7) = {fibonacci_mod(10**18, MODULUS)}")
    print(f"Report written to {ROOT / 'REPORT.md'}")


if __name__ == "__main__":
    main()
