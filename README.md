# Reproduction script for "Parametric polynomials for Grover's algorithm: arithmetic structure and numerical stability"

Claudio Tosti, Dea Maria Luigia Mango, Raffaele Cecere.

`reproduce_grover_polynomials.py` regenerates Tables 2-10, Figures 1-3 and the numerical
checks quoted in the text, including Algorithms A and B. Every exact or certified statement
is a PASS/FAIL line in `report.md`; measured quantities (floating-point errors, timings) are
reported in tables.

## Usage

From a terminal:

    pip install -r requirements.txt
    python reproduce_grover_polynomials.py --mode quick           # about half a minute
    python reproduce_grover_polynomials.py --mode full            # about 7 minutes
    python reproduce_grover_polynomials.py --only table8,table10  # a subset
    python reproduce_grover_polynomials.py --out results --seed 12345

In a notebook (Colab / Jupyter): paste the whole file into one cell, set `MODE`, `ONLY`,
`OUT` and `SEED` at the top, and run the cell. Missing packages are installed
automatically, and the output folder is also written as a zip archive.

The numbers in the paper correspond to `--mode full` with the default seed.

## Sections (`--only`)

| Section | Content |
|---|---|
| `identities` | Lemma 2.1 against an exact state-vector simulation; closed form (2.6), recurrence (2.5), quadratic invariant; Tables 2 and 3 |
| `paths` | Theorem 2.5 (paths of sojourns in the target: expansion, counts, bijection); Corollary 4.2; Table 4; scaled difference of Sec. 4.3; example a = 3/20 and Table 6; Appendix A |
| `extra` | proof of uniqueness in Theorem 4.1; limit of Sec. 4.2; tie for irrational a (Sec. 5); thresholds 2^51 (Theorem 7.1) and 2^53 (Sec. 8.4) |
| `table5` | Table 5; remainder of expansion (4.5); random-a check of Sec. 5 |
| `arith` | Theorem 6.1, Corollary 6.2, Theorem 6.3, Remark 6.4 |
| `table7` | Table 7: exact arithmetic, route (i) against route (ii) |
| `table8` | Table 8: float64 errors of the six schemes against a 70-digit reference; fixed-point identity of Sec. 7.1; bounds of Theorem 7.1; independent-rounding model; data of Figure 3 |
| `table9` | Table 9: float64 timings |
| `algo` | Algorithm A (first k >= 1 with D z_k + z_(k+1) <= 0, the integer form of Corollary 4.2) and Algorithm B: cross-validation and timings |
| `table10` | Table 10: certified comparison of the candidate formulas for k_opt, 3 <= n <= 2000 (k_opt certified with Arb, cross-checked with Algorithm B and mpmath) |
| `digits` | Sec. 8.4: exceptions to floor((pi/4) sqrt N) through the binary digits of pi and pi*sqrt(2) |
| `fig1` | Figure 1 (circuit diagram) |
| `fig` | Figures 2 and 3 |

## Outputs (in `--out`)

`report.md`, `results.json`, one CSV file per table, `environment.json` (Python, platform,
package versions, script checksum, mode, seed) and `fig1_grover_ideal.png`, `fig2.png`, `fig3.png`
if matplotlib is installed. The exit status is 0 if every check passes, 1 if a check fails, 2 if sections
were skipped because mpmath is missing.

## Reference output

`reference_output_full/` contains the complete output of `--mode full` (seed 12345) of this version of the
script, run on Google Colab on 17 November 2026 (Python 3.13.18, Linux x86-64, mpmath 1.3.0, python-flint 0.9.0;
see `environment.json` there). All 59 exact or certified checks pass.

## Notes

- **Exact and certified checks** must pass on any machine.
- **Floating-point errors (Table 8)** depend only on IEEE-754 binary64 arithmetic and were
  reproduced digit for digit on a second machine; the last digit of the difference-form row
  may still vary with the implementation of the arithmetic.
- **Timings (Tables 7 and 9, Algorithms A and B)** are machine dependent; they are reported,
  never asserted.
- **python-flint** provides Arb ball arithmetic, the certifier of k_opt in Table 10 (Sec. 8.4).
  Without it Table 10 uses Algorithm B as certifier and the report says so.
- **mpmath** is required by the sections `table5`, `table8`, `table10`, `digits` and `fig`.
- When the file is run from a notebook cell the script checksum cannot be computed and is
  recorded as not available.

## How to cite

If you use this code, please cite the paper and the archived version of the code:

- Claudio Tosti, Dea Maria Luigia Mango, Raffaele Cecere, "Parametric polynomials for Grover's algorithm: arithmetic structure and numerical stability", submitted to *Advances in Computational Science and Engineering*, 2026.
- Claudio Tosti, code for "Parametric polynomials for Grover's algorithm: arithmetic structure and numerical stability", version 1.0.0, Zenodo, 2026. The DOI of the archived version is given in the paper and on the Zenodo record of this release (linked from the Releases page of this repository).

Citation metadata are also in `CITATION.cff`.

## License

The code is released under the MIT License (see `LICENSE`).

## Contact

Claudio Tosti (corresponding author), claudio.tosti@marconibari.edu.it
