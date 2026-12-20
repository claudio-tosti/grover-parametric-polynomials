# Reproduction report (full mode)

```
{
 "python": "3.13.18 (main, Oct 26 2026, 15:28:15) [GCC 13.3.0]",
 "platform": "Linux-6.6.159+-x86_64-with-glibc2.39",
 "mpmath": "1.3.0",
 "python_flint": "0.9.0",
 "git_commit": null,
 "script_sha256": "not available (run from a notebook cell)",
 "seed": 12345
}
```

## Sections 2-3: exact identities (rational arithmetic)

[PASS] Lemma 2.1 == exact state-vector simulation (N=16, k<=10)
[PASS] binomial(2.6), k<=30, 7 rational values of a
[PASS] three-term(2.5), k<=30, 7 rational values of a
[PASS] invariant(2.3 Q_k=4a), k<=30, 7 rational values of a
[PASS] normalisation, k<=30, 7 rational values of a
[PASS] alpha=1-(1-a)t^2, k<=30, 7 rational values of a
| k | t_k (2.5) | b_k(y) | V_k(c) | U_k-U_{k-1} | det M_k |
|---|---|---|---|---|---|
| 1 | 1/2 | 1/2 | 1/2 | 1/2 | 1/2 |
| 2 | -1/4 | -1/4 | -1/4 | -1/4 | -1/4 |
| 3 | -7/8 | -7/8 | -7/8 | -7/8 | -7/8 |
| 4 | -17/16 | -17/16 | -17/16 | -17/16 | -17/16 |
| 5 | -23/32 | -23/32 | -23/32 | -23/32 | -23/32 |
| 6 | -1/64 | -1/64 | -1/64 | -1/64 | -1/64 |

_Table 2: N=8; all five columns must coincide exactly._

[PASS] Table 2: five forms agree exactly (k=1..6)
| k | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| beta_k | 0.35355 | 0.88388 | 0.97227 | 0.57452 | -0.11049 | -0.74025 | -0.99989 |
| alpha_k | 0.1250 | 0.7812 | 0.9453 | 0.3301 | 0.0122 | 0.5480 | 0.9998 |

_Table 3: N=8. Paper: alpha = 0.1250 0.7813 0.9453 0.3301 0.0122 0.5480 0.9998_

[PASS] Table 3 alpha_k match paper to 4 decimals (alpha_1 = 0.78125 exactly; paper rounds half-up)
(section 'identities' took 0.2s)

## Sections 2.4, 4.1-4.3, 5 and Appendix A: paths, Corollary 4.2, Tables 4 and 6

[PASS] Theorem 2.5: t_k = sum over paths of y^(i(h)) (exact, k<=12, 3 values of a)
[PASS] Theorem 2.5: number of paths with i sojourns = C(k+i,2i) (k<=12)
[PASS] Theorem 2.5: the map (u_m, v_m) -> (u_m+m-1, v_m+m) is into strictly increasing sequences in {0..k+i-1}
[PASS] Corollary 4.2: min{k>=1: t_k + t_(k+1) <= 0} = k_opt on 12500 random rational a -- violations=0
[PASS] t_k + t_(k+1) = 2 T_(k+1)(1-2a) (exact, k<30, 4 values of a)
| N | k_opt | i | C(k+i,2i) | term | partial sum |
|---|---|---|---|---|---|
| 4 | 1 | 0 | 1 | +1.000000 | +1.000000 |
| 4 | 1 | 1 | 1 | -1.000000 | +0.000000 |
| 4 | 1 | alpha |  |  | 1.0000 |
| 16 | 3 | 0 | 1 | +1.000000 | +1.000000 |
| 16 | 3 | 1 | 6 | -1.500000 | -0.500000 |
| 16 | 3 | 2 | 5 | +0.312500 | -0.187500 |
| 16 | 3 | 3 | 1 | -0.015625 | -0.203125 |
| 16 | 3 | alpha |  |  | 0.9613 |
| 1024 | 25 | 0 | 1 | +1.000000 | +1.000000 |
| 1024 | 25 | 1 | 325 | -1.269531 | -0.269531 |
| 1024 | 25 | 2 | 17550 | +0.267792 | -0.001740 |
| 1024 | 25 | 3 | 376740 | -0.022455 | -0.024195 |
| 1024 | 25 | 4 | 4292145 | +0.000999 | -0.023196 |
| 1024 | 25 | 5 | 30045015 | -0.000027 | -0.023223 |
| 1024 | 25 | 6 | 141120525 | +0.000001 | -0.023222 |
| 1024 | 25 | >=7 |  | -6.48e-09 | -0.023222 |
| 1024 | 25 | alpha |  |  | 0.9995 |

