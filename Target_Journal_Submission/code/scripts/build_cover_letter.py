"""Cover letter DOCX (numbers from results via manuscript_numbers)."""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from docx import Document
from docx.shared import Pt, Cm
from scripts.manuscript_numbers import compute, ROOT
import re
N = compute(); SUB = os.path.abspath(os.path.join(ROOT, ".."))
def R(t): return re.sub(r"\[\[([^\]]+)\]\]", lambda m: str(N[m.group(1)]), t)
d = Document(); s = d.sections[0]; s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2.54)
st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11.5)
P = lambda t, b=False: (lambda p: (p.add_run(R(t)).__setattr__("bold", b), p)[1])(d.add_paragraph())
P("[Date]"); P("The Editors\nJournal of Chemical Information and Modeling\nAmerican Chemical Society")
P("Re: Submission of an Article, \u201cDo Molecule-Level Confidence Intervals Overstate Certainty? Cluster-Aware Uncertainty for Model Evaluation on Chemical Benchmarks\u201d", True)
P("Dear Editors,")
P("We submit the above manuscript for consideration as an Article in the Journal of Chemical Information and Modeling.")
P("Machine-learning papers in chemistry routinely attach confidence intervals to test-set metrics by resampling molecules, which assumes that test molecules are independent. They are not: molecules come in chemical series and model errors are correlated within a series. "
  "We asked how much this matters for the intervals themselves, using a pre-specified Monte Carlo design with a known truth (the metric on the full held-out pool), [[n_datasets]] public datasets, five model families, five training seeds and 1000 test sets per cell.")
P("The main findings are: (1) nominal 95% molecule-bootstrap intervals for MAE covered the pool value in [[cov_mol_boot_20]]% of test sets of 20 scaffold clusters, and coverage did not improve with larger test sets; (2) cluster-aware intervals were consistently better (cluster bootstrap [[cov_clu_boot_20]]%, cluster-robust t [[cov_clu_cr_t_20]]%) but did not reach nominal coverage, a result that contradicts our own pre-specified hypothesis; "
  "(3) paired model comparisons are served better by cluster resampling ([[sec_dmae_clu_jack_t]]% for an exploratory jackknife); (4) the residual shortfall is mostly a downward-biased standard error and is worse where a few scaffolds carry much of the error; (5) in a post hoc negative control whose test molecules all have unique scaffolds, every interval was close to nominal ([[sg_scaffold_mol_boot]]% for the molecule bootstrap), so the problem is specific to test sets that contain several members of one series; (6) a replication on [[cf_n]] further ChEMBL datasets, specified in the pre-registration file before the data were retrieved, confirmed all four predictions (molecule bootstrap [[cf_cov_mol_boot]]%, cluster-robust t [[cf_cov_clu_cr_t]]%), and a half-width factor fixed on the original datasets gave [[cal_cr_20]]% coverage for the cluster-robust interval on the new datasets, at about [[cal_wratio_cr]] times the width of the molecule bootstrap; the same factors gave [[ki_cal_cr]]% on six Ki datasets and [[nm_nf_cr]]% for two further model families (SVR, ExtraTrees) on datasets not used to fit them (both pre-registered before data retrieval). We report the negative and post hoc elements openly.")
P("We want to be candid about the scope of the contribution. The statistical tools (design effects, cluster-robust variance, cluster bootstrap) are classical; we do not claim a new estimator. The contribution is a quantified, reproducible measurement on chemical benchmarks and a short reporting protocol. "
  "The study is complementary to recent JCIM work on method-comparison protocols and on evaluation under distribution shift, which we cite; to our knowledge, it is the first to examine the validity of test-set intervals when test molecules are clustered, although our literature search was not exhaustive.")
P("Limitations that we state in the paper include the idealised cluster-sampling estimand (real benchmarks are often fixed, deterministic splits), the use of scaffolds as a proxy for chemical series, 11 datasets, conventional fingerprint-based models only, and the post hoc origin of the jackknife and the calibration idea (both then tested on new data, though from the same data source and not blinded). Code, configuration, the pre-registration file and raw results accompany the submission.")
P("AI-use disclosure: the study design, code, analysis and first draft were produced by an autonomous AI research agent (Claude Code, Anthropic). The submitting author has [to confirm: reviewed and verified the work] and is responsible for its content. Please see the journal\u2019s policy on AI-assisted work; we will comply with any additional requirements.")
P("The manuscript has not been published and is not under consideration elsewhere [to be confirmed by the authors]. Conflicts of interest: [to be completed by the authors]. We have no suggestions of reviewers to exclude, and we do not suggest named reviewers.")
P("Sincerely,\n[Corresponding author name, affiliation, contact details]")
out = os.path.join(SUB, "manuscript", "cover_letter.docx"); os.makedirs(os.path.dirname(out), exist_ok=True); d.save(out); print("saved", out)
