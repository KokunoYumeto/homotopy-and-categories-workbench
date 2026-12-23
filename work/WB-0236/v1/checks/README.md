# Check records

`programs/` holds four programs (Python 3) and what they print. `small_checks.py` needs numpy; the others use the standard library only.

- `small_checks.py`, by the writer of the paper: the identities for even graphs behind Lemma 2.1, Proposition 2.3 and Remark 2.4, the group of Section 4, and Lemma 5.1, in small finite cases.
- `section3_writer_check.py`, by the writer: a step of Lemma 3.1 and the compatibility behind Proposition 3.2, on random finite posets.
- `second_reader_tests.py`, by the second reader: Lemma 2.1, formula (2.4), the conjugacy classes of Section 4, and the systems of Section 3, in finite cases.
- `second_reader_directed_sets.py`, by the second reader: the example of Section 3 in the form of a group, on random finite posets.

Run each as `python NAME.py`. The comments in `small_checks.py` and `second_reader_tests.py` use the numbers of an earlier text: Section 3 there is now Section 4, and Lemma 4.1 is now Lemma 5.1.

No proof in the paper depends on them.

Internal run identifiers were taken out of the introductory comments. In: `programs/second_reader_directed_sets.py`, `programs/second_reader_tests.py`.