_Table 4. Paper: N=1024 partial sums +1, -0.269531, -0.001740, -0.024195, -0.023196, -0.023223, -0.023222; terms i>=7: -6.5e-9; alpha_3(N=16) = 0.9613, alpha_25(N=1024) = 0.9995._

[PASS] Table 4: partial sums end exactly at t_(k_opt)
| n | k_opt | sqrt(N)(t_k - cos(2k/sqrt N)) |
|---|---|---|
| 14 | 100 | -1.0020 |
| 16 | 201 | -1.0010 |
| 18 | 402 | -1.0005 |
| 20 | 804 | -1.0003 |
| 22 | 1608 | -1.0001 |

_Sec. 4.3. Paper: -1.0020 ... -1.0001_

[PASS] Sec. 4.3: scaled difference matches the paper to 4 decimals
[PASS] Sec. 5: a=3/20: s_1=12/5, s_2=59/25, alpha = 0.150, 0.864, 0.835 (k_opt=1)
| a | k_opt | k_approx | alpha(k_opt) % | alpha(k_approx) % | loss (pp) |
|---|---|---|---|---|---|
| 1/1000 | 24 | 24 | 99.96 | 99.96 | 0.00 |
| 1/100 | 7 | 7 | 99.53 | 99.53 | 0.00 |
| 1/26 | 3 | 4 | 96.47 | 95.83 | 0.64 |
| 1/20 | 3 | 3 | 99.99 | 99.99 | 0.00 |
| 3/44 | 2 | 3 | 93.88 | 92.44 | 1.44 |
| 1/10 | 2 | 2 | 99.86 | 99.86 | 0.00 |
| 3/20 | 1 | 2 | 86.40 | 83.54 | 2.86 |
| 1/5 | 1 | 1 | 96.80 | 96.80 | 0.00 |
| 1/4 | 1 | 1 | 100.00 | 100.00 | 0.00 |
| 1/2 | - | - | 50 | 50 | - |

_Table 6 (exact success probabilities)._

[PASS] Table 6: all entries match the paper; alpha_k = 1/2 for every k when a = 1/2
[PASS] Sec. 5: the approximation misses k_opt for 29 of the 1521 fractions p/q < 1/2 with q <= 100 -- found 29 of 1521
[PASS] (A.1): complex-power forms of t_k and s_k (rel. err < 1e-9) -- max 4.6e-15
[PASS] (A.2): series for arcsin sqrt(a) (err < 1e-12) -- max 0.0e+00
[PASS] (A.3): series form of k* equals pi/(4 arcsin sqrt a) - 1/2 (err < 1e-10) -- max 2.2e-16
[PASS] (A.2) at a=1: partial sums converge to pi/2 (gap ~ 1/sqrt(pi M) at M=1e5) -- gap 1.784e-03
(section 'paths' took 6.2s)

## Sections 4.1, 4.2, 5, 7.4 and 8.4: additional exact checks

[PASS] Theorem 4.1 (uniqueness): C_m(y) = 2T_m(1 + y/2) is monic with integer coefficients in y (m <= 60)
[PASS] Theorem 4.1 (uniqueness): T_m(1-2a) != 0 for every rational a in (0,1), a != 1/2 (den <= 60, m <= 60) -- []
| n | k_opt | x = 2k/sqrt N | max_i<=6 |ratio - 1| |
|---|---|---|---|
| 12 | 50 | 1.562500 | 9.55e-02 |
| 16 | 201 | 1.570312 | 2.84e-02 |
| 20 | 804 | 1.570312 | 7.38e-03 |
| 24 | 3216 | 1.570312 | 1.86e-03 |

