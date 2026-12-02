"""CSF302 Lab 6: Dynamic Programming.

Run with:
    python lab6_dynamic_programming.py
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
from typing import Callable, Sequence


BASE_PRICES = [0, 1, 5, 8, 9, 10, 17, 17, 20, 24, 30]


@dataclass
class RodResult:
    revenue: int
    pieces: list[int]
    calls: int
    seconds: float


def rod_cut_naive(prices: Sequence[int], n: int) -> tuple[int, list[int], int]:
    """Return revenue, one optimal cut, and the number of recursive calls."""
    calls = 0

    def solve(length: int) -> tuple[int, list[int]]:
        nonlocal calls
        calls += 1
        if length == 0:
            return 0, []
        best_revenue = -1
        best_pieces: list[int] = []
        for first_piece in range(1, length + 1):
            revenue, pieces = solve(length - first_piece)
            revenue += prices[first_piece]
            if revenue > best_revenue:
                best_revenue = revenue
                best_pieces = [first_piece] + pieces
        return best_revenue, best_pieces

    revenue, pieces = solve(n)
    return revenue, pieces, calls


def rod_cut_memoized(prices: Sequence[int], n: int) -> tuple[int, list[int], int]:
    """Top-down rod cutting with memoization."""
    calls = 0
    memo: dict[int, tuple[int, list[int]]] = {}

    def solve(length: int) -> tuple[int, list[int]]:
        nonlocal calls
        calls += 1
        if length in memo:
            return memo[length]
        if length == 0:
            result = (0, [])
        else:
            best_revenue = -1
            best_pieces: list[int] = []
            for first_piece in range(1, length + 1):
                revenue, pieces = solve(length - first_piece)
                revenue += prices[first_piece]
                if revenue > best_revenue:
                    best_revenue = revenue
                    best_pieces = [first_piece] + pieces
            result = (best_revenue, best_pieces)
        memo[length] = result
        return result

    revenue, pieces = solve(n)
    return revenue, pieces, calls


def rod_cut_bottom_up(
    prices: Sequence[int], n: int
) -> tuple[int, list[int], int]:
    """Bottom-up rod cutting; the third result is the number of DP states."""
    revenue = [0] * (n + 1)
    first_piece = [0] * (n + 1)
    states = 0
    for length in range(1, n + 1):
        best_revenue = -1
        for piece in range(1, length + 1):
            states += 1
            candidate = prices[piece] + revenue[length - piece]
            if candidate > best_revenue:
                best_revenue = candidate
                first_piece[length] = piece
        revenue[length] = best_revenue

    pieces: list[int] = []
    remaining = n
    while remaining:
        pieces.append(first_piece[remaining])
        remaining -= first_piece[remaining]
    return revenue[n], pieces, states


def timed_rod(
    solver: Callable[[Sequence[int], int], tuple[int, list[int], int]],
    prices: Sequence[int],
    n: int,
) -> RodResult:
    start = perf_counter()
    revenue, pieces, calls = solver(prices, n)
    return RodResult(revenue, pieces, calls, perf_counter() - start)


def matrix_chain_bottom_up(
    dimensions: Sequence[int],
) -> tuple[int, str]:
    """Return the optimal scalar multiplication count and parenthesisation."""
    matrix_count = len(dimensions) - 1
    cost = [[0] * matrix_count for _ in range(matrix_count)]
    split = [[0] * matrix_count for _ in range(matrix_count)]
    for chain_length in range(2, matrix_count + 1):
        for start in range(matrix_count - chain_length + 1):
            end = start + chain_length - 1
            cost[start][end] = float("inf")
            for middle in range(start, end):
                candidate = (
                    cost[start][middle]
                    + cost[middle + 1][end]
                    + dimensions[start] * dimensions[middle + 1] * dimensions[end + 1]
                )
                if candidate < cost[start][end]:
                    cost[start][end] = candidate
                    split[start][end] = middle

    def parenthesise(start: int, end: int) -> str:
        if start == end:
            return f"A{start + 1}"
        middle = split[start][end]
        return f"({parenthesise(start, middle)}{parenthesise(middle + 1, end)})"

    return int(cost[0][matrix_count - 1]), parenthesise(0, matrix_count - 1)


def matrix_chain_brute_force(dimensions: Sequence[int]) -> int:
    """Exhaustively search all parenthesisations."""
    matrix_count = len(dimensions) - 1
    memo: dict[tuple[int, int], int] = {}

    def solve(start: int, end: int) -> int:
        if start == end:
            return 0
        if (start, end) in memo:
            return memo[start, end]
        best = float("inf")
        for middle in range(start, end):
            best = min(
                best,
                solve(start, middle)
                + solve(middle + 1, end)
                + dimensions[start] * dimensions[middle + 1] * dimensions[end + 1],
            )
        memo[start, end] = int(best)
        return int(best)

    return solve(0, matrix_count - 1)


def left_to_right_matrix_cost(dimensions: Sequence[int]) -> int:
    cost = 0
    rows = dimensions[0]
    for index in range(1, len(dimensions) - 1):
        columns = dimensions[index + 1]
        cost += rows * dimensions[index] * columns
        rows = columns
    return cost


def lcs_table(x: str, y: str) -> list[list[int]]:
    table = [[0] * (len(y) + 1) for _ in range(len(x) + 1)]
    for i in range(len(x) - 1, -1, -1):
        for j in range(len(y) - 1, -1, -1):
            if x[i] == y[j]:
                table[i][j] = 1 + table[i + 1][j + 1]
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1])
    return table


def lcs_reconstruct(x: str, y: str, table: list[list[int]]) -> str:
    result: list[str] = []
    i = j = 0
    while i < len(x) and j < len(y):
        if x[i] == y[j]:
            result.append(x[i])
            i += 1
            j += 1
        elif table[i + 1][j] >= table[i][j + 1]:
            i += 1
        else:
            j += 1
    return "".join(result)


def lcs_two_rows(x: str, y: str) -> int:
    previous = [0] * (len(y) + 1)
    for i in range(len(x) - 1, -1, -1):
        current = [0] * (len(y) + 1)
        for j in range(len(y) - 1, -1, -1):
            current[j] = (
                1 + previous[j + 1]
                if x[i] == y[j]
                else max(previous[j], current[j + 1])
            )
        previous = current
    return previous[0]


def is_subsequence(candidate: str, text: str) -> bool:
    position = 0
    for character in candidate:
        position = text.find(character, position) + 1
        if position == 0:
            return False
    return True


def lcs_brute_force(x: str, y: str) -> str:
    best = ""
    for size in range(len(x) + 1):
        for indexes in combinations(range(len(x)), size):
            candidate = "".join(x[index] for index in indexes)
            if len(candidate) > len(best) and is_subsequence(candidate, y):
                best = candidate
    return best


def line_diff(original: Sequence[str], revised: Sequence[str]) -> list[str]:
    """Return a simple LCS-based line diff."""
    line_table = lcs_table_with_sequences(original, revised)
    result: list[str] = []
    i = j = 0
    while i < len(original) and j < len(revised):
        if original[i] == revised[j]:
            result.append(f"  {original[i]}")
            i += 1
            j += 1
        elif line_table[i + 1][j] >= line_table[i][j + 1]:
            result.append(f"- {original[i]}")
            i += 1
        else:
            result.append(f"+ {revised[j]}")
            j += 1
    result.extend(f"- {line}" for line in original[i:])
    result.extend(f"+ {line}" for line in revised[j:])
    return result


def diff_files(original_path: str | Path, revised_path: str | Path) -> list[str]:
    """Read two UTF-8 text files and return their LCS-based line diff."""
    original = Path(original_path).read_text(encoding="utf-8").splitlines()
    revised = Path(revised_path).read_text(encoding="utf-8").splitlines()
    return line_diff(original, revised)


def lcs_table_with_sequences(x: Sequence[str], y: Sequence[str]) -> list[list[int]]:
    table = [[0] * (len(y) + 1) for _ in range(len(x) + 1)]
    for i in range(len(x) - 1, -1, -1):
        for j in range(len(y) - 1, -1, -1):
            table[i][j] = (
                1 + table[i + 1][j + 1]
                if x[i] == y[j]
                else max(table[i + 1][j], table[i][j + 1])
            )
    return table


def optimal_bst(
    probabilities: Sequence[float], gaps: Sequence[float]
) -> tuple[float, list[list[int]]]:
    """Return expected cost and root table for the CLRS optimal-BST recurrence."""
    n = len(probabilities)
    expected = [[0.0] * (n + 1) for _ in range(n + 1)]
    weight = [[0.0] * (n + 1) for _ in range(n + 1)]
    roots = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        expected[i][i] = gaps[i]
        weight[i][i] = gaps[i]
    for length in range(1, n + 1):
        for i in range(n - length + 1):
            j = i + length
            expected[i][j] = float("inf")
            weight[i][j] = weight[i][j - 1] + probabilities[j - 1] + gaps[j]
            for root in range(i + 1, j + 1):
                candidate = (
                    expected[i][root - 1]
                    + expected[root][j]
                    + weight[i][j]
                )
                if candidate < expected[i][j]:
                    expected[i][j] = candidate
                    roots[i][j] = root
    return expected[0][n], roots


def print_bst(
    roots: list[list[int]], start: int, end: int, parent: str = "root"
) -> None:
    if start == end:
        print(f"  d{start} is the {parent}")
        return
    root = roots[start][end]
    print_bst(roots, start, root - 1, f"left child of k{root}")
    print_bst(roots, root, end, f"right child of k{root}")


def main() -> None:
    print("Q1: ROD CUTTING")
    for n in range(1, 11):
        revenue, pieces, _ = rod_cut_bottom_up(BASE_PRICES, n)
        print(f"n={n:2}: revenue={revenue:2}, pieces={pieces}")

    extended_prices = BASE_PRICES + [3 * i for i in range(11, 26)]
    solvers = [
        ("naive", rod_cut_naive),
        ("memoized", rod_cut_memoized),
        ("bottom-up", rod_cut_bottom_up),
    ]
    print("\nRod-cutting benchmark (counts are calls/states):")
    print("n    " + "  ".join(f"{name:>28}" for name, _ in solvers))
    for n in (5, 10, 15, 20, 25):
        values = [timed_rod(solver, extended_prices, n) for _, solver in solvers]
        formatted = "  ".join(
            f"count={value.calls:>9}, time={value.seconds:.6f}s" for value in values
        )
        print(f"{n:2}   {formatted}")

    print("\nQ2: MATRIX CHAIN MULTIPLICATION")
    chains = [[30, 35, 15, 5, 10, 20, 25], [5, 4, 6, 2, 7]]
    rng = Random(302)
    chains.extend([[rng.randint(2, 40) for _ in range(7)] for _ in range(5)])
    for dimensions in chains:
        optimal, parenthesisation = matrix_chain_bottom_up(dimensions)
        brute = matrix_chain_brute_force(dimensions)
        left_to_right = left_to_right_matrix_cost(dimensions)
        assert optimal == brute
        print(
            f"dims={dimensions}; optimal={optimal}; brute={brute}; "
            f"left-to-right={left_to_right}; order={parenthesisation}"
        )

    print("\nQ3: LONGEST COMMON SUBSEQUENCE")
    x, y = "ABCBDAB", "BDCABA"
    table = lcs_table(x, y)
    print("    " + " ".join(["-"] + list(y)))
    for character, row in zip("-" + x, table):
        print(f"{character}   " + " ".join(map(str, row)))
    sequence = lcs_reconstruct(x, y, table)
    print(f"LCS={sequence}; length={len(sequence)}; two-row={lcs_two_rows(x, y)}")
    print("Line diff:")
    for line in line_diff(["one", "two", "four"], ["one", "three", "four"]):
        print(line)

    print("\nLCS timing (same length strings, deterministic):")
    for length in range(5, 19):
        left = "".join(rng.choice("ABCD") for _ in range(length))
        right = "".join(rng.choice("ABCD") for _ in range(length))
        start = perf_counter()
        dp_length = lcs_two_rows(left, right)
        dp_time = perf_counter() - start
        start = perf_counter()
        brute_length = len(lcs_brute_force(left, right))
        brute_time = perf_counter() - start
        assert dp_length == brute_length
        print(
            f"length={length:2}: DP={dp_time:.6f}s, brute-force={brute_time:.6f}s"
        )

    print("\nQ4: OPTIONAL OPTIMAL BST")
    probabilities = [0.15, 0.10, 0.05, 0.10, 0.20]
    gaps = [0.05, 0.10, 0.05, 0.05, 0.05, 0.10]
    expected, roots = optimal_bst(probabilities, gaps)
    print(f"expected search cost={expected:.2f}")
    print_bst(roots, 0, len(probabilities))


if __name__ == "__main__":
    main()
