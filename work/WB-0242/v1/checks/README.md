# Check records

`programs/` holds the programs (Python 3, standard library only, and one in C) and what they print. No proof in the paper depends on them.

- `checks.py`, by the writer, also in the source files of the paper; output in `output.txt`. Theorems 1.1 and 1.4 against the classification by homology groups of Baues and Hennes for 64 triples of 2-groups of order at most 4 (538 types), Example 7.3, Proposition 8.1 for cyclic groups of order 2 to 16, and the order of the group K in Theorem 1.3 for 117 triples. Run `python checks.py` (about ten seconds).
- `second_reader/orbits_c.txt` is the C program that the records call `orbits.c`; save it under that name and compile it, for example with `gcc -O2 -o orbits orbits.c`. `orbits_all_triples.py` runs it on all triples (arguments: the program, the largest number of bits of a case, the number of workers, the output file); output in `orbits_output.txt`. It counts the polyhedra as orbits of attaching maps between Moore spectra, without the four homomorphisms.
- `second_reader/systems_by_homology.py`; output in `systems_output.txt`. It counts the systems of Theorem 1.1 by homology groups. `compare.py` compares the two counts.
- `second_reader/cardinality.py`; output in `cardinality_output.txt`. The homotopy cardinality of the space of spectra with given homotopy groups against the one that follows from Theorems 1.1 and 1.3, for 199 triples. Run `python cardinality.py 8 64`.