_Sec. 4.2: C(k+i,2i)(4/N)^i / (x^(2i)/(2i)!) -> 1; x -> pi/2._

[PASS] Sec. 4.2: the relative deviation decreases with n and x -> pi/2
[PASS] Sec. 5 (tie): a = (2 - sqrt 2)/4: alpha_1 = alpha_2 exactly, Corollary 4.2 returns 1, (4.3) returns floor(pi/(2 theta)) = 2 with theta = pi/4
k_opt reaches 2^51 at n = 103 and exceeds 2^53 at n = 107.
[PASS] Theorem 7.1: k_opt < 2^51 for n <= 100 (4uk << 1 at k = k_opt) -- n51 = 103
[PASS] Sec. 8.4: k_opt exceeds 2^53 from n = 107 -- n53 = 107
(section 'extra' took 1.1s)

## Section 4: Table 5, expansion (4.5), random-a check

| n | k_G | k* | k_opt | t at k_G | -2^{-n/2} | 1-alpha at floor(k_G) | 1-alpha at ceil(k_G) |
|---|---|---|---|---|---|---|---|
| 10 | 25.132741 | 24.628649 | 25 | -0.03152 | -0.03125 | 0.00054 | 0.0073 |
| 12 | 50.265482 | 49.763437 | 50 | -0.01569 | -0.01563 | 5.5e-5 | 0.0015 |
| 14 | 100.53096 | 100.02994 | 100 | -0.007829 | -0.007813 | 2.2e-7 | 0.00023 |
| 16 | 201.06193 | 200.56142 | 201 | -0.00391 | -0.003906 | 1.2e-5 | 0.00013 |
| 18 | 402.12386 | 401.6236 | 402 | -0.001954 | -0.001953 | 2.2e-6 | 2.9e-5 |
| 20 | 804.24772 | 803.74759 | 804 | -0.0009768 | -0.0009766 | 2.4e-7 | 6.0e-6 |
| 22 | 1608.4954 | 1607.9954 | 1608 | -0.0004883 | -0.0004883 | 2.0e-11 | 9.6e-7 |

_Table 5. Paper (n=10): 25.133, 24.629, 25, -0.03152, -0.03125, 5.4e-4, 7.3e-3._

[PASS] Table 5: k_opt column (10,12,...,22) = 25,50,100,201,402,804,1608
| n | R * N^{3/2} |
|---|---|
| 4 | -0.038329 |
| 6 | -0.03738909 |
| 8 | -0.0371629 |
| 10 | -0.03710687 |
| 16 | -0.03708854 |
| 20 | -0.03708826 |
| 30 | -0.03708825 |
| 40 | -0.03708825 |

_R = k* - [(pi/4)sqrt N - 1/2 - pi/(24 sqrt N)];  limit -17pi/1440 = -0.0370882_

[PASS] (4.5): R N^{3/2} -> -17*pi/1440 and lies in (-0.0384,-0.0370) for tested n>=4
[PASS] Sec. 5: k_opt formula and 1-alpha<=a on 50000 random a in (0,1/2) -- violations=0
(section 'table5' took 19.1s)

## Section 6: arithmetic structure

[PASS] Cor. 6.2: v_2(t_k) = -(n-2)k, n=3..10, M in {1,3,5}, k<=30
[PASS] Thm 6.1 (s_k): v_2(s_k) = -(n-2)k on the same range
[PASS] Thm 6.1: v_q(t_k)=v_q(s_k)=-mk for a in {3/37,5/13,1/3,7/41,2/15}, all prime q | den(4a)
[PASS] Thm 6.3: t_k(a)=0 only for a=1/4, and then exactly for k = 1 (mod 3) (1085 reduced rationals, den<60, k<=60) -- violations=[]
[PASS] Rem. 6.4: (n-2)k_opt = 200, 14472, 720580 for n = 10, 20, 30 -- [200, 14472, 720580]
(section 'arith' took 2.1s)

## Section 7.2 / Table 7: exact arithmetic, route (i) vs route (ii)

