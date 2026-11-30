# Build

Engine: pdfLaTeX (TeX Live), with standard packages.

From this directory run:

```sh
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

No external bibliography program or local style is required.
The bibliography is embedded in `main.tex`.

The main coefficient theorem is proved symbolically in Section 5 by Fourier
generators, compatible polynomial marginals, and a finite noncommutative
support-restoring product. It does not depend on the finite certificates.

The exact finite certificate is checked from the workbench root by:

```sh
python3 code/check_frex_natural_order_certificate.py
python3 code/check_frex_evaluation_code_obstruction.py
python3 code/check_frex_repeated_code_certificate.py
python3 code/check_frex_dyadic_three_dimensional.py
```

Expected output:

```text
PASS: 5040 reference orders, 30 isomorphism types; minimum masses 1 (8 types), 2 (22 types).
PASS: all integer marginal equations and all 22 parity lower-bound certificates.
PASS: characteristic-three code obstruction for all 5040 coordinate orders.
PASS: the three four-point indicators sum to one over the integers in every case.
SCOPE: fixed full-dual evaluation code only; no assertion of category nonexactness.
PASS: 371 codes, multiplicity 1, mass 12; all seven exact word marginals agree.
PASS: 690 codes, multiplicity 2, mass 784; all seven exact word marginals agree.
PASS: 784 - 65*12 = 4; the combined compatible code measure normalizes over Z[1/2].
SCOPE: reference order 1<2<3<4<5<6<7 only; categorical lifting is proved separately in the manuscript.
PASS: all 5040 reference orders covered by thirty disjoint GL3(F2) orbits.
PASS: every integer code measure has mass16 and all seven plane-word marginals agree.
PASS: every code repeats each nonzero functional once or twice; all Bezout mass identities hold.
Supports range from 806 to 1389 codes.
SCOPE: target dimension at most three; categorical lifting is proved separately.
```

Regenerating the witnesses additionally requires SymPy 1.14:

```sh
python3 code/frex_natural_order_obstructions.py
```

The exploratory dimension-four and fixed-code programs require NumPy.
The optional dual-natural-code normal-form experiment also requires
python-flint. They are route tests; the paper's finite certificate results use
only the four standard-library checkers above. The final repeated-code certificate
can be rebuilt from the exact intermediate integer vectors with
`python3 code/build_frex_dyadic_certificate.py`; regenerating those vectors
uses `frex_repeated_code_batch.py` and python-flint.

The final combined certificate is stored as minified JSON, with exactly the
same parsed data as the initially checked indented file. Its current SHA-256 is
`6364c9d7cf0ac65eff53983c3a3a1ffb3af36c8887e54ca28e83b954fc1d4512`.
The standalone checker was rerun successfully after minification.

The returned project was copied to a fresh directory and built twice on
27 November 2026 after all mathematical additions, most recently the elementary
fixed-base exactness transport proposition. The current build produces twenty-five
pages, with no overfull boxes, unresolved references or remaining rerun warning.
The prior complete manuscript had full expert and newcomer readings and a visual
inspection of all twenty-four pages. The changes since the full reading consist of one inserted proposition and proof
and one later one-word prose correction; restoring that word and deleting the
inserted block recovers the prior source byte for byte.
The entire insertion received both expert and newcomer readings. After the insertion, identically rendered pages 1–10 were pixel-identical and
every changed page 11–25 was visually inspected. The later one-word correction
changed only page 3, which was separately inspected; all other pages remained
pixel-identical. The included PDF is byte-identical to the fresh-build copy.
Exact scopes and current source/PDF hashes are recorded in the accompanying
whole-manuscript review.

Current main.tex SHA-256: `67f95741ffe8d47ba45e3c3af1206649f05451fa3f49661758fded56aaad63f0`.
Current main.pdf SHA-256: `e543001a153033965df348fce19c42aac2c01ad18faf617827738b85588ee804`.
