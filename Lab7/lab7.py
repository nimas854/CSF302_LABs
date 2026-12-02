"""Lab 7: greedy, graph, compression, and randomized algorithms.

Run ``python lab7.py`` to reproduce the experiments and print a compact
results report.  The functions are also usable independently for coursework.
"""

from __future__ import annotations

import heapq
import math
import random
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


def activity_selection(activities: Sequence[tuple[int, int]]) -> list[tuple[int, int]]:
    selected: list[tuple[int, int]] = []
    finish = -math.inf
    for start, end in sorted(activities, key=lambda a: (a[1], a[0])):
        if start >= finish:
            selected.append((start, end))
            finish = end
    return selected


def activity_selection_by(
    activities: Sequence[tuple[int, int]], rule: str
) -> list[tuple[int, int]]:
    keys = {
        "earliest_start": lambda a: (a[0], a[1]),
        "shortest_duration": lambda a: (a[1] - a[0], a[0], a[1]),
    }
    if rule not in keys:
        raise ValueError(f"unknown rule: {rule}")
    selected: list[tuple[int, int]] = []
    finish = -math.inf
    for start, end in sorted(activities, key=keys[rule]):
        if start >= finish:
            selected.append((start, end))
            finish = end
    return selected


@dataclass(frozen=True)
class Item:
    value: float
    weight: float


def fractional_knapsack(items: Sequence[Item], capacity: float) -> tuple[float, list[float]]:
    if capacity < 0 or any(item.weight <= 0 for item in items):
        raise ValueError("capacity must be non-negative and weights must be positive")
    fractions = [0.0] * len(items)
    remaining = capacity
    total = 0.0
    for index, item in sorted(
        enumerate(items), key=lambda x: x[1].value / x[1].weight, reverse=True
    ):
        amount = min(item.weight, remaining)
        fractions[index] = amount / item.weight
        total += item.value * fractions[index]
        remaining -= amount
        if remaining <= 0:
            break
    return total, fractions


def zero_one_greedy(items: Sequence[Item], capacity: int) -> float:
    weight = value = 0.0
    for item in sorted(items, key=lambda x: x.value / x.weight, reverse=True):
        if weight + item.weight <= capacity:
            weight += item.weight
            value += item.value
    return value


def zero_one_dp(items: Sequence[Item], capacity: int) -> float:
    dp = [0.0] * (capacity + 1)
    for item in items:
        for current in range(capacity, int(item.weight) - 1, -1):
            dp[current] = max(dp[current], dp[current - int(item.weight)] + item.value)
    return dp[capacity]


def huffman_codes(text: str) -> dict[str, str]:
    frequencies = Counter(text)
    if not frequencies:
        return {}
    heap: list[tuple[int, int, str | tuple]] = [
        (frequency, index, char) for index, (char, frequency) in enumerate(frequencies.items())
    ]
    heapq.heapify(heap)
    next_id = len(heap)
    while len(heap) > 1:
        left_frequency, _, left = heapq.heappop(heap)
        right_frequency, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (left_frequency + right_frequency, next_id, (left, right)))
        next_id += 1

    codes: dict[str, str] = {}

    def visit(node: str | tuple, prefix: str) -> None:
        if isinstance(node, str):
            codes[node] = prefix or "0"
        else:
            visit(node[0], prefix + "0")
            visit(node[1], prefix + "1")

    visit(heap[0][2], "")
    return codes


def huffman_encode(text: str, codes: dict[str, str]) -> str:
    return "".join(codes[char] for char in text)


def huffman_decode(bits: str, codes: dict[str, str]) -> str:
    reverse = {code: char for char, code in codes.items()}
    decoded: list[str] = []
    current = ""
    for bit in bits:
        current += bit
        if current in reverse:
            decoded.append(reverse[current])
            current = ""
    if current:
        raise ValueError("encoded bit string ends with an incomplete code")
    return "".join(decoded)


