# Lab 6: Dynamic Programming

**Course:** CSF302  
**Topics:** Rod cutting, matrix-chain multiplication, LCS, and optimal BST  
**Implementation:** [`lab6_dynamic_programming.py`](./lab6_dynamic_programming.py)

## 1. Rod cutting

The price table is `p = [0, 1, 5, 8, 9, 10, 17, 17, 20, 24, 30]`; index zero
is a convenient unused sentinel. The three implementations are:

1. **Naive recursion:** tries every first-piece length and recomputes every
   remaining subproblem.
2. **Top-down memoization:** uses the same recurrence but stores each solved
   rod length.
3. **Bottom-up tabulation:** fills `revenue[length]` from length 1 through
   `n`, and stores the first piece that produced the optimum.

For `n = 1..10`, the bottom-up implementation prints:

| n | Maximum revenue | One optimal set of pieces |
|---:|---:|---|
| 1 | 1 | `[1]` |
| 2 | 5 | `[2]` |
| 3 | 8 | `[3]` |
| 4 | 10 | `[2, 2]` |
| 5 | 13 | `[2, 3]` |
| 6 | 17 | `[6]` |
| 7 | 18 | `[1, 6]` |
| 8 | 22 | `[2, 6]` |
| 9 | 25 | `[3, 6]` |
| 10 | 30 | `[10]` |

For lengths greater than 10, the experiment extends the table with
`p[i] = 3i`. The benchmark reports recursive calls for the first two
algorithms and DP states (inner-loop iterations) for bottom-up:

| n | Naive count | Memoized count | Bottom-up states |
|---:|---:|---:|---:|
| 5 | 32 | 16 | 15 |
| 10 | 1024 | 56 | 55 |
| 15 | 32768 | 121 | 120 |
| 20 | 1048576 | 211 | 210 |
| 25 | 33554432 | 326 | 325 |

The naive recurrence has approximately `2^n` calls, because it branches over
all possible first cuts and repeatedly solves the same suffix lengths.
Memoization reduces the number of calls to a quadratic-scale amount: there are
only `n + 1` distinct subproblems, although calls made while examining
transitions are still counted. Bottom-up has exactly
`1 + 2 + ... + n = n(n+1)/2` candidate evaluations and no recursion. Thus the
asymptotic running time changes from exponential to `O(n^2)`, with `O(n)`
stored values for the memoized and bottom-up approaches.

Measured wall-clock times are machine-dependent; run the script to obtain the
timings on the current computer.

## 2. Matrix-chain multiplication

For dimensions `d[0..m]`, the recurrence is

```text
m[i,j] = min over i <= k < j of
         m[i,k] + m[k+1,j] + d[i-1] * d[k] * d[j]
```

The bottom-up table stores both the minimum cost and the split point, which is
used to reconstruct the optimal parenthesization. A memoized exhaustive
recursive search is used as an independent verification for chains of at most
8 matrices.

The required first chain has:

```text
dimensions = [30, 35, 15, 5, 10, 20, 25]
optimal cost = 15125
parenthesization = ((A1(A2A3))((A4A5)A6))
left-to-right cost = 29125
```

The second chain and five deterministic random chains are also checked by the
program. Every brute-force result is asserted equal to the DP result. The
left-to-right cost is printed beside each optimal cost so that the effect of
parenthesization is visible.

## 3. Longest common subsequence

For `X = ABCBDAB` and `Y = BDCABA`, the bottom-up table is:

```text
      -  B  D  C  A  B  A
-     4  3  3  3  2  1  0
A     4  3  3  2  2  1  0
B     4  3  3  2  2  1  0
C     4  3  2  2  2  1  0
B     3  3  2  2  1  1  0
D     2  2  2  2  1  1  0
A     1  1  1  1  1  0  0
B     0  0  0  0  0  0  0
```

One reconstructed LCS is `BCBA`, with length 4. Other valid length-4 LCSs
may also be produced depending on tie-breaking.

The space-optimized implementation keeps only two rows and returns the
length, using `O(min(|X|, |Y|))` extra space. The full table uses
`O(|X||Y|)` space and permits reconstruction.

The brute-force comparison enumerates every subsequence of `X` and checks
whether it is a subsequence of `Y`. It therefore takes exponential time
(`O(2^|X|)` candidates), while DP takes `O(|X||Y|)` time. The script measures
both methods for lengths 5 through 18 and asserts that they return the same
length.

### Line-by-line diff

The same LCS recurrence works on sequences of lines. For example:

```text
  one
- two
+ three
  four
```

Unchanged lines are prefixed with two spaces, removed lines with `-`, and
added lines with `+`. The `line_diff` function can be called with the lines
read from two text files.

## 4. Optional: optimal binary search tree

Using

```text
p = [0.15, 0.10, 0.05, 0.10, 0.20]
q = [0.05, 0.10, 0.05, 0.05, 0.05, 0.10]
```

the CLRS optimal-BST recurrence gives an expected search cost of **2.75**.
The optimal tree has `k2` as its root. Its nonempty-key structure is:

```text
        k2
       /  \
     k1    k5
          /
         k4
        /
       k3
```

The program also prints the dummy leaves `d0` through `d5` and identifies each
as the appropriate missing-child position.

## How to run

From this directory:

```text
python lab6_dynamic_programming.py
```

The program uses only the Python standard library. It runs assertions for the
matrix-chain and LCS cross-checks, so an incorrect result stops the run rather
than being silently reported as successful.
