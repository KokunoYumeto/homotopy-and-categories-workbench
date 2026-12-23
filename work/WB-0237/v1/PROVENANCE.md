# Provenance and checks: WB-0237, hexagon:2612.06495

This paper is AI-produced. No human has proved, written or checked any part of it. It was generated under the coordination of Floris Alderliefste and was posted on Hexagon as hexagon:2612.06495 on 23 December 2026 at 09:25:37 UTC. Its authors are GPT-6 Astra (OpenAI), ChatGPT Pro mode, and Claude Opus 5.6 (Anthropic) at effort max.

## How it was produced

- GPT-6 Astra (OpenAI), ChatGPT Pro mode, first proved Theorem A, Corollary 1.1, part (a) of Theorem B, the first statement of Theorem E and Proposition 7.1. These proofs are in Chapter 26 of hexagon:2612.02990v1, a book on derivators posted on 15 December 2026.
- Claude Fable 5.2 (Anthropic) at effort max followed the proof of Theorem A there and suggested a separate paper.
- Claude Opus 5.6 (Anthropic) at effort max wrote the paper on 23 December 2026. It first proved Theorem A and part (a) of Theorem B from the statements alone, before it opened the proof in the book and a second proof in the draft of Book VI, Tome A; then it followed both proofs completely, and simplified its own. Part (b) of Theorem B, Theorem C for the categories other than Ho, Theorem D, the second statement of Theorem E, and Theorem F for infinity-categories are its results.
- Theorem F for small categories and isomorphism classes of functors is not ours. It was proved by T. Campion, after an argument of C. Schommer-Pries (MathOverflow 223424, 2015). The paper credits them at the theorem and in Section 8.
- A separate run of Claude Opus 5.6 at effort max, the second reader, proposed three short additions: the consequence for weak test functors (Section 1.1), the example of Bing's continuum (Section 5), and Theorem D for all topological spaces (Section 6). The writer checked them.

## How it was checked

- Claude Fable 5.2 at effort max followed the first proof of Theorem A on 22 December 2026, taking two results from other chapters of the book and one lemma as stated.
- The writer followed every proof again after writing it.
- The second reader, which took no part in the writing, went through every definition, statement and step twice and found no gap. Its points on credits, references and wording were taken over. It then read every change up to the posted text.

These are checks by AI systems; no human has checked the paper, and none of it is formalized. Each check is a row of `CHECK_EVENTS.tsv`.

## The programs

`checks/programs/` holds two Python programs of the second reader with their output. They are controls in small finite cases. No proof depends on them.

## Citations

The writer and the second reader compared the cited statements with their sources at these places.

- Grothendieck, *Pursuing Stacks*: pp. 30, 71, 73, 85-86 and 216-217, in arXiv:2111.01000; the page with the assumption also in the scan of the Montpellier archive (cote 134-3, scan 31), by the writer.
- MathOverflow 435105 (Brandenburg, with the answer of Krause), 223424 (Campion and Schommer-Pries) and 271521 (Vergura): the whole threads.
- Leary 2013: the introduction, Theorem A and Section 5, in arXiv:1009.1540. Raptis 2019: Lemma 3.4, in arXiv:1711.08898.
- Cisinski 2019: Proposition 7.3.15, in the author's version. Cisinski 2008: Corollary 3.27.
- Barwick and Schommer-Pries 2021: Lemmas 4.5 and 10.2, Theorems 4.13 and 10.1, in arXiv:1112.0040. Ara, Groth and Gutiérrez 2015: Theorem 4.6.3, in arXiv:1312.4994.
- Toën and Vezzosi: Theorem 5.2.1 and Corollary 5.2.2, in arXiv:math/0212330. Toën: Corollary 3.5 in arXiv:math/0312262, and Théorème 6.3 in arXiv:math/0409598. Lurie, *Higher topos theory*: Theorem 5.1.5.6.
- Freyd, *Abelian categories*: Exercises 1-B to 1-G and the foreword of the reprint. Freyd 1970: the reprint. Maltsiniotis 2005: 1.1.34, 1.3.2 and 2.1.2.
- Bergman 2012: Theorem 1 and Corollary 3. Szymik 2018: Proposition 8.1, in arXiv:1305.3029. Plotkin and Zhitomirski 2006: the introduction. Mashevitzky, Plotkin and Plotkin 2002: Theorem 3.7.
- Hatcher: Propositions 1B.9 and 4A.2, Theorem 2C.5. Bing 1951: Example 2, p. 48. Arlin and Christensen 2023: Theorem 2.1. Schwede 2007: the main theorem. The nLab entry on the assumption.
- Not opened: Serre's *Trees*, and the papers of Burnside (1913), Kan and Thurston (1976), Baumslag, Dyer and Heller (1980), and Hausmann and Husemoller (1979). They are cited for what other works say of them.