def dijkstra(
    graph: dict[int, list[tuple[int, float]]], source: int
) -> tuple[dict[int, float], dict[int, int | None]]:
    distances = {vertex: math.inf for vertex in graph}
    previous: dict[int, int | None] = {vertex: None for vertex in graph}
    distances[source] = 0
    queue: list[tuple[float, int]] = [(0, source)]
    while queue:
        distance, vertex = heapq.heappop(queue)
        if distance != distances[vertex]:
            continue
        for neighbor, weight in graph[vertex]:
            candidate = distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = vertex
                heapq.heappush(queue, (candidate, neighbor))
    return distances, previous


def read_directed_graph(path: str | Path) -> dict[int, list[tuple[int, float]]]:
    """Read ``u v weight`` edges, with optional ``#`` comments."""
    graph: dict[int, list[tuple[int, float]]] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        first, second, weight = line.split()
        u, v = int(first), int(second)
        graph.setdefault(u, []).append((v, float(weight)))
        graph.setdefault(v, [])
    return graph


def reconstruct_path(previous: dict[int, int | None], source: int, target: int) -> list[int]:
    path: list[int] = []
    current: int | None = target
    while current is not None:
        path.append(current)
        if current == source:
            return path[::-1]
        current = previous.get(current)
    return []


class DisjointSet:
    def __init__(self, vertices: Iterable[int]) -> None:
        self.parent = {vertex: vertex for vertex in vertices}
        self.rank = {vertex: 0 for vertex in vertices}

    def find(self, vertex: int) -> int:
        if self.parent[vertex] != vertex:
            self.parent[vertex] = self.find(self.parent[vertex])
        return self.parent[vertex]

    def union(self, first: int, second: int) -> bool:
        first, second = self.find(first), self.find(second)
        if first == second:
            return False
        if self.rank[first] < self.rank[second]:
            first, second = second, first
        self.parent[second] = first
        if self.rank[first] == self.rank[second]:
            self.rank[first] += 1
        return True


def kruskal(vertices: Sequence[int], edges: Sequence[tuple[int, int, float]]) -> float:
    sets = DisjointSet(vertices)
    total = 0.0
    chosen = 0
    for weight, first, second in sorted((w, u, v) for u, v, w in edges):
        if sets.union(first, second):
            total += weight
            chosen += 1
    if chosen != len(vertices) - 1:
        raise ValueError("graph is disconnected")
    return total


def prim(vertices: Sequence[int], edges: Sequence[tuple[int, int, float]]) -> float:
    graph = {vertex: [] for vertex in vertices}
    for first, second, weight in edges:
        graph[first].append((weight, second))
        graph[second].append((weight, first))
    start = vertices[0]
    visited = {start}
    queue = list(graph[start])
    heapq.heapify(queue)
    total = 0.0
    while queue and len(visited) < len(vertices):
        weight, vertex = heapq.heappop(queue)
        if vertex in visited:
            continue
        visited.add(vertex)
        total += weight
        for next_weight, neighbor in graph[vertex]:
            if neighbor not in visited:
                heapq.heappush(queue, (next_weight, neighbor))
    if len(visited) != len(vertices):
        raise ValueError("graph is disconnected")
    return total


def quickselect(values: Sequence[int], k: int, rng: random.Random) -> int:
    if not 0 <= k < len(values):
        raise IndexError("k is outside the input")
    data = list(values)
    while data:
        pivot = data[rng.randrange(len(data))]
        left = [x for x in data if x < pivot]
        equal = [x for x in data if x == pivot]
        if k < len(left):
            data = left
        elif k < len(left) + len(equal):
            return pivot
        else:
            data = [x for x in data if x > pivot]
            k -= len(left) + len(equal)
    raise RuntimeError("quickselect failed")


def is_probable_prime(
    n: int,
    rounds: int = 8,
    rng: random.Random | None = None,
    small_prime_check: bool = True,
) -> bool:
    if n < 2:
        return False
    if small_prime_check:
        for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            if n == prime:
                return True
            if n % prime == 0:
                return False
    exponent, odd_part = n - 1, 0
    while exponent % 2 == 0:
        exponent //= 2
        odd_part += 1
    rng = rng or random.Random()
    for _ in range(rounds):
        base = rng.randrange(2, n - 1)
        value = pow(base, exponent, n)
        if value in (1, n - 1):
            continue
        for _ in range(odd_part - 1):
            value = pow(value, 2, n)
            if value == n - 1:
                break
        else:
            return False
    return True


