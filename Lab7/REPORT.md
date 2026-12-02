# Lab 7: Greedy and Randomized Algorithms

## Reproduction

From this directory, run:

```text
python lab7.py
```

The experiment uses a fixed random seed (`20261111`) so the reported
counterexamples and comparisons are reproducible. Timings are
machine-dependent; the script prints fresh timings on each run.

## Q1: Activity Selection and Knapsack

`activity_selection` sorts by increasing finish time and accepts an activity
when its start is at least the finish time of the last selected activity.
This is the optimal earliest-finish greedy algorithm. The script also tests
earliest-start and shortest-duration rules over 10,000 random activity sets
and records the first case in which each is worse.

Fractional knapsack sorts by value/weight and takes a fraction of the last
item when necessary. The same ordering is deliberately applied to 0/1
knapsack, then compared with a capacity-indexed dynamic-programming solution
over 2,000 random instances. The reported worst ratio is:

```text
greedy value / optimal DP value = 0.4967320261
```

The corresponding instance had capacity 11, greedy value 76, and DP optimum
153. The ratio is not guaranteed to be the theoretical worst possible; it is
the worst found in this finite randomized experiment. Fractional knapsack is
optimal for divisible items, but ratio ordering is not generally optimal for
0/1 items.

## Q2: Huffman Coding

`huffman_codes` builds a binary tree with a min-heap. The script prints codes
and encodes/decodes three texts:

1. A short highly repetitive string.
2. Four copies of the pangram.
3. This Python source file.

For this run, the output tuples `(characters, Huffman bits, ratio)` were:

```text
(15, 33, 0.275000)
(176, 796, 0.565341)
(13574, 62464, 0.575217)
```

The ratio is `Huffman bits / (8 * characters)`. Decoding is asserted to equal
the original text. The implementation uses one-bit code `0` for a
single-symbol file, which also handles that edge case correctly.

## Q3: Shortest Paths and MST

Dijkstra's algorithm uses a binary heap and predecessor pointers. The script
prints distances on a small directed graph and demonstrates the negative-edge
failure case:

```text
0 -> 1 has weight 2, 1 -> 2 has weight -4, 0 -> 2 has weight 5
```

The true distance to vertex 2 is -2, while a standard settled-vertex
implementation of Dijkstra would incorrectly retain 5. This implementation
does not reject negative edges and may revise a vertex; therefore the example
is a warning that Dijkstra's correctness requires non-negative edge weights,
not a claim that every implementation must produce exactly the same wrong
value.

Kruskal sorts edges and uses union-find with path compression and union by
rank. Prim grows a tree from one vertex using a binary heap. The script
generates a connected random graph and asserts that both algorithms return
the same total MST weight (530.0 in the reproducible run).

For `V = 1,000`, the following run used 2,999 sparse edges and 250,999 dense
edges. Times are seconds on the development machine:

| Graph | Edges | Kruskal | Prim |
|---|---:|---:|---:|
| Sparse (`E ≈ 3V`) | 2,999 | 0.0054 | 0.0047 |
| Dense (`E ≈ V²/4`) | 250,999 | 0.5761 | 0.4731 |

These are one run rather than a hardware-independent benchmark. In the
expected asymptotic comparison, Kruskal is
`O(E log E)` and Prim with a binary heap is `O(E log V)`. Thus Prim normally
has the advantage on dense graphs, while sparse-graph performance is often
close and depends on sorting and Python heap overhead.

## Q4: Randomized Algorithms

`quickselect` chooses a random pivot and partitions repeatedly. Its expected
time is `O(n)`, compared with `O(n log n)` for sorting followed by indexing.
The script compares both for `n = 10^4, 10^5, 10^6`; output timings depend on
the computer.

`is_probable_prime` implements Miller-Rabin using modular exponentiation.
It is compared with trial division on 20 random odd 12-digit integers, with
zero disagreements in this run. With 1 random round on Carmichael number 561,
12 of 1,000 trials accepted it as probably prime. This illustrates that a
single round is not a sufficient primality guarantee.

## Complexity summary

| Algorithm | Time | Extra space |
|---|---:|---:|
| Activity selection | `O(n log n)` | `O(n)` |
| Fractional knapsack | `O(n log n)` | `O(n)` |
| 0/1 knapsack DP | `O(nC)` | `O(C)` |
| Huffman coding | `O(m log σ)` tree construction | `O(σ)` |
| Dijkstra with binary heap | `O((V+E) log V)` | `O(V+E)` |
| Kruskal | `O(E log E)` | `O(V)` |
| Prim with binary heap | `O(E log V)` | `O(V+E)` |
| Randomized quickselect | expected `O(n)` | `O(n)` in this simple implementation |
| Miller-Rabin | `O(rounds · log³ n)` bit operations | `O(1)` |