| k | route (i) s | route (ii) s | ratio | ratio/k |
|---|---|---|---|---|
| 100 | 1.02e-01 | 2.49e-03 | 41 | 0.41 |
| 200 | 7.95e-01 | 1.03e-02 | 77 | 0.39 |
| 400 | 8.05e+00 | 4.83e-02 | 167 | 0.42 |
| 800 | 4.95e+01 | 1.88e-01 | 263 | 0.33 |

_Table 7 (machine dependent)._

[PASS] Table 7: routes (i) and (ii) give identical exact sequences
(section 'table7' took 180.5s)

## Section 7.3-7.4 / Table 8: float64 error, Theorem 7.1, probabilistic model

[PASS] Table 8: 70-digit reference matches closed form at k=K (|diff|<1e-40)
| n | K=k_opt | three-term (2.5) | paper | difference (7.1) | paper | closed form (4.1) | rotation (5.1) | paper |
|---|---|---|---|---|---|---|---|---|
| 10 | 25 | 2.62e-15 | 2.6e-15 | 1.05e-16 | 1.1e-16 | 1.11e-16 | 1.99e-16 | 2.0e-16 |
| 16 | 201 | 3.41e-14 | 3.4e-14 | 9.65e-16 | 9.7e-16 | 2.40e-16 | 4.84e-16 | 4.8e-16 |
| 20 | 804 | 2.29e-13 | 2.3e-13 | 4.00e-16 | 4.0e-16 | 1.66e-16 | 1.20e-15 | 1.2e-15 |
| 24 | 3216 | 3.23e-12 | 3.2e-12 | 1.47e-15 | 1.5e-15 | 1.78e-16 | 1.94e-15 | 1.9e-15 |
| 30 | 25735 | 2.25e-10 | 2.3e-10 | 4.56e-15 | 4.6e-15 | 2.36e-16 | 1.00e-14 | 1.0e-14 |
| 36 | 205887 | 1.50e-09 | 1.5e-09 | 1.63e-14 | 1.6e-14 | 2.53e-16 | 1.74e-14 | 1.7e-14 |
| 40 | 823549 | 3.92e-08 | 3.9e-08 | 2.09e-14 | 2.1e-14 | 2.65e-16 | 7.91e-14 | 7.9e-14 |

_Max float64 error over k=0..K (K=k_opt, first row of Table 8). Reference: 70-digit mpmath recurrence._

| n | bound 4uk (7.1) | bound/measured | bound 3 sec csc uk (2.5) | bound/measured | measured gap 3-term/diff | sqrt(N) | measured/RW-model |
|---|---|---|---|---|---|---|---|
| 10 | 1.11e-14 | x106 | 1.33e-13 | x51 | 24.9 | 32 | 0.72 |
| 16 | 8.93e-14 | x92 | 8.57e-12 | x251 | 35.3 | 256 | 0.41 |
| 20 | 3.57e-13 | x893 | 1.37e-10 | x600 | 572 | 1.02e+03 | 0.35 |
| 24 | 1.43e-12 | x973 | 2.19e-09 | x680 | 2.2e+03 | 4.1e+03 | 0.61 |
| 30 | 1.14e-11 | x2507 | 1.40e-07 | x624 | 4.94e+04 | 3.28e+04 | 1.89 |
| 36 | 9.14e-11 | x5612 | 8.99e-06 | x6008 | 9.18e+04 | 2.62e+05 | 0.55 |
| 40 | 3.66e-10 | x17516 | 1.44e-04 | x3667 | 1.88e+06 | 1.05e+06 | 1.82 |

_u=2^-53. RW-model: (u/sqrt3) sqrt(K/2)/sin(theta) (independent rounding errors)._

