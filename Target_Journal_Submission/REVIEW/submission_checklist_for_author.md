# Submission checklist for the submitting author (items the AI agent cannot complete)

1. **Read the official JCIM author guidelines** (researcher-resources.acs.org, coden jcisd8) and the ACS AI policy; confirm Article requirements (abstract form: the guidelines mention a 3-4 sentence abstract, a short variant is in `manuscript/abstract_short_4_sentences.txt`; TOC graphic: `figures/TOC_graphic.png`; length).
2. **Verify journal metrics** (impact factor, JCR quartile, article publishing charge) in Clarivate JCR and ACS pages; nothing here is verified. The user's 72-day acceptance cap is waived by the user; JCIM's measured median to acceptance is 85 days.
3. **Authors:** names, affiliations, ORCID, corresponding author, funding, conflicts of interest, author contributions. AI tools cannot be authors.
4. **Archive** code and data in a public repository with a DOI (e.g. Zenodo), then add the DOI to "Data and Software Availability" and the README. Per-test-set arrays regenerate with the code.
5. **Verify the scientific content yourself**: re-run `python run_all.py --mode quick` and the tests (62), re-read the pre-registration amendments (1-7) and the post hoc labels.
6. **Length:** main text about 7,900 words (Robustness, Table S4 and Figure S4 are in the Supporting Information); trim (for example Robustness, the Amendment narrative) if the journal asks.
7. Confirm the ChEMBL release used (not recorded by the download script) and the AqSolDB provenance in `supplementary/PROVENANCE_aqsoldb.json`.
8. Check references against the ACS style guide.
9. Decide whether to mention the Zenodo/GitHub code in the cover letter and fill the cover-letter placeholders.
