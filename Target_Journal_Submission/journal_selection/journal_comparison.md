# Journal comparison (measured submission-to-acceptance times)

All timings below were **measured by us** from article-level received and accepted dates (PubMed history dates, or Crossref assertions for Springer/Wiley journals) for recent articles (2024-26). They are acceptance times, not first-decision times. Raw outputs are in `evidence/`; scripts are in `tools/`. Method check: Springer publishes a median of 131 d for J Cheminformatics (2024); we measured 132 d (Crossref) and 136 d (PubMed).

Limits: samples are recent articles only (survivorship: slow or rejected papers are not seen); medians vary year to year; Elsevier and ACS do not deposit dates in Crossref, so Elsevier journals not indexed in PubMed (Pattern Recognition, Knowledge-Based Systems, Information Fusion, Expert Systems with Applications) are **UNVERIFIED**. Impact factors and JCR quartiles could not be read from Clarivate here and are not tabulated.

User cap: final acceptance within 72 days. Column "<=72 d" is the share of measured papers accepted within 72 days.

| Journal | Source | n | Median days | IQR (days) | <=72 d |
|---|---|---|---|---|---|
| Front Genet | PubMed | 300 | 69 | 47-103 | 53.3% |
| J Chem Inf Model | PubMed | 298 | 85 | 64-113 | 32.6% |
| J Chem Theory Comput | PubMed | 300 | 86 | 67-108 | 30.3% |
| Comput Struct Biotechnol J | PubMed | 300 | 91 | 64-123 | 33.0% |
| Comput Biol Med | PubMed | 251 | 112 | 76-181 | 21.9% |
| Mol Inform | PubMed | 145 | 117 | 80-163 | 22.8% |
| Brief Funct Genomics | PubMed | 125 | 117 | 84-164 | 17.6% |
| J Am Med Inform Assoc | PubMed | 294 | 122 | 87-166 | 17.0% |
| Brief Bioinform | PubMed | 299 | 126 | 90-178 | 12.4% |
| Bioinform Adv | PubMed | 300 | 130 | 98-164 | 12.7% |
| Journal of Cheminformatics | Crossref | 433 | 132 | 102-174 | 7.2% |
| Scientific Reports | Crossref | 1927 | 132 | 97-188 | 11.2% |
| J Cheminform | PubMed | 299 | 136 | 107-174 | 5.0% |
| BMC Bioinformatics | PubMed | 298 | 140 | 99-221 | 10.7% |
| BMC Bioinformatics | Crossref | 827 | 142 | 98-223 | 10.9% |
| J Biomed Inform | PubMed | 300 | 147 | 116-187 | 3.0% |
| J Med Internet Res | PubMed | 297 | 147 | 92-207 | 17.5% |
| NAR Genom Bioinform | PubMed | 296 | 151.5 | 114-199 | 7.4% |
| Database (Oxford) | PubMed | 284 | 160 | 122-215 | 3.5% |
| Patterns (N Y) | PubMed | 222 | 161.5 | 124-205 | 1.8% |
| Bioinformatics | PubMed | 300 | 164 | 133-216 | 0.7% |
| PLoS One | PubMed | 293 | 173 | 128-251 | 4.4% |
| Sci Data | PubMed | 300 | 175.5 | 130-234 | 4.0% |
| Gigascience | PubMed | 291 | 177 | 130-232 | 8.2% |
| JMIR Med Inform | PubMed | 299 | 189 | 139-245 | 8.0% |
| Comput Methods Programs Biomed | PubMed | 300 | 194.5 | 143-257 | 3.0% |
| PLoS Comput Biol | PubMed | 273 | 196 | 147-274 | 0.4% |
| iScience | PubMed | 277 | 199 | 137-287 | 2.2% |
| Machine Learning | Crossref | 592 | 206 | 158-342 | 4.9% |
| Journal of Big Data | Crossref | 575 | 209 | 150-331 | 2.1% |
| Neural Netw | PubMed | 300 | 219.5 | 168-297 | 1.0% |
| Cell Rep Methods | PubMed | 300 | 220.5 | 168-307 | 1.3% |
| Med Image Anal | PubMed | 300 | 229.5 | 170-307 | 0.3% |
| Applied Intelligence | Crossref | 617 | 241 | 175-338 | 1.3% |
| Commun Biol | PubMed | 289 | 249 | 176-344 | 0.7% |
| Neural Computing and Applications | Crossref | 1902 | 266 | 183-368 | 1.4% |
| Artif Intell Med | PubMed | 300 | 270.5 | 168-380 | 1.0% |
| Statistics in Medicine | Crossref | 944 | 281 | 207-378 | 3.3% |
| Genomics Proteomics Bioinformatics | PubMed | 299 | 374 | 221-484 | 8.4% |
| IEEE J Biomed Health Inform | PubMed | 0 | nan | nan-nan | nan% |
| J Comput Biol | PubMed | 0 | nan | nan-nan | nan% |

## Reading the table
- **No journal with a Q1/high-impact profile and a median acceptance time of 72 d or less was found.** The only measured journal under 72 d (Frontiers in Genetics, 69 d) is not a high-impact methodological venue for this topic.
- Closest fits by topic: **J Chem Inf Model (85 d median; 32.6% of papers within 72 d)** and J Chem Theory Comput (86 d). JCIM is the best scope match for chemical-ML evaluation methodology.
- Oxford University Press journals measured (Bioinformatics 164 d, Briefings in Bioinformatics 126 d, Bioinformatics Advances 130 d, Database 160 d): all slower than the cap. OUP's published first-decision medians (e.g. 8-23 d) include fast rejections and must not be read as acceptance times.
- Not MDPI, not IEEE Access.

## Decision
Select JCIM, and state plainly that the 72-day cap is **not met at the median**; it is met for roughly one paper in three. See `selected_journal.md`.