def trial_division(n: int) -> bool:
    if n < 2:
        return False
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 1 if divisor == 2 else 2
    return True


def demonstrate() -> dict[str, object]:
    rng = random.Random(20261111)
    activities = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11)]
    counterexample: dict[str, tuple[list[tuple[int, int]], int, int]] = {}
    for _ in range(10000):
        candidate = [(rng.randrange(0, 20), rng.randrange(1, 21)) for _ in range(10)]
        candidate = [(s, f) if s < f else (f - 1, f) for s, f in candidate]
        optimal = len(activity_selection(candidate))
        for rule in ("earliest_start", "shortest_duration"):
            result = len(activity_selection_by(candidate, rule))
            if result < optimal and rule not in counterexample:
                counterexample[rule] = (candidate, optimal, result)

    worst_ratio = 1.0
    worst_case = None
    for _ in range(2000):
        items = [Item(rng.randint(1, 100), rng.randint(1, 20)) for _ in range(12)]
        capacity = rng.randint(10, 50)
        greedy = zero_one_greedy(items, capacity)
        optimal = zero_one_dp(items, capacity)
        ratio = zero_one_greedy(items, capacity) / optimal if optimal else 1.0
        if ratio < worst_ratio:
            worst_ratio, worst_case = ratio, (items, capacity, greedy, optimal)

    huffman_texts = [
        "aaaaabbbbcccdde",
        "the quick brown fox jumps over the lazy dog\n" * 4,
        Path(__file__).read_text(encoding="utf-8"),
    ]
    compression = []
    code_tables = []
    for text in huffman_texts:
        codes = huffman_codes(text)
        bits = huffman_encode(text, codes)
        assert huffman_decode(bits, codes) == text
        compression.append((len(text), len(bits), len(bits) / (8 * len(text))))
        code_tables.append(codes)

    graph = {0: [(1, 4), (2, 1)], 1: [(3, 1)], 2: [(1, 2), (3, 5)], 3: []}
    distances, previous = dijkstra(graph, 0)
    paths = {vertex: reconstruct_path(previous, 0, vertex) for vertex in graph}
    negative_graph = {0: [(1, 2), (2, 5)], 1: [(2, -4)], 2: []}
    negative_result = dijkstra(negative_graph, 0)[0]

    vertices = list(range(30))
    edges = [(u, v, rng.randint(1, 100)) for u in vertices for v in range(u + 1, 30) if rng.random() < 0.12]
    for vertex in range(1, 30):
        edges.append((vertex - 1, vertex, rng.randint(1, 100)))
    assert math.isclose(kruskal(vertices, edges), prim(vertices, edges))

    prime_samples = [rng.randrange(10**11, 10**12) | 1 for _ in range(20)]
    disagreements = sum(
        is_probable_prime(number, rng=random.Random(number)) != trial_division(number)
        for number in prime_samples
    )
    false_prime_561 = sum(
        is_probable_prime(
            561, rounds=1, rng=random.Random(seed), small_prime_check=False
        )
        for seed in range(1000)
    )
    quickselect_timings = []
    for size in (10_000, 100_000, 1_000_000):
        values = list(range(size))
        rng.shuffle(values)
        start = time.perf_counter()
        answer = quickselect(values, size // 2, rng)
        quickselect_time = time.perf_counter() - start
        start = time.perf_counter()
        sorted_answer = sorted(values)[size // 2]
        sort_time = time.perf_counter() - start
        assert answer == sorted_answer
        quickselect_timings.append((size, quickselect_time, sort_time))

    return {
        "activities": {
            "input": activities,
            "selected": activity_selection(activities),
            "counterexamples": counterexample,
        },
        "knapsack": {"worst_ratio": worst_ratio, "case": worst_case},
        "huffman": {"compression": compression, "code_tables": code_tables},
        "dijkstra": {
            "distances": distances,
            "paths": paths,
            "negative_edge_result": negative_result,
        },
        "mst_weight": kruskal(vertices, edges),
        "miller_rabin_disagreements": disagreements,
        "carmichael_561_false_prime_count": false_prime_561,
        "quickselect_timings": quickselect_timings,
    }


if __name__ == "__main__":
    from pprint import pprint

    pprint(demonstrate())
