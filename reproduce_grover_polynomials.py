#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
reproduce_grover_polynomials.py
================================

Reproduces the computational results of the manuscript

    "Parametric polynomials for Grover's algorithm: arithmetic structure
     and numerical stability"

Tables 2-10, Figures 1-3 and the numerical checks quoted in the text:

  identities   Sec. 2-3   Lemma 2.1 vs exact state-vector simulation, (2.5),
                          (2.6), quadratic invariant, Tables 2, 3
  paths        Sec. 2.4, 4.1-4.3, 5, App. A: Theorem 2.5 (path
                          expansion, counts C(k+i,2i), bijection), Corollary 4.2,
                          Table 4, scaled difference of Sec. 4.3, example a = 3/20,
                          Table 6, (A.1)-(A.3); needs no mpmath
  table5       Sec. 4     Table 5, remainder of expansion (4.5), random-a check
  arith        Sec. 6     Thm 6.1, Cor. 6.2, Thm 6.3, Rem. 6.4
  table7       Sec. 7.2   exact arithmetic, route (i) vs (ii)
  table8       Sec. 7.3   float64 errors (three-term, difference, closed form, rotation,
                          circuit recursion (2.2), two-amplitude emulation of the circuit),
                          fixed-point identity of (2.5) and (7.1) (Sec. 7.1),
                          Theorem 7.1 bounds, probabilistic model, Figure 3
  table9       Sec. 7.3   float64 timings
  algo         Sec. 8     Algorithm A (integer form of Corollary 4.2) / B, cross-validation, timings
  table10      Sec. 8.4   certified comparison of formulas for k_opt (k_opt certified with
                          Arb ball arithmetic, cross-checked with Algorithm B and mpmath)
  digits       Sec. 8.4   exceptions to floor((pi/4)sqrt N) via binary digits of
                          pi and pi*sqrt(2)  (finite verification)
  extra        Sec. 4.1, 4.2, 5, 7.4, 8.4: proof of uniqueness in Theorem 4.1 (C_m(y) = 2T_m(1+y/2)
                          monic with integer coefficients, T_m(1-2a) != 0 for rational a != 1/2), limit
                          x^(2i)/(2i)! of Sec. 4.2, tie at a = (2-sqrt2)/4 of Sec. 5 (exact in Q(sqrt2)),
                          k_opt < 2^51 for n <= 100 (Theorem 7.1), k_opt > 2^53 from n = 107 (Sec. 8.4);
                          needs no mpmath
  fig1         Fig. 1     circuit diagram of Grover's algorithm (needs matplotlib only)
  fig          Fig. 2-3

Usage
-----
    python reproduce_grover_polynomials.py --mode quick          # about half a minute
    python reproduce_grover_polynomials.py --mode full           # about 7 minutes
    python reproduce_grover_polynomials.py --only table8,table10  # subset
    python reproduce_grover_polynomials.py --out results --seed 12345

Outputs (in --out): report.md, results.json, one CSV per table, environment.json,
fig1_grover_ideal.png, fig2.png, fig3.png (if matplotlib is installed).  Exit status is non-zero if any
exact/certified check fails.  Timings are machine dependent and are only
reported, never asserted.

In a notebook (Colab / Jupyter) paste the whole file into one cell and set MODE, ONLY,
OUT and SEED below; missing packages are installed automatically and the output folder
is also written as a zip archive.

