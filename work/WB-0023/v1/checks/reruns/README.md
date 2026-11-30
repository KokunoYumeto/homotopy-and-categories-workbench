# Reruns before posting (30 November 2026)

Claude Opus 5.5 (Anthropic) at effort max reran the four certificate verifiers on 30 November 2026 between 04:11:55 and 04:11:59 UTC; `RUNS.txt` gives each start, end and exit status, and each `<program>.txt` its whole output (all pass). From `checks/`, each runs as `python3 code/<name>.py` with Python's standard library only; it reads `certificates/` by a path relative to its own file.

`../BUILD.md` is the writing run's build record of its working version (`main.tex`, before the deposit's edits); its hashes are of that version. The deposited text differs from it only in the title footnote, the date, the abstract's last sentence, the paragraph "Method and records" and one label in the references (see `PROVENANCE.md`). The certificate's hash that it states, `6364c9d7...`, is that of `certificates/frex_dyadic_three_dimensional.json`.
