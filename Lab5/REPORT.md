# Lab 5: Sorting Algorithms

**Course:** CSF302  
**Student:** ____________________  
**Date:** ____________________

## 1. Objective

This experiment implements and compares four Quicksort variants, stable Counting
Sort, LSD Radix Sort, Merge Sort, and two inversion-counting algorithms. The
complete reproducible implementation is in [`lab5_sorting.py`](./lab5_sorting.py).

## 2. Methodology

All algorithms sort a copy of the input. Quicksort records element comparisons
and wall-clock time using `time.perf_counter()`. The four input distributions
are random integers, already sorted integers, reverse-sorted integers, and
integers chosen uniformly from 0 through 9. The requested Quicksort sizes are
1,000, 2,000, 4,000, 8,000, and 16,000.

Every recursive Quicksort routine recurses only on the smaller partition and
iterates over the larger partition. Therefore, auxiliary call-stack space is
`O(log n)` even when partitioning is highly unbalanced.

Run:

```text
python lab5_sorting.py --all
```

For a faster check while editing, use `python lab5_sorting.py --all --quick`.
The command writes `results/quicksort_results.csv`,
`results/integer_sort_results.csv`, and `results/inversion_results.csv`.

## 3. Q1: Quicksort variants

### Implementations

1. **Lomuto:** last element is the pivot.
2. **Hoare:** middle element is used as the partition pivot and the two
   indices scan inward.
3. **Randomised:** a randomly selected element is moved to the end and
   Lomuto partitioning is applied.
4. **Three-way:** the Dutch national flag partition creates `< pivot`, `= pivot`,
   and `> pivot` regions in one pass.

### Complexity analysis

| Variant | Random input | Sorted input | Reverse input | Many duplicates |
|---|---:|---:|---:|---:|
| Lomuto, last pivot | expected Θ(n log n) | Θ(n²) | Θ(n²) | Θ(n²) |
| Hoare, middle pivot | Θ(n log n) | Θ(n log n) | Θ(n log n) | Θ(n log n) |
| Randomised | expected Θ(n log n) | expected Θ(n log n) | expected Θ(n log n) | expected Θ(n log n), but duplicate-heavy inputs can still cause extra work |
| Three-way | expected/typical Θ(n log n) | Θ(n log n) with middle pivot | Θ(n log n) with middle pivot | Θ(n) when the number of distinct keys is small |

Lomuto has a quadratic recurrence on sorted and reverse-sorted data because
the last element is repeatedly an extreme pivot. With duplicate values,
`<= pivot` sends almost every equal key to one side, producing the same
unbalanced recurrence. Randomisation prevents an input order from consistently
selecting a bad pivot, but it does not guarantee that a bad sequence of random
pivots cannot occur. Three-way partitioning is the best choice for the 0--9
case because equal keys are removed from future partitions.

### Results table

The generated CSV contains one row for every algorithm, distribution, and
requested size. A representative report table can be produced from it with:

```python
import pandas as pd
q = pd.read_csv("results/quicksort_results.csv")
print(q[q.n == 16000].pivot(index="input", columns="algorithm", values="comparisons"))
print(q[q.n == 16000].pivot(index="input", columns="algorithm", values="seconds"))
```

The comparison counts are more portable than wall-clock seconds. Times depend
on processor, Python version, background load, and interpreter startup.

## 4. Q2: Counting Sort and Radix Sort

### Counting Sort

Counting Sort creates a frequency array of length `k + 1`, computes prefix
sums, and scans the input from right to left when placing items. The reverse
scan is the stability step: items with the same key retain their original
relative order.

For `n = 100,000`, the expected complexity is `Θ(n + k)` time and `Θ(n + k)`
space. Thus `k = 10` and `10³` should be very fast, while `k = 10⁷`
requires a large count array and may lose to comparison sorting because the
array initialization dominates. The implementation rejects values outside
`0..k` rather than silently producing an incorrect result.

Stability demonstration:

```text
Input pairs:  (3,0), (1,1), (3,2), (2,3)
Sorted pairs: (1,1), (2,3), (3,0), (3,2)
```

The two records with key 3 remain in original order `(3,0), (3,2)`, proving
stability. The supplied function sorts keys while preserving this behavior
when used with records and a key-based adaptation.

### LSD Radix Sort and Merge Sort

The program implements stable LSD Radix Sort in base 10 and base 256. For
non-negative integers up to `10^9`, base 10 uses about 10 passes and base 256
uses 4 byte passes. Each pass is stable Counting Sort over digits.

For `k = 10^9` and increasing `n`:

* Radix Sort has `Θ(dn)` time, where `d` is the fixed number of digit passes,
  so it tends toward linear growth.
* Merge Sort has `Θ(n log n)` time and `Θ(n)` auxiliary storage.
* Radix Sort normally wins for large arrays of bounded-width non-negative
  integers, especially in base 256.
* Merge Sort can win for small arrays because it has fewer setup passes and
  handles arbitrary comparable values, including negatives and strings after
  a suitable comparator.

The generated `integer_sort_results.csv` records timings for the requested
comparison. Counting Sort timings use values reduced into each tested range so
that every input satisfies the declared `k`.

## 5. Q3: Counting inversions

The brute-force algorithm tests every pair `(i,j)` with `i < j`, giving
`Θ(n²)` time and `O(1)` extra space. The Merge-Sort-based method counts cross
inversions whenever an item from the right half is selected before remaining
items in the left half. If the left item is `a[i]` and the selected right item
is smaller, exactly `mid - i` inversions are added. Its complexity is
`Θ(n log n)` time and `Θ(n)` auxiliary space.

For random arrays of sizes through 2,000, the program computes both answers and
asserts equality. The brute-force benchmark is intentionally stopped at
`n > 2,000`; the quadratic method becomes impractical long before 1,000,000,
whereas the merge method remains practical. The fast method is timed at
1,000, 2,000, 10,000, 100,000, and 1,000,000.

## 6. Kendall tau distance between two movie rankings

Run:

```text
python lab5_sorting.py --kendall
```

Enter each ranking as ten movie numbers from 1 to 10, best to worst. The
program maps User 1's ranking to positions in User 2's ranking and counts
inversions in that mapped sequence. This is exactly the number of discordant
movie pairs. For ten movies the maximum distance is
`10 choose 2 = 45`, and the program also prints the normalized distance.

Example:

```text
User 1: 1 2 3 4 5 6 7 8 9 10
User 2: 10 9 8 7 6 5 4 3 2 1
Kendall tau distance: 45/45
Normalized distance: 1.0000
```

## 7. Conclusion

No single sorting algorithm dominates every input. Fixed-pivot Lomuto
Quicksort is simple but has clear quadratic adversarial cases. Hoare
partitioning and randomized pivots avoid the particular sorted-input failure,
while three-way partitioning is especially effective when duplicate keys are
common. Counting Sort is ideal when `k` is small relative to `n`; Radix Sort
is effective for large collections of bounded-width integer keys; and Merge
Sort is the general-purpose stable baseline. Finally, inversion counting via
merge sort gives the same answer as brute force while reducing the running
time from quadratic to `Θ(n log n)`.
