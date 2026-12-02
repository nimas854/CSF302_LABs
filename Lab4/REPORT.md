# CSF302 Lab 4 Report: Efficient Modular Exponentiation

## Objective
This experiment compares repeated multiplication with square-and-multiply for integers and matrices, then applies matrix exponentiation to Fibonacci numbers and directed-graph walks.

## Part A: Scalar modular exponentiation

For `a^b mod m`, the naive method performs `b` modular multiplications, so its time complexity is O(b). Binary exponentiation examines the bits of `b`, using `b & 1` to detect an odd exponent and `b >>= 1` to halve it; its complexity is O(log b). Both methods reduce the base first, so negative bases are handled correctly. The zero exponent returns `1 mod m`; negative exponents and moduli below one raise `ValueError`.

### Scalar benchmark

| b | Naive (s) | Binary (s) | Speedup |
|---:|---:|---:|---:|
| 10 | 0.00000350 | 0.00000290 | 1.2x |
| 100 | 0.00000930 | 0.00000220 | 4.2x |
| 1,000 | 0.00008920 | 0.00000350 | 25.5x |
| 10,000 | 0.00104870 | 0.00000500 | 209.7x |
| 100,000 | 0.01101470 | 0.00001040 | 1059.1x |
| 1,000,000 | 0.12450860 | 0.00001000 | 12450.9x |

The two implementations were checked on several positive and negative bases, exponents, and moduli; all results matched Python's `pow(a, b, m)`.

## Part B: Matrix modular exponentiation

`matrix_multiply` uses the standard triple loop and reduces every accumulated element modulo `m`. Matrix exponentiation returns the identity for exponent zero. Naive matrix exponentiation is O(n d^3), while binary exponentiation is O(log n d^3), where `d` is the matrix dimension.

### Matrix benchmark

Binary timings are reported for every requested dimension and exponent. Naive timings are measured when `d^3 n <= 20,000,000` scalar products; larger cases are marked `not run` because their result is mathematically unchanged but the linear-time benchmark is unnecessarily disruptive.

| d | n | Naive (s) | Binary (s) |
|---:|---:|---:|---:|
| 2 | 16 | 0.000074 | 0.000051 |
| 2 | 32 | 0.000146 | 0.000035 |
| 2 | 64 | 0.000271 | 0.000038 |
| 2 | 128 | 0.000536 | 0.000041 |
| 2 | 256 | 0.001089 | 0.000046 |
| 2 | 512 | 0.002769 | 0.000049 |
| 2 | 1024 | 0.007755 | 0.000100 |
| 2 | 2048 | 0.015368 | 0.000104 |
| 2 | 4096 | 0.025036 | 0.000105 |
| 4 | 16 | 0.000274 | 0.000116 |
| 4 | 32 | 0.000554 | 0.000137 |
| 4 | 64 | 0.001082 | 0.000132 |
| 4 | 128 | 0.002203 | 0.000147 |
| 4 | 256 | 0.004430 | 0.000168 |
| 4 | 512 | 0.009142 | 0.000182 |
| 4 | 1024 | 0.020750 | 0.000240 |
| 4 | 2048 | 0.038419 | 0.000376 |
| 4 | 4096 | 0.075571 | 0.000244 |
| 8 | 16 | 0.001616 | 0.000589 |
| 8 | 32 | 0.003407 | 0.000659 |
| 8 | 64 | 0.006783 | 0.000765 |
| 8 | 128 | 0.014155 | 0.000857 |
| 8 | 256 | 0.030409 | 0.001120 |
| 8 | 512 | 0.059847 | 0.001098 |
| 8 | 1024 | 0.115084 | 0.001183 |
| 8 | 2048 | 0.241768 | 0.001386 |
| 8 | 4096 | 0.494721 | 0.001414 |
| 16 | 16 | 0.012197 | 0.004163 |
| 16 | 32 | 0.025384 | 0.004926 |
| 16 | 64 | 0.061891 | 0.005606 |
| 16 | 128 | 0.133213 | 0.008797 |
| 16 | 256 | 0.225015 | 0.007151 |
| 16 | 512 | 0.414776 | 0.007845 |
| 16 | 1024 | 0.853684 | 0.009671 |
| 16 | 2048 | 1.699058 | 0.010349 |
| 16 | 4096 | 3.455311 | 0.010381 |
| 32 | 16 | 0.092295 | 0.031465 |
| 32 | 32 | 0.195518 | 0.039022 |
| 32 | 64 | 0.421094 | 0.048445 |
| 32 | 128 | 0.884900 | 0.050013 |
| 32 | 256 | 1.690345 | 0.055582 |
| 32 | 512 | 3.234744 | 0.060970 |
| 32 | 1024 | not run | 0.075110 |
| 32 | 2048 | not run | 0.075336 |
| 32 | 4096 | not run | 0.084652 |

## Applications

### Fibonacci

Using `[[1, 1], [1, 0]]^n`, the entry at row 0, column 1 is F(n). Therefore, F(10^18) mod (10^9 + 7) = **209783453**. Only about 60 squaring steps are needed; preceding Fibonacci values are never generated.

### Directed-graph walks

For an adjacency matrix A, `(A^k)[u][v]` counts walks of exactly k edges from u to v. The implementation exposes this as `walks_of_length` and applies the modulus after matrix operations.

## Correctness checks

- Scalar naive and binary outputs matched across deterministic test cases.
- Matrix naive and binary outputs matched for multiple dimensions, exponents, and moduli.
- Input validation was checked for zero/negative exponents, negative bases, invalid moduli, nonsquare matrices, and invalid graph vertices.

## Conclusion

Binary exponentiation is the appropriate general-purpose method: it produces the same results while replacing linear dependence on the exponent with logarithmic dependence. The same improvement makes very large Fibonacci indices and long graph-walk lengths practical.

Raw measurements are in `results/scalar_benchmark.csv` and `results/matrix_benchmark.csv`.
