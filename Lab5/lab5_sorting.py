"""Lab 5: sorting algorithms and inversion counting.

Run ``python lab5_sorting.py --all`` to generate benchmark CSV files and plots.
The algorithms use only the Python standard library; plots require matplotlib.
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
import time
from pathlib import Path
from typing import Callable, Iterable, Sequence, TypeVar

T = TypeVar("T")
ROOT = Path(__file__).resolve().parent


def _swap(a: list[T], i: int, j: int) -> None:
    a[i], a[j] = a[j], a[i]


def lomuto_partition(a: list[int], lo: int, hi: int, counter: list[int]) -> int:
    pivot = a[hi]
    i = lo
    for j in range(lo, hi):
        counter[0] += 1
        if a[j] <= pivot:
            _swap(a, i, j)
            i += 1
    _swap(a, i, hi)
    return i


def quicksort_lomuto(values: Sequence[int]) -> tuple[list[int], int]:
    a = list(values)
    comparisons = [0]

    def sort(lo: int, hi: int) -> None:
        while lo < hi:
            p = lomuto_partition(a, lo, hi, comparisons)
            if p - lo < hi - p:
                sort(lo, p - 1)
                lo = p + 1
            else:
                sort(p + 1, hi)
                hi = p - 1

    sort(0, len(a) - 1)
    return a, comparisons[0]


def hoare_partition(a: list[int], lo: int, hi: int, counter: list[int]) -> int:
    pivot = a[lo + (hi - lo) // 2]
    i, j = lo - 1, hi + 1
    while True:
        i += 1
        while a[i] < pivot:
            counter[0] += 1
            i += 1
        counter[0] += 1
        j -= 1
        while a[j] > pivot:
            counter[0] += 1
            j -= 1
        counter[0] += 1
        if i >= j:
            return j
        _swap(a, i, j)


def quicksort_hoare(values: Sequence[int]) -> tuple[list[int], int]:
    a = list(values)
    comparisons = [0]

    def sort(lo: int, hi: int) -> None:
        while lo < hi:
            p = hoare_partition(a, lo, hi, comparisons)
            if p - lo < hi - p:
                sort(lo, p)
                lo = p + 1
            else:
                sort(p + 1, hi)
                hi = p

    sort(0, len(a) - 1)
    return a, comparisons[0]


def quicksort_randomized(values: Sequence[int], seed: int = 0) -> tuple[list[int], int]:
    a = list(values)
    rng = random.Random(seed)
    comparisons = [0]

    def sort(lo: int, hi: int) -> None:
        while lo < hi:
            pivot_index = rng.randint(lo, hi)
            _swap(a, pivot_index, hi)
            p = lomuto_partition(a, lo, hi, comparisons)
            if p - lo < hi - p:
                sort(lo, p - 1)
                lo = p + 1
            else:
                sort(p + 1, hi)
                hi = p - 1

    sort(0, len(a) - 1)
    return a, comparisons[0]


def quicksort_three_way(values: Sequence[int]) -> tuple[list[int], int]:
    a = list(values)
    comparisons = [0]

    def sort(lo: int, hi: int) -> None:
        while lo < hi:
            pivot = a[lo + (hi - lo) // 2]
            lt, i, gt = lo, lo, hi
            while i <= gt:
                comparisons[0] += 1
                if a[i] < pivot:
                    _swap(a, lt, i)
                    lt += 1
                    i += 1
                elif a[i] > pivot:
                    _swap(a, i, gt)
                    gt -= 1
                else:
                    i += 1
            if lt - lo < hi - gt:
                sort(lo, lt - 1)
                lo = gt + 1
            else:
                sort(gt + 1, hi)
                hi = lt - 1

    sort(0, len(a) - 1)
    return a, comparisons[0]


def counting_sort(values: Sequence[int], k: int) -> list[int]:
    if k < 0:
        raise ValueError("k must be non-negative")
    counts = [0] * (k + 1)
    for value in values:
        if not 0 <= value <= k:
            raise ValueError(f"value {value} is outside 0..{k}")
        counts[value] += 1
    for value in range(1, k + 1):
        counts[value] += counts[value - 1]
    output = [0] * len(values)
    for value in reversed(values):
        counts[value] -= 1
        output[counts[value]] = value
    return output


def counting_sort_digit(values: Sequence[int], shift: int, base: int) -> list[int]:
    counts = [0] * base
    mask = base - 1
    for value in values:
        counts[(value >> shift) & mask] += 1
    for i in range(1, base):
        counts[i] += counts[i - 1]
    output = [0] * len(values)
    for value in reversed(values):
        digit = (value >> shift) & mask
        counts[digit] -= 1
        output[counts[digit]] = value
    return output


def radix_sort(values: Sequence[int], base: int = 10) -> list[int]:
    if base not in (10, 256):
        raise ValueError("base must be 10 or 256")
    if any(value < 0 for value in values):
        raise ValueError("radix_sort accepts non-negative integers")
    result = list(values)
    if not result:
        return result
    if base == 256:
        shift = 0
        while (max(result) >> shift) > 0:
            result = counting_sort_digit(result, shift, 256)
            shift += 8
    else:
        exp = 1
        maximum = max(result)
        while maximum // exp:
            counts = [0] * 10
            for value in result:
                counts[(value // exp) % 10] += 1
            for i in range(1, 10):
                counts[i] += counts[i - 1]
            output = [0] * len(result)
            for value in reversed(result):
                digit = (value // exp) % 10
                counts[digit] -= 1
                output[counts[digit]] = value
            result = output
            exp *= 10
    return result


def merge_sort(values: Sequence[int]) -> list[int]:
    if len(values) < 2:
        return list(values)
    mid = len(values) // 2
    left, right = merge_sort(values[:mid]), merge_sort(values[mid:])
    result: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]


def count_inversions_brute(values: Sequence[int]) -> int:
    return sum(values[i] > values[j] for i in range(len(values)) for j in range(i + 1, len(values)))


def count_inversions_merge(values: Sequence[int]) -> int:
    a = list(values)

    def sort(lo: int, hi: int) -> int:
        if hi - lo < 2:
            return 0
        mid = (lo + hi) // 2
        result = sort(lo, mid) + sort(mid, hi)
        merged: list[int] = []
        i, j = lo, mid
        while i < mid and j < hi:
            if a[i] <= a[j]:
                merged.append(a[i])
                i += 1
            else:
                merged.append(a[j])
                result += mid - i
                j += 1
        merged.extend(a[i:mid])
        merged.extend(a[j:hi])
        a[lo:hi] = merged
        return result

    return sort(0, len(a))


SORTERS: dict[str, Callable[[Sequence[int]], tuple[list[int], int]]] = {
    "lomuto": quicksort_lomuto,
    "hoare": quicksort_hoare,
    "randomized": quicksort_randomized,
    "three_way": quicksort_three_way,
}


def input_cases(n: int, rng: random.Random) -> dict[str, list[int]]:
    return {
        "random": [rng.randrange(10**9) for _ in range(n)],
        "sorted": list(range(n)),
        "reverse_sorted": list(range(n - 1, -1, -1)),
        "duplicates_0_9": [rng.randrange(10) for _ in range(n)],
    }


def benchmark_quicksorts(sizes: Iterable[int], output: Path, seed: int = 7) -> None:
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []
    for n in sizes:
        for case, data in input_cases(n, rng).items():
            for name, sorter in SORTERS.items():
                start = time.perf_counter()
                result, comparisons = sorter(data)
                elapsed = time.perf_counter() - start
                assert result == sorted(data)
                rows.append({"algorithm": name, "input": case, "n": n,
                             "comparisons": comparisons, "seconds": elapsed})
    write_csv(output, rows)


def benchmark_integer_sorts(sizes: Iterable[int], output: Path, seed: int = 7) -> None:
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []
    for n in sizes:
        data = [rng.randrange(10**9) for _ in range(n)]
        for name, sorter in {
            "counting_k_10": lambda x: counting_sort(x, 10),
            "counting_k_1000": lambda x: counting_sort(x, 1000),
            "counting_k_100000": lambda x: counting_sort(x, 100000),
            "counting_k_10000000": lambda x: counting_sort(x, 10000000),
            "radix_base_10": lambda x: radix_sort(x, 10),
            "radix_base_256": lambda x: radix_sort(x, 256),
            "merge_sort": merge_sort,
        }.items():
            # Counting-sort inputs must fit the declared key range.
            if name.startswith("counting"):
                k = int(name.split("_")[-1])
                sample = [value % (k + 1) for value in data]
            else:
                sample = data
            start = time.perf_counter()
            result = sorter(sample)
            elapsed = time.perf_counter() - start
            assert result == sorted(sample)
            rows.append({"algorithm": name, "n": n, "seconds": elapsed})
    write_csv(output, rows)


def benchmark_inversions(sizes: Iterable[int], output: Path, seed: int = 7) -> None:
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []
    for n in sizes:
        data = [rng.randrange(10**9) for _ in range(n)]
        start = time.perf_counter()
        fast = count_inversions_merge(data)
        rows.append({"algorithm": "merge", "n": n, "seconds": time.perf_counter() - start,
                     "inversions": fast})
        if n <= 2000:
            start = time.perf_counter()
            slow = count_inversions_brute(data)
            assert slow == fast
            rows.append({"algorithm": "brute", "n": n, "seconds": time.perf_counter() - start,
                         "inversions": slow})
    write_csv(output, rows)


def plot_results(results_dir: Path) -> None:
    """Create the timing plots required by the report."""
    import matplotlib.pyplot as plt

    def plot_csv(filename: str, x: str, y: str, title: str, output: str,
                 group: str) -> None:
        rows = list(csv.DictReader((results_dir / filename).open(encoding="utf-8")))
        groups = sorted({row[group] for row in rows})
        plt.figure(figsize=(9, 5))
        for value in groups:
            selected = [row for row in rows if row[group] == value]
            selected.sort(key=lambda row: float(row[x]))
            plt.plot([float(row[x]) for row in selected],
                     [float(row[y]) for row in selected], marker="o", label=value)
        plt.xlabel(x)
        plt.ylabel(y)
        plt.title(title)
        plt.grid(alpha=0.25)
        plt.legend()
        plt.tight_layout()
        plt.savefig(results_dir / output, dpi=160)
        plt.close()

    plot_csv("quicksort_results.csv", "n", "seconds", "Quicksort timing", "quicksort_times.png", "algorithm")
    plot_csv("integer_sort_results.csv", "n", "seconds", "Integer sorting timing", "integer_sort_times.png", "algorithm")
    plot_csv("inversion_results.csv", "n", "seconds", "Inversion counting timing", "inversion_times.png", "algorithm")


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def kendall_tau_from_input() -> None:
    print("Enter each ranking as 10 distinct movie numbers (1-10), best to worst.")
    first = list(map(int, input("User 1: ").split()))
    second = list(map(int, input("User 2: ").split()))
    if len(first) != 10 or len(second) != 10 or set(first) != set(range(1, 11)) or set(second) != set(range(1, 11)):
        raise ValueError("Each ranking must contain every number from 1 through 10 exactly once.")
    position = {movie: index for index, movie in enumerate(second)}
    mapped = [position[movie] for movie in first]
    distance = count_inversions_merge(mapped)
    total = 10 * 9 // 2
    print(f"Kendall tau distance: {distance}/{total}")
    print(f"Normalized distance: {distance / total:.4f}")


def validate() -> None:
    rng = random.Random(11)
    for n in range(0, 100):
        data = [rng.randrange(20) for _ in range(n)]
        assert quicksort_lomuto(data)[0] == sorted(data)
        assert quicksort_hoare(data)[0] == sorted(data)
        assert quicksort_randomized(data)[0] == sorted(data)
        assert quicksort_three_way(data)[0] == sorted(data)
        assert count_inversions_brute(data) == count_inversions_merge(data)
    pairs = [(3, 0), (1, 1), (3, 2), (2, 3)]
    assert sorted(pairs, key=lambda pair: pair[0]) == [(1, 1), (2, 3), (3, 0), (3, 2)]
    assert counting_sort([3, 1, 3, 2], 3) == [1, 2, 3, 3]
    print("All correctness checks passed.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="run requested benchmarks")
    parser.add_argument("--quick", action="store_true", help="use smaller benchmark sizes")
    parser.add_argument("--kendall", action="store_true", help="calculate distance interactively")
    args = parser.parse_args()
    validate()
    if args.kendall:
        kendall_tau_from_input()
    if args.all:
        out = ROOT / "results"
        quick_sizes = [1000, 2000, 4000]
        benchmark_quicksorts(quick_sizes if args.quick else [1000, 2000, 4000, 8000, 16000],
                             out / "quicksort_results.csv")
        benchmark_integer_sorts([10000, 50000, 100000] if args.quick else [100000],
                                out / "integer_sort_results.csv")
        benchmark_inversions([100, 500, 1000, 2000, 10000] if args.quick else
                             [1000, 2000, 10000, 100000, 1000000],
                             out / "inversion_results.csv")
        plot_results(out)
        print(f"Benchmark CSV files written to {out}")


if __name__ == "__main__":
    main()