[PASS] Theorem 7.1: measured errors <= bounds 4uk and 3 sec(th/2) csc(th) uk at every tested n
Empirical exponents of max error versus K (least squares over n in table): three-term 1.60, difference 0.50, closed form: max over n = 2.65e-16.
| n | K=k_opt | recursion (2.2) | paper | 2-amplitude emulation | paper | three-term (2.5) |
|---|---|---|---|---|---|---|
| 10 | 25 | 2.16e-16 | 2.2e-16 | 2.08e-16 | 2.1e-16 | 2.62e-15 |
| 16 | 201 | 7.53e-16 | 7.5e-16 | 1.07e-15 | 1.1e-15 | 3.41e-14 |
| 20 | 804 | 4.27e-16 | 4.3e-16 | 1.98e-15 | 2.0e-15 | 2.29e-13 |
| 24 | 3216 | 1.58e-15 | 1.6e-15 | 3.25e-15 | 3.2e-15 | 3.23e-12 |
| 30 | 25735 | 4.79e-15 | 4.8e-15 | 7.27e-15 | 7.3e-15 | 2.25e-10 |
| 36 | 205887 | 1.47e-14 | 1.5e-14 | 2.69e-14 | 2.7e-14 | 1.50e-09 |
| 40 | 823549 | 6.13e-14 | 6.1e-14 | 2.20e-13 | 2.2e-13 | 3.92e-08 |

_Table 8, last two rows: max float64 error over k=0..K of the circuit recursion (2.2) of Lemma 2.1 and of a direct emulation (oracle sign flip, inversion about the mean) on normalized amplitudes, scaled by sqrt(N); same 70-digit reference._

[PASS] Sec. 7.3: recursion (2.2) and 2-amplitude emulation stay within 1e-12 and are at least 10x more accurate than (2.5) for n >= 20
| n | K=k_opt | (2.5) and (7.1) identical integers | max error |
|---|---|---|---|
| 10 | 25 | yes | 8.03e-08 |
| 12 | 50 | yes | 4.51e-07 |
| 14 | 100 | yes | 1.82e-06 |
| 16 | 201 | yes | 7.27e-06 |
| 18 | 402 | yes | 3.07e-05 |
| 20 | 804 | yes | 1.24e-04 |

_Section 7.1: fixed point with 30 fractional bits and truncating shifts._

[PASS] Sec. 7.1: in single-word fixed point, (2.5) and (7.1) produce identical integers (n=10..20)
[PASS] Closed form (4.1) float64 error <= 4e-16 for all tested n
[PASS] Remark (not used in the paper): if the product (4/N) t_k were rounded, the coefficient of Theorem 7.1 would gain a term (4/N) sec^2: 16/3 at N=4, <4 from N=7, monotone -> 2 (N = 2^2..2^79)
[PASS] Thm 7.1 (exact product by 4/N): coefficient 2 sec tan + 2 sec^2 = 2/(1-N^-1/2) = 4 at N=4, monotone -> 2, hence <= 4uk for every N>=4
(section 'table8' took 91.8s)

## Section 7.3 / Table 9: float64 timings (machine dependent)

| k | three-term (s) | difference (s) | trigonometric (s) | trig / three-term |
|---|---|---|---|---|
| 10 | 1.83e-06 | 2.01e-06 | 3.02e-06 | 1.65 |
| 100 | 1.35e-05 | 1.70e-05 | 1.96e-05 | 1.45 |
| 1000 | 1.54e-04 | 1.83e-04 | 2.45e-04 | 1.59 |
| 10000 | 1.53e-03 | 1.09e-03 | 1.39e-03 | 0.91 |
| 100000 | 9.27e-03 | 1.06e-02 | 1.45e-02 | 1.56 |

_CPython interpreter overhead dominates; do not extrapolate to compiled code._

(section 'table9' took 0.9s)

## Section 8.2-8.3: Algorithms A and B

[PASS] Algorithms A and B agree for every n = 3..30 -- 4.8s
[PASS] Algorithm A (D z_k + z_(k+1) <= 0) == previous sign-change formulation for every n = 3..30
[PASS] Algorithms A and B agree for 300 random rationals a=p/q in (0,1/2), q<=5000 (seed 12346) -- mismatches=0
| n | time A (s) |
|---|---|
| 20 | 0.0031 |
| 24 | 0.032 |
| 28 | 0.556 |
| 30 | 2.48 |
| 32 | 13.5 |
| 34 | 56.9 |

_Sec. 8.2 (machine dependent)._

