# Journal verification log (what was and was not verified)

Date of verification: 2026-12-23. All timing numbers below are **measured from article-level
received/accepted dates**, not taken from marketing pages. Raw outputs: `evidence/`.

## Method for acceptance timeline
* `tools/pubmed_timing.py`: PubMed `PubMedPubDate` history (`received` -> `accepted`) for the 300 most recent
  journal articles published 2024-2026 per journal.
* `tools/crossref_timing.py`: Crossref `assertion` fields (Springer/Wiley deposit these; **Elsevier and ACS do not**).
* Cross-check of the method: Springer's own page states J Cheminformatics median submission-to-acceptance = 131 d (2024);
  we measured 132 d (Crossref) and 136 d (PubMed). BMC Bioinformatics: 142 d vs 140 d.
* Limitations: (i) articles are sampled by publication date, so very slow papers still in production are slightly
  under-represented, equally for all journals; (ii) "received" is the original submission date (revision cycles are included,
  which is exactly the quantity the 72-day cap concerns); (iii) IEEE J Biomed Health Inform and J Comput Biol have no usable
  dates in PubMed; Elsevier ML journals not indexed in PubMed (Pattern Recognition, Knowledge-Based Systems, Information Fusion,
  Expert Systems with Applications) could **not** be measured -> acceptance timeline UNVERIFIED for those.

## Result
No journal measured with a median <= 72 days is Q1/high-IF. Only *Frontiers in Genetics* (median 69 d) is under 72 d, and it is
not a high-impact Q1 journal (not verified as Q1; rejected on impact/fit). Closest, scientifically relevant journals:
JCIM 85 d (32.6% of papers within 72 d), JCTC 86 d, CSBJ 91 d, Comput Biol Med 112 d. See `acceptance_timing_measured.csv`.

**The requested hard cap (<= 72 days to acceptance) cannot be satisfied by any journal with verified Q1/high-IF status in the
sample, and no journal can guarantee it because revision time depends on the authors and reviewers.** This requirement is
therefore reported as *not satisfiable*, and the strongest defensible alternative was chosen (see `selected_journal.md`).

## OUP "first decision" numbers are not acceptance times
OUP About pages state (2025): Briefings in Bioinformatics 8 d, Bioinformatics 23 d "median days from submission to first decision"
and the same value for "final decision". These include fast desk rejections, so they say nothing about acceptance time.
Measured submission-to-acceptance: Briefings in Bioinformatics 126 d, Bioinformatics 164 d.
OUP pages report 2025 IF: Briefings in Bioinformatics 7.3 (rank 4/85 Biochemical Research Methods; 6/67 Math & Comp Biology),
Bioinformatics 5.5 (7/67; 11/85). The pages give ranks, not quartile labels.

## JCR verification status (Clarivate JCR itself is not accessible from this environment)
| Item | Status |
|---|---|
| JCIM impact factor | UNVERIFIED against JCR. Wikipedia infobox: 6.4 (2025), unsourced; aggregators report ~6.4 (2025) and 5.46 (2024). ACS portfolio page gives only the portfolio median (5.5) |
| JCIM JCR quartile / category | UNVERIFIED (no source tied JCIM to a JCR category quartile) |
| JCIM ISSN | print 1549-9596, online 1549-960X (Crossref). Wikipedia lists web ISSN 1520-5142, which disagrees; Crossref value used |
| JCIM APC / article limits / data policy | UNVERIFIED (ACS pages not retrievable). A secondary source points to a 2021 data/software-sharing policy (Merz et al., JCIM editorial, doi 10.1021/acs.jcim.0c01389) - to be read before submission |
| Legitimacy | ACS is a major society publisher; JCIM is indexed in SCIE, Scopus, MEDLINE/PubMed (Wikipedia) |

## Partial verification of JCIM author guidelines (2026-12-24)
Source: researcher-resources.acs.org/publish/author_guidelines?coden=jcisd8 (page marked "Last updated: December 18, 2026"), fetched by a web-fetch helper that read about the first 40k of 80k characters verbatim and a model-written summary of the rest. The pubs.acs.org page returned 403 and the PDF version was not text-extractable. **Items below are therefore PARTLY verified; the submitting author must re-read the official page.**
* Articles: no word, page or figure limit found. Letters (about 3500 words incl. references; 75-word abstract), Application Notes (4000 words) and Viewpoints (2000 words) have limits. Title "preferably 12 words or fewer"; "an abstract of 3-4 sentences is required" for general submissions (summary). A TOC graphic is stated as required for Perspectives, Reviews and Viewpoints; not stated for Articles.
* ACS Research Data Policy Level 2: a Data Availability Statement is required at submission; code deposit rules point to an editorial (doi 10.1021/acs.jcim.0c01389), not read.
* AI tools cannot be authors; AI use for text must be disclosed in the Acknowledgments (substantial use in Methods); an ACS AI policy page exists and was not read (summary).
* Supporting Information: separate file, labelled "Supporting Information", placed before Acknowledgment and References. References may be in any style at submission if complete.
* Not found: impact factor, JCR quartile, article publishing charge, required section order.
Changes made in response: title shortened to 11 words; a 4-sentence abstract variant saved as `manuscript/abstract_short_4_sentences.txt`; "Acknowledgments and AI-use disclosure" section states that AI is not an author.