Requirements: Python >= 3.9, mpmath (if mpmath is missing, the sections that
need it are reported as SKIPPED and the exit status is 2).  Optional: matplotlib, python-flint (Arb
ball arithmetic: the certifier of k_opt in Table 10; without it Table 10 falls back to Algorithm B).
"""
# ============================================================================ #
#  SETTINGS FOR USE IN A NOTEBOOK CELL (Colab / Jupyter)                        #
#  When the file is pasted into a cell there is no command line: the values     #
#  below are used instead.  They are ignored when the script is run from a      #
#  terminal.                                                                    #
# ============================================================================ #
MODE = "full"         # "quick" or "full"
ONLY = ""             # "" = all sections; or e.g. "table8,table10"
OUT = "results"       # output folder (report.md, results.json, CSV files, figures)
SEED = 12345          # random seed

import subprocess as _sp
import sys as _sys
IN_NOTEBOOK = "ipykernel" in _sys.modules
if IN_NOTEBOOK:       # install missing packages (mpmath is required; the others are optional)
    for _pkg, _mod in (("mpmath", "mpmath"), ("python-flint", "flint"), ("matplotlib", "matplotlib")):
        try:
            __import__(_mod)
        except ImportError:
            try:
                _sp.check_call([_sys.executable, "-m", "pip", "install", "-q", _pkg])
            except Exception as _e:
                print(f"WARNING: could not install {_pkg}: {_e}")

import argparse
import bisect
import csv
import hashlib
import json
import math
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from fractions import Fraction
from math import comb, isqrt

try:
    import mpmath as mp
except Exception:  # sections that need it are reported as SKIPPED
    mp = None

try:
    import flint  # python-flint (Arb) -- optional
except Exception:  # pragma: no cover
    flint = None
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except Exception:  # pragma: no cover
    plt = None

U53 = 2.0 ** -53          # unit roundoff of IEEE-754 binary64

# --------------------------------------------------------------------------- #
#  Reporting utilities                                                        #
# --------------------------------------------------------------------------- #


class Report:
    def __init__(self, outdir):
        self.out = outdir
        os.makedirs(outdir, exist_ok=True)
        self.md, self.data, self.checks = [], {}, []

    def _p(self, s=""):
        print(s, flush=True)
        self.md.append(s)

    def h(self, title):
        self._p("\n## " + title + "\n")

    def text(self, s):
        self._p(s)

    def table(self, name, header, rows, note=None):
        self.data[name] = {"header": header, "rows": rows}
        self._p("| " + " | ".join(str(h) for h in header) + " |")
        self._p("|" + "|".join("---" for _ in header) + "|")
        for r in rows:
            self._p("| " + " | ".join(str(x) for x in r) + " |")
        if note:
            self._p("\n_" + note + "_")
        self._p()
        with open(os.path.join(self.out, name + ".csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)

    def check(self, name, ok, detail=""):
        self.checks.append((name, bool(ok), detail))
        self._p(("[PASS] " if ok else "[FAIL] ") + name + (" -- " + detail if detail else ""))

    def finish(self, env):
        npass = sum(1 for _, ok, _ in self.checks if ok)
        self._p("\n## Summary of exact / certified checks\n")
        self._p(f"{npass} passed, {len(self.checks) - npass} failed, {len(self.checks)} total.")
        for n, ok, d in self.checks:
            if not ok:
                self._p(f"  FAILED: {n} {d}")
        with open(os.path.join(self.out, "report.md"), "w") as f:
            f.write("\n".join(self.md))
        with open(os.path.join(self.out, "results.json"), "w") as f:
            json.dump({"tables": self.data,
                       "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in self.checks]},
                      f, indent=1, default=str)
        with open(os.path.join(self.out, "environment.json"), "w") as f:
            json.dump(env, f, indent=1)
        return len(self.checks) - npass


def sci(x, d=2):
    return f"{x:.{d}e}"


def median_time(fn, repeats):
    ts = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts)


def environment(args):
    def git():
        try:
            return subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL,
                                           cwd=os.path.dirname(os.path.abspath(__file__))).decode().strip()
        except Exception:
            return None
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
    except Exception:                      # __file__ does not exist in a notebook cell
        sha = "not available (run from a notebook cell)"
    return {"python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
            "mpmath": (mp.__version__ if mp else "MISSING"), "mpmath_backend": (mp.libmp.BACKEND if mp else None),
            "python_flint": getattr(flint, "__version__", None),
            "matplotlib": getattr(matplotlib, "__version__", None) if plt else None,
            "git_commit": git(), "script_sha256": sha, "argv": sys.argv, "mode": args.mode,
            "seed": args.seed, "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


# --------------------------------------------------------------------------- #
#  Core mathematics (exact)                                                   #
# --------------------------------------------------------------------------- #


def ts_exact(a, K):
    """Lemma 2.1 (2.2) with 1/N -> a, exact rationals; returns lists t_0..t_K, s_0..s_K."""
    a = Fraction(a)
    t, s = [Fraction(1)], [Fraction(1)]
    for _ in range(K):
        tn = t[-1] - 2 * a * (t[-1] + s[-1])
        sn = s[-1] + t[-1] + tn
        t.append(tn)
        s.append(sn)
    return t, s


def statevector_exact(N, w, K):
    """Exact simulation of G = Ua Uf on N amplitudes (stored as amplitude*sqrt(N))."""
    amp = [Fraction(1)] * N
    out = []
    for _ in range(K + 1):
        nont = {amp[i] for i in range(N) if i != w}
        assert len(nont) == 1, "non-target amplitudes differ"
        out.append((nont.pop(), amp[w]))
        amp = [-x if i == w else x for i, x in enumerate(amp)]
        mean = sum(amp) / N
        amp = [2 * mean - x for x in amp]
    return out


def vq(fr, q):
    p, d = fr.numerator, fr.denominator
    v = 0
    while p % q == 0:
        p //= q
        v += 1
    while d % q == 0:
        d //= q
        v -= 1
    return v


def prime_factors(n):
    f, p = set(), 2
    while p * p <= n:
        while n % p == 0:
            f.add(p)
            n //= p
        p += 1
    if n > 1:
        f.add(n)
    return f


# --------------------------------------------------------------------------- #
#  Algorithm A (exact, transcendental-free) and Algorithm B (interval)        #
# --------------------------------------------------------------------------- #


def algorithm_A(n):
    """Sec. 8.2, single target N=2^n: integer recurrence (8.1) for z_k = D^k t_k, D = 2^(n-2);
    returns the first k >= 1 with D z_k + z_(k+1) <= 0, i.e. t_k + t_(k+1) <= 0
    (Corollary 4.2 in exact integer arithmetic)."""
    D = 1 << (n - 2)
    z, z_next = D - 1, ((D - 1) << (n - 1)) - (D - 1) - (1 << (2 * n - 4))   # z_1, z_2
    k = 1
    while D * z + z_next > 0:
        z, z_next = z_next, (z_next << (n - 1)) - z_next - (z << (2 * n - 4))
        k += 1
    return k


def algorithm_A_rational(a):
    """Same algorithm on rationals a in (0,1/2): first k >= 1 with t_k + t_(k+1) <= 0,
    t_k by the three-term recurrence (2.5)."""
    a = Fraction(a)
    t, t_next = 1 - 4 * a, (2 - 4 * a) * (1 - 4 * a) - 1                     # t_1, t_2
    k = 1
    while t + t_next > 0:
        t, t_next = t_next, (2 - 4 * a) * t_next - t
        k += 1
    return k


def algorithm_A_signchange(n):
    """Previous formulation of Algorithm A (first sign change of z_k, then the nearer of the
    two integers); kept only to check that it agrees with the formulation of Sec. 8.2."""
    D = 1 << (n - 2)
    u_prev, u = 1, D - 1
    j = 0
    while u > 0:
        u_prev, u = u, (u << (n - 1)) - u - (u_prev << (2 * n - 4))
        j += 1
    return j + 1 if abs(u) < D * u_prev else j


_PI_CACHE = {}


def _atan_inv_enclosure(m, W):
    """Rigorous enclosure of atan(1/m)*2^W as integers (lo, hi)."""
    lo = hi = 0
    j, m2, pw = 0, m * m, m                   # pw = m^(2j+1)
    one = 1 << W
    while True:
        f = one // ((2 * j + 1) * pw)         # true term T_j in [f, f+1)
        if f == 0:                            # alternating decreasing tail: |tail| < 1
            lo -= 1
            hi += 1
            return lo, hi
        if j % 2 == 0:
            lo += f
            hi += f + 1
        else:
            lo -= f + 1
            hi -= f
        j += 1
        pw *= m2


def pi_enclosure(P):
    """Rational enclosure [pl, ph] of pi via Machin, with P+20 fixed-point bits."""
    if P not in _PI_CACHE:
        W = P + 20
        l5, h5 = _atan_inv_enclosure(5, W)
        l239, h239 = _atan_inv_enclosure(239, W)
        pl = 16 * l5 - 4 * h239
        ph = 16 * h5 - 4 * l239
        _PI_CACHE[P] = (Fraction(pl, 1 << W), Fraction(ph, 1 << W))
    return _PI_CACHE[P]


def sqrt_enclosure(a, P):
    """sqrt(a) in [s, s+1]*2^-P with s = isqrt(floor(a*2^(2P)))."""
    f = (a.numerator << (2 * P)) // a.denominator
    s = isqrt(f)
    return Fraction(s, 1 << P), Fraction(s + 1, 1 << P)


def asin_enclosure(xl, xh, P):
    """Enclosure of [asin(xl), asin(xh)] by the series with positive decreasing
    coefficients c_j = C(2j,j)/(4^j (2j+1)) and tail c_{J+1} x^(2J+3)/(1-x^2)."""
    def c(j):
        return Fraction(comb(2 * j, j), 4 ** j * (2 * j + 1))
    eps = xh * Fraction(1, 1 << P)
    J = 0
    while c(J + 1) * xh ** (2 * J + 3) / (1 - xh * xh) > eps:
        J += 1
    def partial(x):
        return sum(c(j) * x ** (2 * j + 1) for j in range(J + 1))
    lo = partial(xl)
    hi = partial(xh) + c(J + 1) * xh ** (2 * J + 3) / (1 - xh * xh)
    return lo, hi


def algorithm_B(a, P0=None):
    """Sec. 8.3: certified k_opt = floor(pi/(4 asin sqrt a)) for rational a in (0,1/2)."""
    a = Fraction(a)
    assert 0 < a < Fraction(1, 2)
    P = P0 or 64 * ((64 + a.denominator.bit_length() + 63) // 64)
    while True:
        xl, xh = sqrt_enclosure(a, P)
        if xl > 0:
            Al, Ah = asin_enclosure(xl, xh, P)
            pl, ph = pi_enclosure(P)
            f_lo = math.floor(pl / (4 * Ah))
            f_hi = math.floor(ph / (4 * Al))
            if f_lo == f_hi:
                return f_lo
        P *= 2


def certified_kG(n):
    """Certified floor and round of (pi/4)*sqrt(2^n) (interval arithmetic)."""
    P = 64 * ((64 + n + 63) // 64)
    while True:
        s = isqrt(1 << (n + 2 * P))
        rl, rh = Fraction(s, 1 << P), Fraction(s + 1, 1 << P)
        pl, ph = pi_enclosure(P)
        lo, hi = pl * rl / 4, ph * rh / 4
        half = Fraction(1, 2)
        f1, f2 = math.floor(lo), math.floor(hi)
        r1, r2 = math.floor(lo + half), math.floor(hi + half)
        if f1 == f2 and r1 == r2:
            return f1, r1
        P *= 2


def mp_kopt(n):
    """Independent check with mpmath (not rigorous): floor(pi/(4 asin 2^(-n/2)))."""
    with mp.workdps(int((n + 200) * 0.30103) + 10):
        x = mp.mpf(2) ** (-mp.mpf(n) / 2)
        return int(mp.floor(mp.pi / (4 * mp.asin(x))))


def flint_kopt(n):
    """Third implementation: Arb ball arithmetic (python-flint). None if unavailable/undecided."""
    if flint is None:
        return None
    old = flint.ctx.prec
    try:
        flint.ctx.prec = n + 256
        x = flint.arb(2) ** (flint.arb(-n) / 2)
        k = flint.arb.pi() / (4 * x.asin())
        fl = k.floor()
        v = fl.unique_fmpz()
        return None if v is None else int(v)
    finally:
        flint.ctx.prec = old


# --------------------------------------------------------------------------- #
#  Sections                                                                   #
# --------------------------------------------------------------------------- #


def sec_identities(R, cfg):
    R.h("Sections 2-3: exact identities (rational arithmetic)")
    # Lemma 2.1 vs full state-vector simulation
    N = 16
    sv = statevector_exact(N, 5, 10)
    t, s = ts_exact(Fraction(1, N), 10)
    R.check("Lemma 2.1 == exact state-vector simulation (N=16, k<=10)",
            all(sv[k] == (t[k], s[k]) for k in range(11)))
    # closed forms, three-term recurrence, invariants
    K = cfg["K_ident"]
    alist = [Fraction(1, 8), Fraction(1, 16), Fraction(1, 1024), Fraction(3, 37),
             Fraction(5, 13), Fraction(1, 3), Fraction(2, 7)]
    ok = {"binomial(2.6)": True, "three-term(2.5)": True, "invariant(2.3 Q_k=4a)": True,
          "normalisation": True, "alpha=1-(1-a)t^2": True}
    for a in alist:
        t, s = ts_exact(a, K)
        y, c = -4 * a, 1 - 2 * a
        for k in range(K + 1):
            if t[k] != sum(comb(k + i, 2 * i) * y ** i for i in range(k + 1)):
                ok["binomial(2.6)"] = False
            if s[k] != sum(Fraction(2 * k + 1, 2 * i + 1) * comb(k + i, 2 * i) * y ** i
                           for i in range(k + 1)):
                ok["binomial(2.6)"] = False
            if k >= 2 and (t[k] != 2 * c * t[k - 1] - t[k - 2] or s[k] != 2 * c * s[k - 1] - s[k - 2]):
                ok["three-term(2.5)"] = False
            if k >= 1 and t[k] ** 2 - 2 * c * t[k] * t[k - 1] + t[k - 1] ** 2 != 4 * a:
                ok["invariant(2.3 Q_k=4a)"] = False
            if (1 - a) * t[k] ** 2 + a * s[k] ** 2 != 1:
                ok["normalisation"] = False
            if a * s[k] ** 2 != 1 - (1 - a) * t[k] ** 2:
                ok["alpha=1-(1-a)t^2"] = False
    for nme, v in ok.items():
        R.check(f"{nme}, k<={K}, {len(alist)} rational values of a", v)

    # Table 2 (N = 8): five equivalent forms
    a = Fraction(1, 8)
    c = 1 - 2 * a
    t, _ = ts_exact(a, 6)
    U = [Fraction(1), 2 * c]
    for _ in range(8):
        U.append(2 * c * U[-1] - U[-2])
    V = [Fraction(1), 2 * c - 1]
    for _ in range(8):
        V.append(2 * c * V[-1] - V[-2])

    def det_M(k):
        d = [2 * c] * k
        d[-1] = 2 * c - 1
        Dp, D = Fraction(1), d[0]
        for i in range(1, k):
            Dp, D = D, d[i] * D - Dp
        return D
    rows, ok2 = [], True
    for k in range(1, 7):
        y = -4 * a
        bk = sum(comb(k + r, k - r) * y ** r for r in range(k + 1))
        forms = [t[k], bk, V[k], U[k] - U[k - 1], det_M(k)]
        ok2 &= len(set(forms)) == 1
        rows.append([k] + [str(x) for x in forms])
    R.table("table2", ["k", "t_k (2.5)", "b_k(y)", "V_k(c)", "U_k-U_{k-1}", "det M_k"], rows,
            "Table 2: N=8; all five columns must coincide exactly.")
    R.check("Table 2: five forms agree exactly (k=1..6)", ok2)

    # Table 3 (N = 8)
    t, s = ts_exact(Fraction(1, 8), 6)
    beta = [float(s[k]) / math.sqrt(8) for k in range(7)]
    alpha = [float(s[k] ** 2 / 8) for k in range(7)]
    R.table("table3", ["k"] + list(range(7)),
            [["beta_k"] + [f"{b:.5f}" for b in beta], ["alpha_k"] + [f"{x:.4f}" for x in alpha]],
            "Table 3: N=8. Paper: alpha = 0.1250 0.7813 0.9453 0.3301 0.0122 0.5480 0.9998")
    paper_alpha = [0.1250, 0.7813, 0.9453, 0.3301, 0.0122, 0.5480, 0.9998]
    R.check("Table 3 alpha_k match paper to 4 decimals (alpha_1 = 0.78125 exactly; paper rounds half-up)",
            all(abs(x - y) <= 5.1e-5 for x, y in zip(alpha, paper_alpha)))


def sec_table5(R, cfg):
    R.h("Section 4: Table 5, expansion (4.5), random-a check")
    rows = []
    with mp.workdps(50):
        for n in (10, 12, 14, 16, 18, 20, 22):
            x = mp.mpf(2) ** (-mp.mpf(n) / 2)
            th = 2 * mp.asin(x)
            kG = mp.pi / 4 * mp.mpf(2) ** (mp.mpf(n) / 2)
            ks = mp.pi / (2 * th) - mp.mpf(1) / 2
            kopt = int(mp.floor(ks + mp.mpf(1) / 2))

            def tk(k):
                return mp.cos((k + mp.mpf(1) / 2) * th) / mp.cos(th / 2)
            a = x * x
            rows.append([n, mp.nstr(kG, 8), mp.nstr(ks, 8), kopt, mp.nstr(tk(kG), 4),
                         mp.nstr(-x, 4), mp.nstr((1 - a) * tk(mp.floor(kG)) ** 2, 2),
                         mp.nstr((1 - a) * tk(mp.ceil(kG)) ** 2, 2)])
    R.table("table5", ["n", "k_G", "k*", "k_opt", "t at k_G", "-2^{-n/2}", "1-alpha at floor(k_G)",
                       "1-alpha at ceil(k_G)"], rows,
            "Table 5. Paper (n=10): 25.133, 24.629, 25, -0.03152, -0.03125, 5.4e-4, 7.3e-3.")
    R.check("Table 5: k_opt column (10,12,...,22) = 25,50,100,201,402,804,1608",
            [r[3] for r in rows] == [25, 50, 100, 201, 402, 804, 1608])

    # remainder of (4.5)
    rows = []
    vals = {}
    with mp.workdps(60):
        for n in (4, 6, 8, 10, 16, 20, 30, 40):
            x = mp.mpf(2) ** (-mp.mpf(n) / 2)
            ks = mp.pi / (4 * mp.asin(x)) - mp.mpf(1) / 2
            Rn = ks - (mp.pi / (4 * x) - mp.mpf(1) / 2 - mp.pi * x / 24)
            vals[n] = Rn / x ** 3
            rows.append([n, mp.nstr(vals[n], 7)])
        lim = -17 * mp.pi / 1440
    R.table("remainder45", ["n", "R * N^{3/2}"], rows,
            f"R = k* - [(pi/4)sqrt N - 1/2 - pi/(24 sqrt N)];  limit -17pi/1440 = {float(lim):.7f}")
    R.check("(4.5): R N^{3/2} -> -17*pi/1440 and lies in (-0.0384,-0.0370) for tested n>=4",
            all(-0.0384 < float(v) < -0.0370 for v in vals.values()) and abs(float(vals[40] - lim)) < 1e-6)

    # random-a check (Sec. 5)
    rnd = random.Random(cfg["seed"])
    cnt, bad = cfg["n_random_a"], 0
    with mp.workdps(40):
        for _ in range(cnt):
            a = mp.mpf(max(rnd.random() * 0.5, 1e-6))
            ks = mp.pi / (4 * mp.asin(mp.sqrt(a))) - mp.mpf(1) / 2
            kopt = int(mp.floor(ks + mp.mpf(1) / 2))
            kmax = int(2 * ks + mp.mpf(1) / 2)
            t, s = mp.mpf(1), mp.mpf(1)
            al = []
            for _k in range(kmax + 2):
                al.append(a * s * s)
                tn = t - 2 * a * (t + s)
                s = s + t + tn
                t = tn
            first = al[:kmax + 1]
            if first.index(max(first)) != kopt or (1 - first[kopt]) > a:
                bad += 1
    R.check(f"Sec. 5: k_opt formula and 1-alpha<=a on {cnt} random a in (0,1/2)", bad == 0, f"violations={bad}")


def sec_arith(R, cfg):
    R.h("Section 6: arithmetic structure")
    ok, ok_s = True, True
    for n in range(3, 11):
        for M in (1, 3, 5):
            if M >= 2 ** (n - 1):
                continue
            a = Fraction(M, 2 ** n)
            t, s = ts_exact(a, 30)
            for k in range(1, 31):
                ok &= vq(t[k], 2) == -(n - 2) * k
                ok_s &= vq(s[k], 2) == -(n - 2) * k
    R.check("Cor. 6.2: v_2(t_k) = -(n-2)k, n=3..10, M in {1,3,5}, k<=30", ok)
    R.check("Thm 6.1 (s_k): v_2(s_k) = -(n-2)k on the same range", ok_s)
    ok = True
    for a in (Fraction(3, 37), Fraction(5, 13), Fraction(1, 3), Fraction(7, 41), Fraction(2, 15)):
        t, s = ts_exact(a, 30)
        f4a = 4 * a
        for q in prime_factors(f4a.denominator):
            m = -vq(f4a, q)
            for k in range(1, 31):
                ok &= vq(t[k], q) == -m * k and vq(s[k], q) == -m * k
    R.check("Thm 6.1: v_q(t_k)=v_q(s_k)=-mk for a in {3/37,5/13,1/3,7/41,2/15}, all prime q | den(4a)", ok)
    # Theorem 6.3 (Diao)
    qmax, kmax = cfg["diao_q"], cfg["diao_k"]
    count, viol = 0, []
    for q in range(2, qmax):
        for p in range(1, q):
            if math.gcd(p, q) != 1:
                continue
            count += 1
            a = Fraction(p, q)
            t, _ = ts_exact(a, kmax)
            for k in range(kmax + 1):
                if a == Fraction(1, 4):
                    if (t[k] == 0) != (k % 3 == 1):
                        viol.append((a, k))
                elif t[k] == 0:
                    viol.append((a, k))
    R.check(f"Thm 6.3: t_k(a)=0 only for a=1/4, and then exactly for k = 1 (mod 3) "
            f"({count} reduced rationals, den<{qmax}, k<={kmax})", not viol, f"violations={viol[:3]}")
    # Remark 6.4
    def bits(n):
        return (n - 2) * int(math.floor(math.pi / (4 * math.asin(2.0 ** (-n / 2)))))
    R.check("Rem. 6.4: (n-2)k_opt = 200, 14472, 720580 for n = 10, 20, 30",
            [bits(10), bits(20), bits(30)] == [200, 14472, 720580], str([bits(10), bits(20), bits(30)]))


def sec_table7(R, cfg):
    R.h("Section 7.2 / Table 7: exact arithmetic, route (i) vs route (ii)")
    n = 20
    a = Fraction(1, 2 ** n)

    def route_i(K):
        t = [Fraction(1)]
        for k in range(1, K + 1):
            t.append(1 - 4 * a * sum((k - i) * t[i] for i in range(k)))
        return t

    def route_ii(K):
        c2 = 2 - 4 * a
        t = [Fraction(1), 1 - 4 * a]
        for _ in range(2, K + 1):
            t.append(c2 * t[-1] - t[-2])
        return t
    rows, ok = [], True
    for K in cfg["t5_K"]:
        ok &= route_i(min(K, 60)) == route_ii(min(K, 60))
        ti = median_time(lambda: route_i(K), cfg["t5_rep_i"])
        tii = median_time(lambda: route_ii(K), cfg["t5_rep_ii"])
        rows.append([K, sci(ti, 2), sci(tii, 2), f"{ti / tii:.0f}", f"{ti / tii / K:.2f}"])
    R.table("table7", ["k", "route (i) s", "route (ii) s", "ratio", "ratio/k"], rows,
            "Table 7 (machine dependent).")
    R.check("Table 7: routes (i) and (ii) give identical exact sequences", ok)


def float_error_run(n):
    """Max float64 error on k=0..K, K=k_opt, of three-term, difference form and closed form
    against a 70-digit reference; reference and float schemes advance in lock-step."""
    with mp.workdps(70):
        x = mp.mpf(2) ** (-mp.mpf(n) / 2)
        th_mp = 2 * mp.asin(x)
        K = int(mp.floor(mp.pi / (2 * th_mp)))            # = k_opt = round(k*)
        N = mp.mpf(2) ** n
        cm = 1 - 2 / N
        ra, rb = mp.mpf(1), 1 - 4 / N                       # reference t_{k-1}, t_k at k=1
        h = 2.0 ** (2 - n)
        c = 1.0 - 2.0 ** (1 - n)
        th = 2 * math.asin(2.0 ** (-n / 2))
        ch = math.cos(th / 2)
        x0, x1 = 1.0, 1.0 - h
        t, dd = 1.0, 0.0
        e3 = e2 = ec = 0.0
        # rotation (5.1) on normalized amplitudes, D and F rounded once
        af = 2.0 ** (-n)
        Dr, Fr = 1.0 - 2.0 * af, 2.0 * math.sqrt(af * (1.0 - af))
        ca = math.sqrt(1.0 - af)
        al, be = ca, math.sqrt(af)
        # circuit recursion (2.2) as produced by Lemma 2.1, and two-amplitude emulation of the circuit
        a2 = 2.0 ** (1 - n)
        tl, sl = 1.0, 1.0
        Nf = 2.0 ** n
        xe = ye = 2.0 ** (-n / 2)                           # normalized amplitudes (per item)
        sN = mp.sqrt(N)
        eL = eE = 0.0
        er = float(abs(mp.mpf(al) / mp.mpf(ca) - 1))
        ec = max(ec, float(abs(mp.mpf(math.cos(0.5 * th) / ch) - 1)))
        for k in range(1, K + 1):
            if k >= 2:
                ra, rb = rb, 2 * cm * rb - ra
                x0, x1 = x1, 2 * c * x1 - x0
                e3 = max(e3, float(abs(mp.mpf(x1) - rb)))
            dd = dd - h * t
            t = t + dd
            e2 = max(e2, float(abs(mp.mpf(t) - rb)))
            al, be = Dr * al - Fr * be, Fr * al + Dr * be
            tn = tl - a2 * (tl + sl)
            sl = sl + tl + tn
            tl = tn
            eL = max(eL, float(abs(mp.mpf(tl) - rb)))
            ye = -ye                                        # oracle
            m = ((Nf - 1.0) * xe + ye) / Nf                 # inversion about the mean
            xe, ye = 2.0 * m - xe, 2.0 * m - ye
            eE = max(eE, float(abs(mp.mpf(xe) * sN - rb)))
            er = max(er, float(abs(mp.mpf(al) / mp.mpf(ca) - rb)))
            ec = max(ec, float(abs(mp.mpf(math.cos((k + 0.5) * th) / ch) - rb)))
        # sanity: reference agrees with closed form in high precision at k=K
        cf = mp.cos((K + mp.mpf(1) / 2) * th_mp) / mp.cos(th_mp / 2)
        ref_ok = abs(cf - rb) < mp.mpf(10) ** -40
    return dict(n=n, K=K, e3=e3, e2=e2, ec=ec, er=er, eL=eL, eE=eE, th=th, ref_ok=bool(ref_ok))


def sec_table8(R, cfg, state):
    R.h("Section 7.3-7.4 / Table 8: float64 error, Theorem 7.1, probabilistic model")
    paper3 = {10: 2.6e-15, 16: 3.4e-14, 20: 2.3e-13, 24: 3.2e-12, 30: 2.3e-10, 36: 1.5e-9, 40: 3.9e-8}
    paperR = {10: 2.0e-16, 16: 4.8e-16, 20: 1.2e-15, 24: 1.9e-15, 30: 1.0e-14, 36: 1.7e-14, 40: 7.9e-14}
    paper2 = {10: 1.1e-16, 16: 9.7e-16, 20: 4.0e-16, 24: 1.5e-15, 30: 4.6e-15, 36: 1.6e-14, 40: 2.1e-14}
    runs = {}
    for n in cfg["t6_n_all"]:
        t0 = time.perf_counter()
        runs[n] = float_error_run(n)
        print(f"   n={n}: K={runs[n]['K']}  ({time.perf_counter() - t0:.1f}s)", flush=True)
    state["t6_runs"] = runs
    R.check("Table 8: 70-digit reference matches closed form at k=K (|diff|<1e-40)",
            all(r["ref_ok"] for r in runs.values()))
    rows, rows_b = [], []
    ok_bound = True
    xs, y3, y2 = [], [], []
    for n in cfg["t6_n"]:
        r = runs[n]
        th, K = r["th"], r["K"]
        sec, tan, csc = 1 / math.cos(th / 2), math.tan(th / 2), 1 / math.sin(th)
        coef = 2 * sec * tan + 2 * sec ** 2
        b_thm = 4 * U53 * K
        b_ex = coef * U53 * K
        b3 = 3 * sec * csc * U53 * K
        rw = math.sqrt(K / 2) * csc * U53 / math.sqrt(3)
        ok_bound &= r["e2"] <= b_thm and r["e3"] <= b3
        rows.append([n, K, sci(r["e3"]), sci(paper3.get(n, float("nan")), 1),
                     sci(r["e2"]), sci(paper2.get(n, float("nan")), 1), sci(r["ec"]),
                     sci(r["er"]), sci(paperR.get(n, float("nan")), 1)])
        rows_b.append([n, sci(b_thm), f"x{b_thm / r['e2']:.0f}", sci(b3), f"x{b3 / r['e3']:.0f}",
                       f"{r['e3'] / r['e2']:.3g}", f"{2 ** (n / 2):.3g}", f"{r['e3'] / rw:.2f}"])
        xs.append(math.log(K))
        y3.append(math.log(r["e3"]))
        y2.append(math.log(r["e2"]))
    R.table("table8", ["n", "K=k_opt", "three-term (2.5)", "paper", "difference (7.1)", "paper",
                       "closed form (4.1)", "rotation (5.1)", "paper"], rows,
            "Max float64 error over k=0..K (K=k_opt, first row of Table 8). "
            "Reference: 70-digit mpmath recurrence.")
    R.table("table8_bounds", ["n", "bound 4uk (7.1)", "bound/measured", "bound 3 sec csc uk (2.5)",
                              "bound/measured", "measured gap 3-term/diff", "sqrt(N)",
                              "measured/RW-model"], rows_b,
            "u=2^-53. RW-model: (u/sqrt3) sqrt(K/2)/sin(theta) (independent rounding errors).")
    R.check("Theorem 7.1: measured errors <= bounds 4uk and 3 sec(th/2) csc(th) uk at every tested n", ok_bound)

    def slope(xs, ys):
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        return sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
    R.text(f"Empirical exponents of max error versus K (least squares over n in table): "
           f"three-term {slope(xs, y3):.2f}, difference {slope(xs, y2):.2f}, "
           f"closed form: max over n = {max(runs[n]['ec'] for n in cfg['t6_n']):.2e}.")
    # Table 8, last two rows: circuit recursion (2.2) and two-amplitude emulation
    paperL = {10: 2.2e-16, 16: 7.5e-16, 20: 4.3e-16, 24: 1.6e-15, 30: 4.8e-15, 36: 1.5e-14, 40: 6.1e-14}
    paperE = {10: 2.1e-16, 16: 1.1e-15, 20: 2.0e-15, 24: 3.2e-15, 30: 7.3e-15, 36: 2.7e-14, 40: 2.2e-13}
    rows_c = [[n, runs[n]["K"], sci(runs[n]["eL"]), sci(paperL.get(n, float("nan")), 1),
               sci(runs[n]["eE"]), sci(paperE.get(n, float("nan")), 1), sci(runs[n]["e3"])]
              for n in cfg["t6_n"]]
    R.table("sec73_circuit", ["n", "K=k_opt", "recursion (2.2)", "paper", "2-amplitude emulation",
                              "paper", "three-term (2.5)"], rows_c,
            "Table 8, last two rows: max float64 error over k=0..K of the circuit recursion (2.2) of Lemma 2.1 "
            "and of a direct emulation (oracle sign flip, inversion about the mean) on normalized "
            "amplitudes, scaled by sqrt(N); same 70-digit reference.")
    R.check("Sec. 7.3: recursion (2.2) and 2-amplitude emulation stay within 1e-12 and are at least "
            "10x more accurate than (2.5) for n >= 20",
            all(runs[n]["eL"] < 1e-12 and runs[n]["eE"] < 1e-12 for n in cfg["t6_n"]) and
            all(10 * max(runs[n]["eL"], runs[n]["eE"]) < runs[n]["e3"] for n in cfg["t6_n"] if n >= 20))
    # Section 7.1: fixed-point arithmetic, single word length (F fractional bits, truncating shift)
    def fixed_point(n, F=30):
        th = 2 * math.asin(2.0 ** (-n / 2))
        K = int(math.pi / (2 * th))
        S, one = n - 2, 1 << F
        a, b = one, one - (one >> S)                       # three-term (2.5): 2c_n x = 2x - (x >> (n-2))
        t, d = one, 0                                       # difference form (7.1)
        d -= t >> S
        t += d
        same, err = (t == b), 0.0
        for k in range(2, K + 1):
            a, b = b, 2 * b - (b >> S) - a
            d -= t >> S
            t += d
            same &= (t == b)
            err = max(err, abs(t / one - math.cos((k + 0.5) * th) / math.cos(th / 2)))
        return K, same, err
    rows_f, ok_f = [], True
    for n in (10, 12, 14, 16, 18, 20):
        K, same, err = fixed_point(n)
        ok_f &= same
        rows_f.append([n, K, "yes" if same else "NO", sci(err)])
    R.table("sec71_fixed_point", ["n", "K=k_opt", "(2.5) and (7.1) identical integers", "max error"], rows_f,
            "Section 7.1: fixed point with 30 fractional bits and truncating shifts.")
    R.check("Sec. 7.1: in single-word fixed point, (2.5) and (7.1) produce identical integers (n=10..20)", ok_f)
    R.check("Closed form (4.1) float64 error <= 4e-16 for all tested n",
            all(runs[n]["ec"] <= 4e-16 for n in cfg["t6_n"]))
    # constants of Theorem 7.1
    def coef_exact(N, h_term):
        with mp.workdps(60):
            x = 1 / mp.sqrt(mp.mpf(N))
            th = 2 * mp.asin(x)
            sec, tan = 1 / mp.cos(th / 2), mp.tan(th / 2)
            return 2 * sec * tan + 2 * sec ** 2 + ((4 / mp.mpf(N)) * sec ** 2 if h_term else 0)
    Ns = [2 ** k for k in range(2, 80)]
    cp = [coef_exact(N, True) for N in Ns]
    ce = [coef_exact(N, False) for N in Ns]
    with mp.workdps(60):
        c1 = (abs(cp[0] - mp.mpf(16) / 3) < mp.mpf(10) ** -40 and coef_exact(7, True) < 4 and
              all(cp[i] > cp[i + 1] for i in range(len(cp) - 1)) and abs(cp[-1] - 2) < 1e-10)
        c2 = (abs(ce[0] - 4) < mp.mpf(10) ** -40 and all(ce[i] > ce[i + 1] for i in range(len(ce) - 1))
              and abs(ce[-1] - 2) < 1e-10)
    R.check("Remark (not used in the paper): if the product (4/N) t_k were rounded, the coefficient of "
            "Theorem 7.1 would gain a term (4/N) sec^2: 16/3 at N=4, <4 from N=7, monotone -> 2 (N = 2^2..2^79)", c1)
    R.check("Thm 7.1 (exact product by 4/N): coefficient 2 sec tan + 2 sec^2 = 2/(1-N^-1/2) = 4 at N=4, "
            "monotone -> 2, hence <= 4uk for every N>=4", c2)


def sec_table9(R, cfg):
    R.h("Section 7.3 / Table 9: float64 timings (machine dependent)")
    n = 20
    h = 2.0 ** (2 - n)
    c2 = 2.0 - h
    th = 2 * math.asin(2.0 ** (-n / 2))
    ch = math.cos(th / 2)

    def three(K):
        x0, x1 = 1.0, 1.0 - h
        out = [x0, x1]
        ap = out.append
        for _ in range(K - 1):
            x0, x1 = x1, c2 * x1 - x0
            ap(x1)
        return out

    def diff(K):
        t, d = 1.0, 0.0
        out = [t]
        ap = out.append
        for _ in range(K):
            d = d - h * t
            t = t + d
            ap(t)
        return out

    def trig(K):
        cs, half = math.cos, 0.5
        return [cs((k + half) * th) / ch for k in range(K + 1)]
    rows = []
    for K in cfg["t7_K"]:
        a = median_time(lambda: three(K), cfg["t7_rep"])
        b = median_time(lambda: diff(K), cfg["t7_rep"])
        c = median_time(lambda: trig(K), cfg["t7_rep"])
        rows.append([K, sci(a), sci(b), sci(c), f"{c / a:.2f}"])
    R.table("table9", ["k", "three-term (s)", "difference (s)", "trigonometric (s)", "trig / three-term"], rows,
            "CPython interpreter overhead dominates; do not extrapolate to compiled code.")


def sec_algo(R, cfg):
    R.h("Section 8.2-8.3: Algorithms A and B")
    # A vs formula
    nA = cfg["algoA_cv"]
    ok = True
    t0 = time.perf_counter()
    for n in range(3, nA + 1):
        ka, kb = algorithm_A(n), algorithm_B(Fraction(1, 2 ** n))
        ok &= (ka == kb)
    R.check(f"Algorithms A and B agree for every n = 3..{nA}", ok, f"{time.perf_counter() - t0:.1f}s")
    R.check(f"Algorithm A (D z_k + z_(k+1) <= 0) == previous sign-change formulation for every n = 3..{nA}",
            all(algorithm_A(n) == algorithm_A_signchange(n) for n in range(3, nA + 1)))
    # random rationals
    rnd = random.Random(cfg["seed"] + 1)
    bad, cnt = 0, 0
    while cnt < cfg["n_rand_rat"]:
        q = rnd.randint(3, 5000)
        p = rnd.randint(1, (q - 1) // 2)
        if Fraction(p, q) >= Fraction(1, 2):
            continue
        cnt += 1
        if algorithm_A_rational(Fraction(p, q)) != algorithm_B(Fraction(p, q)):
            bad += 1
    R.check(f"Algorithms A and B agree for {cnt} random rationals a=p/q in (0,1/2), q<=5000 (seed {cfg['seed'] + 1})",
            bad == 0, f"mismatches={bad}")
    # timings of A
    rows = []
    for n in cfg["algoA_time"]:
        ts = median_time(lambda: algorithm_A(n), 1)
        rows.append([n, f"{ts:.3g}"])
    R.table("algoA_time", ["n", "time A (s)"], rows, "Sec. 8.2 (machine dependent).")
    # B on large n
    rows = []
    kb4096 = None
    for n in cfg["algoB_n"]:
        a = Fraction(1, 2 ** n)
        ts = median_time(lambda: algorithm_B(a), 3)
        kb = algorithm_B(a)
        if n == 4096:
            kb4096 = kb
        rows.append([n, f"{ts:.3g}", len(str(kb))])
    R.table("algoB_time", ["n", "time B (s)", "digits of k_opt"], rows,
            "Sec. 8.3 (machine dependent); n=4096 gives a 617-digit k_opt.")
    if kb4096 is not None:
        R.check("n=4096: k_opt has 617 digits", len(str(kb4096)) == 617)
        # compare with mpmath
        if mp is not None:
            R.check("n=4096: Algorithm B == mpmath (independent, prec n+200)", kb4096 == mp_kopt(4096))
        fk = flint_kopt(4096)
        if fk is not None:
            R.check("n=4096: Algorithm B == python-flint/Arb (independent)", kb4096 == fk)


def sec_table10(R, cfg, state):
    R.h("Section 8.4 / Table 10: certified comparison of formulas for k_opt")
    n_lo, n_hi = 3, cfg["t8_nmax"]
    wrong_f_asin, wrong_f_kG, wrong_floor, wrong_round = [], [], [], []
    mism_mp = 0
    minmarg = (float("inf"), None)
    first_round = None
    n_arb, n_undecided, mism_B = 0, 0, 0
    for n in range(n_lo, n_hi + 1):
        kB = algorithm_B(Fraction(1, 2 ** n))
        kA = flint_kopt(n) if n <= cfg["flint_nmax"] else None
        if kA is not None:                 # certifier: Arb ball arithmetic
            kopt = kA
            n_arb += 1
            mism_B += (kB != kA)
        else:                              # Arb unavailable or undecided: Algorithm B
            kopt = kB
            n_undecided += (flint is not None and n <= cfg["flint_nmax"])
        fl, rd = certified_kG(n)
        if fl != kopt:
            wrong_floor.append(n)
        if rd != kopt:
            wrong_round.append(n)
        f1 = int(math.floor(math.pi / (4 * math.asin(2.0 ** (-n / 2)))))
        f2 = int(math.floor(math.pi / 4 * 2.0 ** (n / 2)))
        if f1 != kopt:
            wrong_f_asin.append(n)
        if f2 != kopt:
            wrong_f_kG.append(n)
        if mp_kopt(n) != kopt:
            mism_mp += 1
        with mp.workdps(int((n + 100) * 0.30103) + 10):
            x = mp.mpf(2) ** (-mp.mpf(n) / 2)
            kG = mp.pi / (4 * x)
            marg = float((kG - mp.floor(kG)) / (mp.pi * x / 24))
        if marg < minmarg[0]:
            minmarg = (marg, n)
    nn = n_hi - n_lo + 1
    first = lambda L: L[0] if L else "-"
    rows = [
        ["floor(pi/(4 asin 2^(-n/2)))  (exact k_opt)", "float64", f"{len(wrong_f_asin)} of {nn}", first(wrong_f_asin)],
        ["floor((pi/4) sqrt N)", "float64", f"{len(wrong_f_kG)} of {nn}", first(wrong_f_kG)],
        ["floor((pi/4) sqrt N)", "certified (interval)", f"{len(wrong_floor)} of {nn}", first(wrong_floor)],
        ["round((pi/4) sqrt N)", "certified (interval)", f"{len(wrong_round)} of {nn}", first(wrong_round)],
    ]
    R.table("table10", ["Formula", "Evaluation", "Wrong for", "First failure n"], rows,
            f"Single-target search, {n_lo} <= n <= {n_hi}. k_opt certified with Arb (python-flint) for {n_arb} values of n"
            f"{'' if n_arb == nn else ', from Algorithm B for the others'}; cross-checked with Algorithm B and mpmath. "
            f"float64 code: pi/(4*asin(2.0**(-n/2))) and pi/4*2.0**(n/2).")
    R.check("certified k_opt == mpmath (prec n+200) for every n in range", mism_mp == 0, f"mismatches={mism_mp}")
    if n_arb:
        R.check(f"Arb certifies k_opt for every n in range ({n_arb} of {nn})", n_arb == nn and n_undecided == 0,
                f"undecided={n_undecided}")
        R.check(f"Algorithm B == Arb for {n_arb} values of n (independent cross-check)", mism_B == 0,
                f"mismatches={mism_B}")
    else:
        R.text("(python-flint not installed: Table 10 uses Algorithm B as certifier; Arb check skipped)")
    R.check("floor((pi/4)sqrt N) == k_opt for every n in range (certified)", not wrong_floor, str(wrong_floor[:5]))
    R.text(f"Smallest margin frac(k_G)/(pi/(24 sqrt N)) over the range: {minmarg[0]:.3f} at n={minmarg[1]} "
           f"(an exception would need a value < 1).")
    thr = 0
    with mp.workdps(20):
        i = 0
        thr = sum(mp.pi / 24 * mp.mpf(2) ** (-mp.mpf(k) / 2) for k in range(n_hi + 1, n_hi + 1 + 400))
    R.text(f"Sum of exception thresholds pi/(24 sqrt N) over n > {n_hi} (first 400 terms): {mp.nstr(thr, 3)}.")
    kfirst = cfg["t8_nmax"] >= 2000
    if kfirst:
        R.check("Table 10: float64 wrong for exactly 1891 values, first n=110, and for every n>=110 (both formulas)",
                len(wrong_f_asin) == 1891 and len(wrong_f_kG) == 1891 and wrong_f_asin[0] == 110
                and set(range(110, 2001)) <= set(wrong_f_asin) and set(range(110, 2001)) <= set(wrong_f_kG))
        R.check("Table 10: round((pi/4) sqrt N) wrong for exactly 1009 values, first n=7",
                len(wrong_round) == 1009 and wrong_round[0] == 7, f"{len(wrong_round)}, first {first(wrong_round)}")
        R.check("Table 10: float64 correct for all 3<=n<=109", not [n for n in wrong_f_asin if n < 110])
    # k_opt > 2^53 threshold
    n53 = next(n for n in range(3, 400) if algorithm_B(Fraction(1, 2 ** n)) > 2 ** 53)
    R.text(f"k_opt first exceeds 2^53 at n = {n53}; float64 was still correct for n<110 when this held "
           f"(n = {n53}..109 correct by chance, no a-priori guarantee).")
    R.text("Note: math.sqrt(2**n) raises OverflowError for n >= 1024; the float64 code above uses 2.0**(n/2), "
           "valid up to n = 2046.")
    state["t8"] = dict(wrong_round=wrong_round, wrong_floor=wrong_floor)


def sec_digits(R, cfg):
    R.h("Section 8.4: exceptions to floor((pi/4)sqrt N) via the binary digits of pi and pi*sqrt(2)")
    B = cfg["digits_B"]
    R.text("Even n: k_G = pi*2^m, m=n/2-2; odd n: k_G = pi*sqrt(2)*2^m, m=(n-5)/2. "
           "Up to the O(N^{-3/2}) remainder of (4.5), an exception (k_opt != floor(k_G)) occurs iff "
           "2^m frac(pi 2^m) < pi/96 (even) or 2^m frac(pi sqrt2 2^m) < pi/(96 sqrt2) (odd), i.e. iff the "
           "binary expansion has a run of ~m+5 zeros starting at bit m+1.")

    def margins(const, w, nmap):
        mp.mp.prec = B + 200
        v = const()
        fr = v - mp.floor(v)
        s = bin(int(mp.floor(fr * mp.mpf(2) ** B)))[2:].zfill(B)
        ones = [i for i, ch in enumerate(s) if ch == "1"]
        out = []
        for m in range(0, (B - 80) // 2):
            z = ones[bisect.bisect_left(ones, m)] - m
            mant = int(s[m + z:m + z + 60], 2)
            out.append((math.log2(mant) + m - z - 60 - math.log2(w), m, nmap(m)))
        return out
    ev = margins(lambda: mp.pi, math.pi / 96, lambda m: 2 * m + 4)
    od = margins(lambda: mp.pi * mp.sqrt(2), math.pi / (96 * math.sqrt(2)), lambda m: 2 * m + 5)
    rows = []
    for lab, o in (("even n (pi)", ev), ("odd n (pi*sqrt2)", od)):
        o5 = [x for x in o if x[2] >= 5]
        mn = min(o5)
        rows.append([lab, f"5 .. {max(x[2] for x in o)}", f"{2 ** mn[0]:.2f}", mn[2]])
    R.table("digits", ["family", "n verified", "min y_m/threshold", "attained at n"], rows,
            f"{B} bits scanned (mpmath, {200} guard bits). Ratio > 1 means no exception.")
    R.check("No exception for the scanned n (min ratio y/threshold > 8)",
            all(float(r[2]) > 8 for r in rows))
    # cross-check bit scan with direct evaluation
    okc = True
    with mp.workdps(60):
        for n in range(5, 31):
            x = mp.mpf(2) ** (-mp.mpf(n) / 2)
            kG = mp.pi / (4 * x)
            r = float((kG - mp.floor(kG)) / (mp.pi * x / 24))
            m = (n - 4) // 2 if n % 2 == 0 else (n - 5) // 2
            rb = 2 ** (ev if n % 2 == 0 else od)[m][0]
            okc &= abs(r - rb) / r < 1e-6
    R.check("Bit-scan ratios agree with direct multiprecision evaluation for n=5..30", okc)

def sec_fig1(R, cfg):
    """Figure 1: circuit of Grover's algorithm (n work qubits, one ancilla), with the slices
    |pi_0>, |pi_1>, |pi_2>_1, |pi_3>_1, |pi_3>_k of Sec. 2.1."""
    R.h("Figure 1")
    if plt is None:
        R.text("matplotlib not installed: figure 1 skipped.")
        return
    from matplotlib.patches import FancyBboxPatch, Rectangle, Arc
    import numpy as _np
    rc = {"mathtext.fontset": "stix", "font.size": 11}
    try:
        from matplotlib import font_manager as _fm
        _fm.findfont("Liberation Serif", fallback_to_default=False)
        rc["font.family"] = "Liberation Serif"
    except Exception:
        rc["font.family"] = "serif"
    DARK, LIGHT, INK = "#5f5f5f", "#d0d0d0", "#111111"
    with plt.rc_context(rc):
        fig, ax = plt.subplots(figsize=(8.6, 3.9))
        ax.set_ylim(-1.15, 6.15)
        ax.axis("off")

        def brace(x, y0, y1, side, lw=1.4):
            ym = (y0 + y1) / 2
            r = min(0.22, (y1 - y0) / 6)
            X, Y = [], []

            def arc(cx, cy, a0, a1):
                t = _np.linspace(a0, a1, 20)
                X.extend(cx + r * _np.cos(t)); Y.extend(cy + r * _np.sin(t))
            if side == "left":
                arc(x + r, y1 - r, _np.pi / 2, _np.pi); X.append(x); Y.append(ym + r); arc(x - r, ym + r, 0, -_np.pi / 2)
                arc(x - r, ym - r, _np.pi / 2, 0); X.append(x); Y.append(y0 + r); arc(x + r, y0 + r, _np.pi, 3 * _np.pi / 2)
            else:
                arc(x - r, y1 - r, _np.pi / 2, 0); X.append(x); Y.append(ym + r); arc(x + r, ym + r, _np.pi, 3 * _np.pi / 2)
                arc(x + r, ym - r, _np.pi / 2, _np.pi); X.append(x); Y.append(y0 + r); arc(x - r, y0 + r, 0, -_np.pi / 2)
            ax.plot(X, Y, color=INK, lw=lw, solid_capstyle="round")

        work, ya, xH = [5, 4, 1.6], 0.6, 0.9

        def gate_block(x0):
            uf, ua = (x0, x0 + 1.0), (x0 + 1.35, x0 + 2.35)
            return uf, ua, ua[1] + 0.25
        b1 = gate_block(2.15)
        xdots = b1[2] + 0.65
        b2 = gate_block(xdots + 0.9)
        xm = b2[2] + 0.55
        ax.set_xlim(-2.9, xm + 2.0)
        for y in work + [ya]:
            xend = xm - 0.3 if y != ya else xm + 1.1
            ax.plot([-0.2, b1[2]], [y, y], color=INK, lw=0.9, zorder=0)
            ax.plot([b1[2], b2[0][0]], [y, y], color=INK, lw=0.9, ls=(0, (3, 2.5)), zorder=0)
            ax.plot([b2[0][0], xend], [y, y], color=INK, lw=0.9, zorder=0)
        ax.text(xdots, 3.0, r"$\cdots$", ha="center", va="center", fontsize=13)
        for y, l in zip(work + [ya], [r"$|0\rangle$"] * 3 + [r"$|1\rangle$"]):
            ax.text(-0.35, y, l, ha="right", va="center", fontsize=12)
        for xx in (-0.6, xH):
            ax.text(xx, 2.95, r"$\vdots$", ha="center", va="center", fontsize=13)
        ax.text(-1.75, 3.3, r"$n$ qubits", ha="right", va="center", fontsize=11)
        brace(-1.4, 1.45, 5.15, "left")
        for y in work + [ya]:
            ax.add_patch(Rectangle((xH - 0.3, y - 0.3), 0.6, 0.6, facecolor=DARK, edgecolor="none"))
            ax.text(xH, y, "H", color="white", ha="center", va="center", fontsize=11)
        ax.text(xH, 5.85, "Initialize", ha="center", fontsize=10)

        def box(x0, x1, y0, y1, label):
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=DARK, edgecolor="none", zorder=2))
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, label, color="white", ha="center", va="center", fontsize=15, zorder=3)
        for b, G in ((b1, r"$G_1$"), (b2, r"$G_k$")):
            uf, ua, end = b
            box(uf[0], uf[1], ya - 0.4, 5.4, r"$U_f$")
            box(ua[0], ua[1], ya - 0.4, 5.4, r"$U_a$")
            ax.add_patch(FancyBboxPatch((uf[0] - 0.15, ya - 0.55), end - 0.1 - uf[0] + 0.15, 5.4 - ya + 0.75,
                                        boxstyle="round,pad=0,rounding_size=0.25", fill=False, ls=(0, (4, 3)),
                                        lw=0.8, edgecolor=INK, zorder=1))
            ax.text((uf[0] + end - 0.1) / 2, -0.25, G, ha="center", va="center", fontsize=12)
        ax.text(xdots, -0.25, r"$\cdots$", ha="center", va="center", fontsize=13)
        for y in work:
            ax.add_patch(Rectangle((xm - 0.3, y - 0.3), 0.6, 0.6, facecolor=LIGHT, edgecolor=INK, lw=0.6, zorder=2))
            ax.add_patch(Arc((xm, y - 0.12), 0.4, 0.36, theta1=0, theta2=180, lw=0.8, zorder=3))
            ax.plot([xm, xm + 0.17], [y - 0.12, y + 0.15], color=INK, lw=0.8, zorder=3)
            ax.plot([xm + 0.3, xm + 0.8], [y + 0.05, y + 0.05], color=INK, lw=0.8)
            ax.plot([xm + 0.3, xm + 0.8], [y - 0.05, y - 0.05], color=INK, lw=0.8)
        ax.text(xm, 2.95, r"$\vdots$", ha="center", va="center", fontsize=13)
        brace(xm + 0.95, 1.45, 5.15, "right")
        ax.text(xm + 1.25, 3.3, r"$w$", ha="left", va="center", fontsize=12)
        ax.text(xm + 1.2, ya, r"$|-\rangle$", ha="left", va="center", fontsize=12)
        uf, ua, end = b1
        slices = [(0.2, r"$|\pi_0\rangle$"), (1.55, r"$|\pi_1\rangle$"), ((uf[1] + ua[0]) / 2, r"$|\pi_2\rangle_1$"),
                  (end - 0.05, r"$|\pi_3\rangle_1$"), (b2[2] - 0.05, r"$|\pi_3\rangle_k$")]
        for xs, l in slices:
            ax.plot([xs, xs], [-0.75, 5.6], color="#8a8a8a", lw=0.6, ls=(0, (1, 2)), zorder=0.5)
            ax.text(xs, -0.95, l, ha="center", va="center", fontsize=10.5)
        fig.savefig(os.path.join(R.out, "fig1_grover_ideal.png"), dpi=300, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)
    R.text("fig1_grover_ideal.png written.")


def sec_fig(R, cfg, state):
    R.h("Figures 2-3")
    if plt is None:
        R.text("matplotlib not installed: figures skipped.")
        return
    # Figure 2
    n = 10
    th = 2 * math.asin(2.0 ** (-n / 2))
    ks = math.pi / (2 * th) - 0.5
    a = 2.0 ** -n
    ks_grid = list(range(0, int(2 * ks + 2)))
    t = [math.cos((k + 0.5) * th) / math.cos(th / 2) for k in ks_grid]
    al = [1 - (1 - a) * x * x for x in t]
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    ax[0].plot(ks_grid, t, ".-")
    ax[0].axvline(ks, ls="--", c="k")
    ax[0].set_xlabel("k")
    ax[0].set_ylabel("$t_k$")
    ax[1].plot(ks_grid, al, ".-")
    ax[1].axvline(ks, ls="--", c="k")
    ax[1].set_xlabel("k")
    ax[1].set_ylabel(r"$\alpha_k$")
    fig.suptitle(f"n={n}: k*={ks:.2f}, k_opt={int(math.floor(ks + .5))}")
    fig.tight_layout()
    fig.savefig(os.path.join(R.out, "fig2.png"), dpi=150)
    plt.close(fig)
    R.text("fig2.png written.")
    runs = state.get("t6_runs")
    if runs:
        ns = [n for n in cfg["t6_n"] if n in runs]
        K = [runs[n]["K"] for n in ns]
        eps = 2.0 ** -52
        fig, ax = plt.subplots(figsize=(7.0, 4.3))
        ax.loglog(K, [runs[n]["e3"] for n in ns], "o-", c="#2878d6", lw=2, label="three-term recurrence (2.5)")
        ax.loglog(K, [runs[n]["e2"] for n in ns], "s-", c="#ec6a33", lw=2, label="difference form (7.1)")
        ax.loglog(K, [runs[n]["ec"] for n in ns], "^-", c="#2a9d5c", lw=2, label="closed form (4.1)")
        for n, k in zip(ns, K):
            ax.annotate(f"n={n}", (k, runs[n]["e3"]), textcoords="offset points", xytext=(0, 9),
                        ha="center", fontsize=8, color="#555555")
        kk = [10, 1.2e6]
        ax.loglog(kk, [eps * k for k in kk], ":", c="#555555", label=r"$\epsilon k$")
        ax.loglog(kk, [eps * k * k for k in kk], "--", c="#555555", label=r"$\epsilon k^2$")
        ax.set_xlabel(r"$k_{\mathrm{opt}}$")
        ax.set_ylabel(r"max $|$error$|$ on $k=0,\ldots,k_{\mathrm{opt}}$")
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8, loc="upper left")
        fig.tight_layout()
        fig.savefig(os.path.join(R.out, "fig3.png"), dpi=200)
        plt.close(fig)
        R.text("fig3.png written.")
    else:
        R.text("fig3 needs the 'table8' section; skipped.")


# --------------------------------------------------------------------------- #
#  Configuration and main                                                     #
# --------------------------------------------------------------------------- #

def paths_of_length(k):
    """All paths of length k (Sec. 2.4): non-overlapping sojourns
    0 <= u1 <= v1 < u2 <= v2 < ... < ui <= vi <= k-1, as tuples ((u1,v1),...)."""
    out = []

    def rec(start, cur):
        out.append(tuple(cur))
        for u in range(start, k):
            for v in range(u, k):
                rec(v + 1, cur + [(u, v)])
    rec(0, [])
    return out


def sec_paths(R, cfg):
    R.h("Sections 2.4, 4.1-4.3, 5 and Appendix A: paths, Corollary 4.2, Tables 4 and 6")
    # Theorem 2.5: t_k = sum_h y^{i(h)}, counts C(k+i,2i), bijection onto increasing sequences
    Kh = 10 if cfg["K_ident"] < 30 else 12
    ok_sum = ok_cnt = ok_bij = True
    for k in range(Kh + 1):
        H = paths_of_length(k)
        cnt = {}
        for h in H:
            cnt[len(h)] = cnt.get(len(h), 0) + 1
            img = []
            for m, (u, v) in enumerate(h, start=1):
                img += [u + m - 1, v + m]
            ok_bij &= all(x < y for x, y in zip(img, img[1:])) and (not img or (img[0] >= 0 and img[-1] <= k + len(h) - 1))
        ok_cnt &= all(cnt.get(i, 0) == comb(k + i, 2 * i) for i in range(k + 1))
        for a in (Fraction(1, 8), Fraction(3, 37), Fraction(1, 1024)):
            t, _ = ts_exact(a, k)
            ok_sum &= t[k] == sum((-4 * a) ** len(h) for h in H)
    R.check(f"Theorem 2.5: t_k = sum over paths of y^(i(h)) (exact, k<={Kh}, 3 values of a)", ok_sum)
    R.check(f"Theorem 2.5: number of paths with i sojourns = C(k+i,2i) (k<={Kh})", ok_cnt)
    R.check("Theorem 2.5: the map (u_m, v_m) -> (u_m+m-1, v_m+m) is into strictly increasing sequences in {0..k+i-1}", ok_bij)

    # Corollary 4.2 and t_k + t_{k+1} = 2 T_{k+1}(1-2a)
    rnd = random.Random(cfg["seed"] + 7)
    bad = 0
    nrand = cfg["n_random_a"] // 4
    for _ in range(nrand):
        a = Fraction(rnd.randint(1, 49999), 100000)
        t, s = ts_exact(a, 2)
        c = 1 - 2 * a
        k, tk, tk1 = 1, t[1], t[2]
        while tk + tk1 > 0:
            k, tk, tk1 = k + 1, tk1, 2 * c * tk1 - tk
        # first maximum of alpha_k from the exact profile
        tt, ss = ts_exact(a, k + 2)
        al = [a * x * x for x in ss]
        kmax = next(j for j in range(1, len(al) - 1) if al[j] >= al[j - 1] and al[j] > al[j + 1])
        bad += (k != kmax) or (k != math.floor(math.pi / (4 * math.asin(math.sqrt(float(a))))))
    R.check(f"Corollary 4.2: min{{k>=1: t_k + t_(k+1) <= 0}} = k_opt on {nrand} random rational a", bad == 0,
            f"violations={bad}")
    ok = True
    for a in (Fraction(1, 8), Fraction(3, 37), Fraction(1, 1024), Fraction(5, 13)):
        t, _ = ts_exact(a, 30)
        c = 1 - 2 * a
        T = [Fraction(1), c]
        for _ in range(31):
            T.append(2 * c * T[-1] - T[-2])
        ok &= all(t[k] + t[k + 1] == 2 * T[k + 1] for k in range(30))
    R.check("t_k + t_(k+1) = 2 T_(k+1)(1-2a) (exact, k<30, 4 values of a)", ok)

    # Table 4: contributions by number of sojourns at k_opt
    rows, ok4 = [], True
    for N in (4, 16, 1024):
        a = Fraction(1, N)
        k = math.floor(math.pi / (4 * math.asin(math.sqrt(1 / N))))
        y = -4 * a
        t, s = ts_exact(a, k)
        ps = Fraction(0)
        for i in range(k + 1):
            term = comb(k + i, 2 * i) * y ** i
            ps += term
            if N < 1024 or i <= 6:
                rows.append([N, k, i, comb(k + i, 2 * i), f"{float(term):+.6f}", f"{float(ps):+.6f}"])
        ok4 &= ps == t[k]
        if N == 1024:
            rest = sum(comb(k + i, 2 * i) * y ** i for i in range(7, k + 1))
            rows.append([N, k, ">=7", "", f"{float(rest):+.2e}", f"{float(ps):+.6f}"])
        rows.append([N, k, "alpha", "", "", f"{float(a * s[k] ** 2):.4f}"])
    R.table("table4", ["N", "k_opt", "i", "C(k+i,2i)", "term", "partial sum"], rows,
            "Table 4. Paper: N=1024 partial sums +1, -0.269531, -0.001740, -0.024195, -0.023196, -0.023223, -0.023222; "
            "terms i>=7: -6.5e-9; alpha_3(N=16) = 0.9613, alpha_25(N=1024) = 0.9995.")
    R.check("Table 4: partial sums end exactly at t_(k_opt)", ok4)

    # Sec. 4.3: scaled difference sqrt(N)(t_k - cos(2k/sqrt N)) at k_opt
    rows, ok43 = [], True
    paper = {14: -1.0020, 16: -1.0010, 18: -1.0005, 20: -1.0003, 22: -1.0001}
    for n in (14, 16, 18, 20, 22):
        N = 2 ** n
        th = math.acos(1 - 2 / N)
        k = math.floor(math.pi / (2 * th))
        tk = math.cos((k + 0.5) * th) / math.cos(th / 2)
        v = math.sqrt(N) * (tk - math.cos(2 * k / math.sqrt(N)))
        rows.append([n, k, f"{v:.4f}"])
        ok43 &= abs(v - paper[n]) < 5e-5
    R.table("sec43", ["n", "k_opt", "sqrt(N)(t_k - cos(2k/sqrt N))"], rows, "Sec. 4.3. Paper: -1.0020 ... -1.0001")
    R.check("Sec. 4.3: scaled difference matches the paper to 4 decimals", ok43)

    # Sec. 5: example a = 3/20 and Table 6
    a = Fraction(3, 20)
    t, s = ts_exact(a, 3)
    R.check("Sec. 5: a=3/20: s_1=12/5, s_2=59/25, alpha = 0.150, 0.864, 0.835 (k_opt=1)",
            s[1] == Fraction(12, 5) and s[2] == Fraction(59, 25)
            and [round(float(a * x * x), 3) for x in s[:3]] == [0.15, 0.864, 0.835]
            and math.floor(math.pi / (4 * math.asin(math.sqrt(0.15)))) == 1)
    rows6, ok6 = [], True
    paper6 = {"1/1000": (24, 24, "99.96", "99.96"), "1/100": (7, 7, "99.53", "99.53"),
              "1/26": (3, 4, "96.47", "95.83"), "1/20": (3, 3, "99.99", "99.99"),
              "3/44": (2, 3, "93.88", "92.44"), "1/10": (2, 2, "99.86", "99.86"),
              "3/20": (1, 2, "86.40", "83.54"), "1/5": (1, 1, "96.80", "96.80"), "1/4": (1, 1, "100.00", "100.00")}
    for key, exp in paper6.items():
        a = Fraction(key)
        ke = math.floor(math.pi / (4 * math.asin(math.sqrt(float(a)))))
        ka = round(math.pi / (4 * math.sqrt(float(a))) - 0.5)
        _, s = ts_exact(a, max(ke, ka))
        pe, pa = 100 * float(a * s[ke] ** 2), 100 * float(a * s[ka] ** 2)
        got = (ke, ka, f"{pe:.2f}", f"{pa:.2f}")
        ok6 &= got == exp
        rows6.append([key, ke, ka, got[2], got[3], f"{pe - pa:.2f}"])
    _, s = ts_exact(Fraction(1, 2), 12)
    ok6 &= all(Fraction(1, 2) * x * x == Fraction(1, 2) for x in s)
    rows6.append(["1/2", "-", "-", "50", "50", "-"])
    R.table("table6", ["a", "k_opt", "k_approx", "alpha(k_opt) %", "alpha(k_approx) %", "loss (pp)"], rows6,
            "Table 6 (exact success probabilities).")
    R.check("Table 6: all entries match the paper; alpha_k = 1/2 for every k when a = 1/2", ok6)
    mism = sum(1 for qd in range(2, 101) for pn in range(1, qd)
               if math.gcd(pn, qd) == 1 and 2 * pn < qd
               and math.floor(math.pi / (4 * math.asin(math.sqrt(pn / qd)))) != round(math.pi / (4 * math.sqrt(pn / qd)) - 0.5))
    tot = sum(1 for qd in range(2, 101) for pn in range(1, qd) if math.gcd(pn, qd) == 1 and 2 * pn < qd)
    R.check("Sec. 5: the approximation misses k_opt for 29 of the 1521 fractions p/q < 1/2 with q <= 100",
            (mism, tot) == (29, 1521), f"found {mism} of {tot}")

    # Appendix A
    err1 = err2 = err3 = 0.0
    for a in (0.001, 0.05, 0.15, 0.3, 0.45):
        lam = complex(1 - 2 * a, 2 * math.sqrt(a * (1 - a)))
        lb = lam.conjugate()
        t, s = ts_exact(Fraction(a), 25)
        for k in range(26):
            tk = (lam ** (k + 0.5) + lb ** (k + 0.5)) / (lam ** 0.5 + lb ** 0.5)
            sk = (lam ** (k + 0.5) - lb ** (k + 0.5)) / (lam ** 0.5 - lb ** 0.5)
            err1 = max(err1, abs(tk - float(t[k])) / max(1, abs(float(t[k]))),
                       abs(sk - float(s[k])) / max(1, abs(float(s[k]))))
        ser = sum(comb(2 * m, m) / 4 ** m * a ** (m + 0.5) / (2 * m + 1) for m in range(400))
        err2 = max(err2, abs(ser - math.asin(math.sqrt(a))))
        kst = math.pi / (4 * math.sqrt(a) * sum(comb(2 * m, m) / 4 ** m * a ** m / (2 * m + 1) for m in range(400))) - 0.5
        err3 = max(err3, abs(kst - (math.pi / (4 * math.asin(math.sqrt(a))) - 0.5)))
    R.check("(A.1): complex-power forms of t_k and s_k (rel. err < 1e-9)", err1 < 1e-9, f"max {err1:.1e}")
    R.check("(A.2): series for arcsin sqrt(a) (err < 1e-12)", err2 < 1e-12, f"max {err2:.1e}")
    R.check("(A.3): series form of k* equals pi/(4 arcsin sqrt a) - 1/2 (err < 1e-10)", err3 < 1e-10, f"max {err3:.1e}")
    M = 10 ** 5
    term, S = 1.0, 0.0
    for m in range(M):
        S += term / (2 * m + 1)
        term *= (2 * m + 1) / (2 * m + 2)
    gap = math.pi / 2 - S
    R.check("(A.2) at a=1: partial sums converge to pi/2 (gap ~ 1/sqrt(pi M) at M=1e5)",
            0.9 / math.sqrt(math.pi * M) < gap < 1.1 / math.sqrt(math.pi * M), f"gap {gap:.3e}")


class QR2:
    """Number p + q*sqrt(2) with rational p, q: exact arithmetic in Q(sqrt 2)."""
    def __init__(self, p, q=0): self.p, self.q = Fraction(p), Fraction(q)
    def __add__(self, o): o = o if isinstance(o, QR2) else QR2(o); return QR2(self.p + o.p, self.q + o.q)
    def __sub__(self, o): o = o if isinstance(o, QR2) else QR2(o); return QR2(self.p - o.p, self.q - o.q)
    def __mul__(self, o):
        o = o if isinstance(o, QR2) else QR2(o)
        return QR2(self.p * o.p + 2 * self.q * o.q, self.p * o.q + self.q * o.p)
    __rmul__ = __mul__
    def __eq__(self, o): o = o if isinstance(o, QR2) else QR2(o); return self.p == o.p and self.q == o.q
    def sign(self):
        """Exact sign of p + q sqrt 2."""
        if self.q == 0: return (self.p > 0) - (self.p < 0)
        if self.p == 0: return (self.q > 0) - (self.q < 0)
        if (self.p > 0) == (self.q > 0): return 1 if self.p > 0 else -1
        # opposite signs: compare p^2 with 2 q^2
        s = 1 if self.p * self.p > 2 * self.q * self.q else -1
        return s if self.p > 0 else -s

def sec_extra(R, cfg):
    R.h("Sections 4.1, 4.2, 5, 7.4 and 8.4: additional exact checks")
    # proof of uniqueness in Theorem 4.1: C_m(y) = 2 T_m(1 + y/2) is monic with integer coefficients;
    # T_m(1-2a) = 0 for rational a only if a = 1/2
    M = 60
    C = [[2], [2, 1]]                                   # coefficients in y, from degree 0
    for m in range(2, M + 1):
        a1, a0 = C[-1], C[-2]
        nxt = [0] * (m + 1)
        for i, c in enumerate(a1):
            nxt[i] += 2 * c
            nxt[i + 1] += c
        for i, c in enumerate(a0):
            nxt[i] -= c
        C.append(nxt)
    ok_monic = all(C[m][-1] == 1 and len(C[m]) == m + 1 for m in range(1, M + 1))
    ok_eval = True
    for y in (Fraction(-1, 3), Fraction(-5, 7), Fraction(-2), Fraction(-7, 2)):
        x = 1 + y / 2
        T = [Fraction(1), x]
        for _ in range(M): T.append(2 * x * T[-1] - T[-2])
        ok_eval &= all(sum(c * y ** i for i, c in enumerate(C[m])) == 2 * T[m] for m in range(M + 1))
    R.check(f"Theorem 4.1 (uniqueness): C_m(y) = 2T_m(1 + y/2) is monic with integer coefficients in y (m <= {M})", ok_monic and ok_eval)
    bad = []
    for q in range(2, 61):
        for p in range(1, q):
            if math.gcd(p, q) != 1: continue
            a = Fraction(p, q); x = 1 - 2 * a
            T = [Fraction(1), x]
            for _ in range(M): T.append(2 * x * T[-1] - T[-2])
            for m in range(1, M + 1):
                if T[m] == 0 and a != Fraction(1, 2):
                    bad.append((a, m))
    R.check("Theorem 4.1 (uniqueness): T_m(1-2a) != 0 for every rational a in (0,1), a != 1/2 (den <= 60, m <= 60)", not bad, str(bad[:3]))
    # Sec. 4.2: C(k+i,2i)(4/N)^i -> x^(2i)/(2i)!, x = 2k/sqrt(N), at k = k_opt
    rows, errs = [], []
    for n in (12, 16, 20, 24):
        N = 2 ** n
        k = math.floor(math.pi / (4 * math.asin(2.0 ** (-n / 2))))
        x = 2 * k / math.sqrt(N)
        e = max(abs(float(comb(k + i, 2 * i) * Fraction(4, N) ** i) / (x ** (2 * i) / math.factorial(2 * i)) - 1)
                for i in range(1, 7))
        errs.append(e)
        rows.append([n, k, f"{x:.6f}", sci(e)])
    R.table("sec42_limit", ["n", "k_opt", "x = 2k/sqrt N", "max_i<=6 |ratio - 1|"], rows,
            "Sec. 4.2: C(k+i,2i)(4/N)^i / (x^(2i)/(2i)!) -> 1; x -> pi/2.")
    R.check("Sec. 4.2: the relative deviation decreases with n and x -> pi/2",
            all(errs[i] > errs[i + 1] for i in range(len(errs) - 1)) and abs(x - math.pi / 2) < 1e-3)
    # Sec. 5: a = (1 - cos(pi/4))/2 = (2 - sqrt 2)/4, exact arithmetic in Q(sqrt 2)
    c = QR2(0, Fraction(1, 2))                           # 1 - 2a = sqrt(2)/2 = cos(pi/4), hence theta = pi/4
    one_minus_a = QR2(Fraction(1, 2), Fraction(1, 4))    # 1 - a = (2 + sqrt 2)/4
    t = [QR2(1), 2 * c - 1]
    for _ in range(4): t.append(2 * c * t[-1] - t[-2])
    alpha = [QR2(1) - one_minus_a * tk * tk for tk in t]
    k42 = next(k for k in range(1, 5) if (t[k] + t[k + 1]).sign() <= 0)
    R.check("Sec. 5 (tie): a = (2 - sqrt 2)/4: alpha_1 = alpha_2 exactly, Corollary 4.2 returns 1, "
            "(4.3) returns floor(pi/(2 theta)) = 2 with theta = pi/4",
            alpha[1] == alpha[2] and k42 == 1 and (alpha[1] - alpha[0]).sign() > 0 and (alpha[2] - alpha[3]).sign() > 0)
    # Theorem 7.1 and Sec. 8.4: thresholds 2^51 and 2^53 for k_opt (Algorithm B)
    n51 = next(n for n in range(3, 400) if algorithm_B(Fraction(1, 2 ** n)) >= 2 ** 51)
    n53 = next(n for n in range(3, 400) if algorithm_B(Fraction(1, 2 ** n)) > 2 ** 53)
    R.text(f"k_opt reaches 2^51 at n = {n51} and exceeds 2^53 at n = {n53}.")
    R.check("Theorem 7.1: k_opt < 2^51 for n <= 100 (4uk << 1 at k = k_opt)", n51 > 100, f"n51 = {n51}")
    R.check("Sec. 8.4: k_opt exceeds 2^53 from n = 107", n53 == 107, f"n53 = {n53}")


ALL = ["identities", "paths", "extra", "table5", "arith", "table7", "table8", "table9", "algo", "table10", "digits", "fig1",
       "fig"]


NEED_MP = {"table5", "table8", "table10", "digits", "fig"}


def config(mode, seed):
    quick = dict(
        seed=seed, K_ident=20, n_random_a=2000, diao_q=30, diao_k=30,
        t5_K=[50, 100, 200], t5_rep_i=1, t5_rep_ii=3,
        t6_n=[10, 16, 20, 24, 30], t6_n_all=[10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30],
        t7_K=[10, 100, 1000, 10000], t7_rep=5,
        algoA_cv=22, n_rand_rat=60, algoA_time=[20, 24], algoB_n=[64, 128, 256, 512, 1024, 2048, 4096],
        t8_nmax=300, flint_nmax=300, digits_B=20000)
    full = dict(
        seed=seed, K_ident=30, n_random_a=50000, diao_q=60, diao_k=60,
        t5_K=[100, 200, 400, 800], t5_rep_i=3, t5_rep_ii=21,
        t6_n=[10, 16, 20, 24, 30, 36, 40], t6_n_all=list(range(8, 41, 2)),
        t7_K=[10, 100, 1000, 10000, 100000], t7_rep=21,
        algoA_cv=30, n_rand_rat=300, algoA_time=[20, 24, 28, 30, 32, 34],
        algoB_n=[64, 128, 256, 512, 1024, 2048, 4096],
        t8_nmax=2000, flint_nmax=2000, digits_B=400000)
    return quick if mode == "quick" else full


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["quick", "full"], default="quick")
    ap.add_argument("--only", default="", help="comma-separated subset of: " + ",".join(ALL))
    ap.add_argument("--out", default="results")
    ap.add_argument("--seed", type=int, default=12345)
    if IN_NOTEBOOK:
        args = ap.parse_args(["--mode", MODE, "--out", OUT, "--seed", str(SEED)] + (["--only", ONLY] if ONLY else []))
    else:
        args = ap.parse_args()
    cfg = config(args.mode, args.seed)
    todo = [s for s in ALL if not args.only or s in args.only.split(",")]
    R = Report(args.out)
    env = environment(args)
    R.text(f"# Reproduction report ({args.mode} mode)\n")
    R.text("```\n" + json.dumps({k: env[k] for k in ("python", "platform", "mpmath", "python_flint",
                                                      "git_commit", "script_sha256", "seed")}, indent=1) + "\n```")
    state = {}
    skipped = []
    t0 = time.perf_counter()
    for s in todo:
        ts = time.perf_counter()
        if mp is None and s in NEED_MP:
            R.text(f"\n## Section '{s}' SKIPPED: mpmath is not installed\n")
            skipped.append(s)
            continue
        if s == "identities":
            sec_identities(R, cfg)
        elif s == "paths":
            sec_paths(R, cfg)
        elif s == "extra":
            sec_extra(R, cfg)
        elif s == "table5":
            sec_table5(R, cfg)
        elif s == "arith":
            sec_arith(R, cfg)
        elif s == "table7":
            sec_table7(R, cfg)
        elif s == "table8":
            sec_table8(R, cfg, state)
        elif s == "table9":
            sec_table9(R, cfg)
        elif s == "algo":
            sec_algo(R, cfg)
        elif s == "table10":
            sec_table10(R, cfg, state)
        elif s == "digits":
            sec_digits(R, cfg)
        elif s == "fig1":
            sec_fig1(R, cfg)
        elif s == "fig":
            sec_fig(R, cfg, state)
        R.text(f"(section '{s}' took {time.perf_counter() - ts:.1f}s)")
    R.text(f"\nTotal wall time: {time.perf_counter() - t0:.1f}s")
    nfail = R.finish(env)
    if skipped:
        print("SKIPPED (mpmath missing): " + ", ".join(skipped))
    status = 1 if nfail else (2 if skipped else 0)
    if not IN_NOTEBOOK:
        sys.exit(status)
    import shutil
    zip_path = shutil.make_archive(args.out, "zip", args.out)
    print(f"\nFINAL STATUS: {status}  (0 = all checks passed, 1 = at least one check failed, "
          f"2 = sections skipped because mpmath is missing)")
    print(f"Results in '{args.out}/' and in the archive {zip_path}")
    try:                                   # on Colab, offer the archive for download
        from google.colab import files
        files.download(zip_path)
    except Exception:
        pass


if __name__ == "__main__":
    main()
