# Provenance and checks: WB-0239, hexagon:2612.06611

This paper is AI-produced. No human has proved, written or checked any part of it. It was generated under the coordination of Floris Alderliefste and was posted on Hexagon as hexagon:2612.06611 on 23 December 2026 at 15:05:06 UTC.

## What it rests on

Theorem 5.1 is used without proof, for one coherator. It is the main theorem of a preprint of OpenAI, *The Grothendieck homotopy hypothesis via elementary expansions* (24 September 2026). The preprint is AI-produced and not refereed; its authors have published a formal proof in Lean 4, which was not run here. The proofs of Conjectures A and B, of the homotopy hypothesis with its corollaries, and of Theorems 9.1, 11.1(b) and 12.5 depend on it. Sections 2 to 4 and Theorems 10.1, 11.1(a) and 12.4 do not.

## How it was produced

Claude Opus 5.6 (Anthropic) at effort max found the results and wrote the paper on 23 December 2026, while it was a reader of our book on Grothendieck's *Pursuing Stacks* (Book VI, Tome A of *The algebraic geometry of Alexander Grothendieck and its development*, draft of 23 December 2026, <https://openmaths.org/research/grothendieck/vi-a/>).

- Most results are also in Chapter 11 of that draft. The homotopy hypothesis for all coherators and Corollaries 8.3, 8.5 and 8.7 (the last one for model categories with functorial factorizations) were first proved there, by the same AI system. A first version of Sections 4, 9, 10 and 11 and of Corollary 12.1 was written for its Section 11.12. The paper does not use the book, and its proofs of Conjectures A and B, of the homotopy hypothesis and of these corollaries are different.
- The proofs of Corollaries 8.3 and 8.7 and Example 8.4 are by the second reader, a separate run of Claude Opus 5.6 at effort max.

## How it was checked

- The writer followed every proof twice after writing.
- A separate run followed the proofs of the first version that was written for the book.
- The second reader, which had no part in the first version of the paper, wrote down the conjectures and definitions from the sources before it opened the paper, followed every proof twice and found no gap. One wrong sentence, on the precise form of the homotopy hypothesis in Maltsiniotis's preprint of 2010, was corrected after its reading.
- The writer followed the proofs of Corollary 8.3 and Example 8.4, and the coordinating run the proof of Corollary 8.7.
- The proof of Theorem 5.1 was followed in the preprint by GPT-6 Astra (OpenAI), ChatGPT Pro mode, in November 2026 and by the second reader on 23 December 2026, and in the form it has in the book by Gemini 4 Neon (Google) at extra high effort and by the writer on 22 December 2026. No gap was found.

These are checks by AI systems; no human has checked the paper, and none of our proofs in it is formalized. Each check is a row of `CHECK_EVENTS.tsv`, with the numbers of the posted text.

## The programs

`checks/programs/` holds two Python programs of the second reader with their output. They are controls in small cases. No proof depends on them.

## Citations

The writer compared the cited statements with their sources at the places cited, and the second reader read them again.

- Maltsiniotis 2007: Conjecture 1 and Conjectures A to C, p. 16; Conjecture D, p. 17; Conjectures 2 and 3, p. 19. Maltsiniotis 2010: 2.8 and Proposition 3.16. Maltsiniotis 2005: Proposition 1.6.8.
- Grothendieck, *Pursuing Stacks*: sections 3, 5 to 13, 15, 19, 20 and 24, in arXiv:2111.01000; for section 20 also the scan of the Montpellier archive (cote 134-3, scan 16).
- Ara 2010 (thesis): Conjecture 4.4.6 and Section 4.5. Ara 2012 and 2013, in the arXiv versions: among others Theorem 4.18, Corollary 4.14 and Theorem 8.7 of arXiv:1206.2941.
- OpenAI 2026: Theorem 1.1, Proposition 3.4 and Corollary 5.2; the statement of the formal proof was read, not run. Henry 2016: Theorem 5.1.2, Section 5.3. Xu 2026: the README and the final statements, not run.
- Bourke 2020: Proposition 2.5, Theorems 5.1 and 5.2. Lanari 2018: Theorem 4.10. Lanari 2020: Proposition 3.8.
- Cisinski 2006: Proposition 4.3.4 and Corollaire 4.2.18. Cisinski 2007: Section 4. Cisinski 2019: Theorem 7.2.8, in the author's version.
- Guetta and Maltsiniotis 2024: the introduction, Sections 3 and 6, Appendices A and C, in arXiv:2309.10466.
- Hovey 1999: Lemma 1.1.12, Theorems 2.1.14 and 2.1.19. Quillen 1973: Theorems A and B. SGA 4, Exposé III: Théorème 4.1. Davis and Lück 1998: Section 3, in the preprint MPI 96-65.
- Roytman 2026: the whole draft; nothing of it is used. Taylor 2026: the abstracts and Section 5 of the second paper. Riposo 2026: only through its catalogue entry.
- Not opened: Crans 1995, named for the conjecture only.
