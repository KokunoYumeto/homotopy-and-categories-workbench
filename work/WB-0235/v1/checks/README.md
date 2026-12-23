# Check records

`programs/` holds two programs (Python 3, standard library only, exact arithmetic) and what they print.

- `low_weight_checks.py`, by the writer of the paper: the binomial identities of Section 3; the cohomology of the forms of weight at most 3 on a triangulated projective plane, a 2-sphere and a circle over F_2 and F_3, with the products of Section 2; the automorphism of Example 6.2. Run: `python low_weight_checks.py`.
- `third_reader_integral_check.py`, by the third reader, written separately: the cohomology of the forms of weight at most 4 on the 6-vertex projective plane and on the boundary of the tetrahedron over the integers, torsion included, by Smith normal forms; the binomial identities; the coefficients of Example 6.2. Run: `python third_reader_integral_check.py`.

No proof in the paper depends on them.
