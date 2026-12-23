# Check records

`programs/` holds two programs of the second reader (Python 3, standard library only) and what they print.

- `words.py`: the words of Proposition 2.6 in two letters up to length 13 and with two coefficients up to length 8, those of Section 2.6 up to length 10, and Lemma 2.5 up to length 8. Run: `python words.py 13 8 10 8` (about two minutes).
- `arrow.py`: the categories of Section 8 with two non-isomorphic objects and at most 3, 3, 2 and 2 arrows in the four sets, and their classes of endofunctors. Run: `python arrow.py 3 3 2 2`.

No proof in the paper depends on them.