| n | time B (s) | digits of k_opt |
|---|---|---|
| 64 | 0.000263 | 10 |
| 128 | 0.000341 | 20 |
| 256 | 0.000202 | 39 |
| 512 | 0.000323 | 77 |
| 1024 | 0.000705 | 155 |
| 2048 | 0.00162 | 309 |
| 4096 | 0.00445 | 617 |

_Sec. 8.3 (machine dependent); n=4096 gives a 617-digit k_opt._

[PASS] n=4096: k_opt has 617 digits
[PASS] n=4096: Algorithm B == mpmath (independent, prec n+200)
[PASS] n=4096: Algorithm B == python-flint/Arb (independent)
(section 'algo' took 110.1s)

## Section 8.4 / Table 10: certified comparison of formulas for k_opt

| Formula | Evaluation | Wrong for | First failure n |
|---|---|---|---|
| floor(pi/(4 asin 2^(-n/2)))  (exact k_opt) | float64 | 1891 of 1998 | 110 |
| floor((pi/4) sqrt N) | float64 | 1891 of 1998 | 110 |
| floor((pi/4) sqrt N) | certified (interval) | 0 of 1998 | - |
| round((pi/4) sqrt N) | certified (interval) | 1009 of 1998 | 7 |

_Single-target search, 3 <= n <= 2000. k_opt certified with Arb (python-flint) for 1998 values of n; cross-checked with Algorithm B and mpmath. float64 code: pi/(4*asin(2.0**(-n/2))) and pi/4*2.0**(n/2)._

[PASS] certified k_opt == mpmath (prec n+200) for every n in range -- mismatches=0
[PASS] Arb certifies k_opt for every n in range (1998 of 1998) -- undecided=0
[PASS] Algorithm B == Arb for 1998 values of n (independent cross-check) -- mismatches=0
[PASS] floor((pi/4)sqrt N) == k_opt for every n in range (certified) -- []
Smallest margin frac(k_G)/(pi/(24 sqrt N)) over the range: 4.327 at n=4 (an exception would need a value < 1).
Sum of exception thresholds pi/(24 sqrt N) over n > 2000 (first 400 terms): 2.95e-302.
[PASS] Table 10: float64 wrong for exactly 1891 values, first n=110, and for every n>=110 (both formulas)
[PASS] Table 10: round((pi/4) sqrt N) wrong for exactly 1009 values, first n=7 -- 1009, first 7
[PASS] Table 10: float64 correct for all 3<=n<=109
k_opt first exceeds 2^53 at n = 107; float64 was still correct for n<110 when this held (n = 107..109 correct by chance, no a-priori guarantee).
Note: math.sqrt(2**n) raises OverflowError for n >= 1024; the float64 code above uses 2.0**(n/2), valid up to n = 2046.
(section 'table10' took 3.3s)

## Section 8.4: exceptions to floor((pi/4)sqrt N) via the binary digits of pi and pi*sqrt(2)

Even n: k_G = pi*2^m, m=n/2-2; odd n: k_G = pi*sqrt(2)*2^m, m=(n-5)/2. Up to the O(N^{-3/2}) remainder of (4.5), an exception (k_opt != floor(k_G)) occurs iff 2^m frac(pi 2^m) < pi/96 (even) or 2^m frac(pi sqrt2 2^m) < pi/(96 sqrt2) (odd), i.e. iff the binary expansion has a run of ~m+5 zeros starting at bit m+1.
| family | n verified | min y_m/threshold | attained at n |
|---|---|---|---|
| even n (pi) | 5 .. 399922 | 17.31 | 6 |
| odd n (pi*sqrt2) | 5 .. 399923 | 19.14 | 5 |

_400000 bits scanned (mpmath, 200 guard bits). Ratio > 1 means no exception._

[PASS] No exception for the scanned n (min ratio y/threshold > 8)
[PASS] Bit-scan ratios agree with direct multiprecision evaluation for n=5..30
(section 'digits' took 2.2s)

## Figure 1

fig1_grover_ideal.png written.
(section 'fig1' took 0.5s)

## Figures 2-3

fig2.png written.
fig3.png written.
(section 'fig' took 0.8s)

Total wall time: 418.7s

## Summary of exact / certified checks

59 passed, 0 failed, 59 total.