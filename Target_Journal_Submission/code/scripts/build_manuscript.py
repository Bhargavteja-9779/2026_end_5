"""Build Final_Manuscript.docx from manuscript_text.py + results/ (numbers, tables, figures). Strict: an unresolved [[key]] or {{c:key}} raises."""
import os, re, sys, json, csv
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from scripts.manuscript_numbers import compute, ROOT
from scripts import manuscript_text as MT

SUB = os.path.abspath(os.path.join(ROOT, ".."))
RES = os.path.join(ROOT, "results"); FIG = os.path.join(RES, "figures"); TAB = os.path.join(RES, "tables")
N = compute()
if os.environ.get('FAKE_FRAC'):  # layout testing only; never used for deliverables
    for _t in ('f30', 'f70'):
        for _m in ('mol_boot', 'clu_boot', 'clu_cr_t', 'clu_jack_t'): N[f'{_t}_{_m}'] = 'XX'
        N[f'{_t}_pools'] = 'XX'
REFS = json.load(open(os.path.join(SUB, "supplementary", "references_crossref.json")))
ABBR = {"ash2025": "J. Chem. Inf. Model.", "fooladi2025": "J. Chem. Inf. Model.", "yang2019": "J. Chem. Inf. Model.", "pernot2020": "J. Chem. Phys.", "wu2018": "Chem. Sci.", "zdrazil2024": "Nucleic Acids Res.",
        "bemis1996": "J. Med. Chem.", "butina1999": "J. Chem. Inf. Comput. Sci.", "rogers2010": "J. Chem. Inf. Model.", "sheridan2013": "J. Chem. Inf. Model.", "mackinnon1985": "J. Econometrics",
        "cameron2015": "J. Human Resources", "fieldwelsh2007": "J. R. Stat. Soc. B", "dietterich1998": "Neural Comput.", "mcnemar1947": "Psychometrika", "landrum2024": "J. Chem. Inf. Model."}
MANUAL = {  # references without a DOI in the verified ledger (details from reference_ledger.csv)
    "bouthillier2021": "Bouthillier, X.; Delaunay, P.; Bronzi, M.; Trofimov, A.; Nichyporuk, B.; Szeto, J.; Mohammadi Sepahvand, N.; Raff, E.; Madan, K.; Voleti, V.; Ebrahimi Kahou, S.; Michalski, V.; Arbel, T.; Pal, C.; Varoquaux, G.; Vincent, P. Accounting for Variance in Machine Learning Benchmarks. <i>Proc. Mach. Learn. Syst.</i> <b>2021</b>, <i>3</i>.",
    "bell2002": "Bell, R. M.; McCaffrey, D. F. Bias Reduction in Standard Errors for Linear Regression with Multi-Stage Samples. <i>Surv. Methodol.</i> <b>2002</b>, <i>28</i> (2), 169&ndash;181.",
    "kish1965": "Kish, L. <i>Survey Sampling</i>; Wiley: New York, 1965.",
    "cochran1977": "Cochran, W. G. <i>Sampling Techniques</i>, 3rd ed.; Wiley: New York, 1977.",
    "pedregosa2011": "Pedregosa, F.; et al. Scikit-learn: Machine Learning in Python. <i>J. Mach. Learn. Res.</i> <b>2011</b>, <i>12</i>, 2825&ndash;2830.",
    "ke2017": "Ke, G.; Meng, Q.; Finley, T.; Wang, T.; Chen, W.; Ma, W.; Ye, Q.; Liu, T.-Y. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. <i>Adv. Neural Inf. Process. Syst.</i> <b>2017</b>, <i>30</i>, 3146&ndash;3154.",
    "holm1979": "Holm, S. A Simple Sequentially Rejective Multiple Test Procedure. <i>Scand. J. Stat.</i> <b>1979</b>, <i>6</i> (2), 65&ndash;70.",
}
def fmt_ref(k):
    if k in MANUAL: return MANUAL[k]
    r = REFS[k]; au = "; ".join(f"{f}, {''.join(x[0] + '. ' for x in g.replace('-', ' -').split() if x and x[0].isalpha()).strip()}" for f, g in r["authors"])
    pg = (r["page"] or "").replace("-", "&ndash;"); issue = f" ({r['issue']})" if r.get("issue") else ""
    return f"{au} {r['title']}. <i>{ABBR[k]}</i> <b>{r['year']}</b>, <i>{r['volume']}</i>{issue}, {pg}. https://doi.org/{r['doi']}"

ORDER = []
def cite_repl(m):
    nums = []
    for k in [x.strip() for x in m.group(1).split(",")]:
        if k not in ORDER: ORDER.append(k)
        nums.append(ORDER.index(k) + 1)
    return "\u2060<sup>" + ",".join(map(str, sorted(nums))) + "</sup>"
def resolve(t):
    t = re.sub(r"\{\{c:([^}]+)\}\}", cite_repl, t)
    def num(m):
        k = m.group(1)
        if k not in N: raise KeyError(f"unresolved number [[{k}]]")
        return str(N[k])
    return re.sub(r"\[\[([^\]]+)\]\]", num, t)

# ---------- docx helpers ----------
TAG = re.compile(r"(<i>|</i>|<b>|</b>|<sub>|</sub>|<sup>|</sup>)")
ENT = {"&ndash;": "\u2013", "&minus;": "\u2212", "&le;": "\u2264", "&ge;": "\u2265", "&rsquo;": "\u2019", "&lsquo;": "\u2018", "&plusmn;": "\u00b1", "&middot;": "\u00b7", "&times;": "\u00d7", "&alpha;": "\u03b1", "&theta;": "\u03b8",
       "&Sigma;": "\u03a3", "&radic;": "\u221a", "&isin;": "\u2208", "&#772;": "\u0304", "&rho;": "\u03c1", "&gt;": ">", "&lt;": "<", "&amp;": "&"}
def ent(t):
    for a, b in ENT.items(): t = t.replace(a, b)
    return t
def add_runs(par, text, size=None, base_bold=False):
    st = dict(i=False, b=base_bold, sub=False, sup=False)
    for tok in TAG.split(text):
        if tok in ("<i>", "</i>", "<b>", "</b>", "<sub>", "</sub>", "<sup>", "</sup>"):
            tag = tok.strip("</>"); st[tag] = not tok.startswith("</"); continue
        if not tok: continue
        r = par.add_run(ent(tok)); r.italic = st["i"]; r.bold = st["b"]; r.font.subscript = st["sub"]; r.font.superscript = st["sup"]
        if size: r.font.size = Pt(size)
def set_cell_border(cell, **kw):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn("w:tcBorders"))
    if b is None: b = OxmlElement("w:tcBorders"); tcPr.append(b)
    for edge, val in kw.items():
        el = OxmlElement(f"w:{edge}"); el.set(qn("w:val"), val); el.set(qn("w:sz"), "6"); el.set(qn("w:color"), "000000"); b.append(el)

doc = Document()
sec = doc.sections[0]; sec.page_width, sec.page_height = Cm(21.59), Cm(27.94); sec.left_margin = sec.right_margin = Cm(2.54); sec.top_margin = sec.bottom_margin = Cm(2.54)
stl = doc.styles["Normal"]; stl.font.name = "Times New Roman"; stl.font.size = Pt(12); stl.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
stl.paragraph_format.space_after = Pt(6); stl.paragraph_format.line_spacing = 2.0
for nm, sz in (("Heading 1", 13), ("Heading 2", 12)):
    h = doc.styles[nm]; h.font.name = "Times New Roman"; h.font.size = Pt(sz); h.font.bold = True; h.font.italic = (nm == "Heading 2"); h.font.color.rgb = RGBColor(0, 0, 0); h.paragraph_format.space_before = Pt(12); h.paragraph_format.space_after = Pt(6)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
# line numbers + page numbers
sp = sec._sectPr; ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); sp.append(ln)
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = fp.add_run()
for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if t: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
    else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
    r._r.append(e)

def para(text, style=None, align=None, size=None, spacing=None, bold=False):
    p = doc.add_paragraph(style=style)
    if align: p.alignment = align
    if spacing is not None: p.paragraph_format.line_spacing = spacing
    add_runs(p, resolve(text), size=size, base_bold=bold); return p

def df_table(df, caption, note, font=9):
    cap = para(caption, size=10, spacing=1.0); cap.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(df.columns)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, c in enumerate(df.columns):
        cell = t.rows[0].cells[j]; cell.text = ""; add_runs(cell.paragraphs[0], str(c), size=font, base_bold=True); set_cell_border(cell, top="single", bottom="single")
    for _, row in df.iterrows():
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""; cells[j].paragraphs[0].paragraph_format.line_spacing = 1.0; add_runs(cells[j].paragraphs[0], "" if (isinstance(v, float) and pd.isna(v)) else str(v), size=font)
    for c in t.rows[0].cells: c.paragraphs[0].paragraph_format.line_spacing = 1.0
    t.autofit = False; ncol = len(df.columns); first = 2.4 if str(df.columns[0]) == 'Hypothesis' else (3.6 if ncol > 3 else 5.0); rest = (15.0 - first) / max(ncol - 1, 1)
    for row in t.rows:
        for j, c in enumerate(row.cells): c.width = Cm(first if j == 0 else rest)
    for c in t.rows[-1].cells: set_cell_border(c, bottom="single")
    if note: para(note, size=9, spacing=1.0)
    doc.add_paragraph().paragraph_format.line_spacing = 1.0

def load_table(name):
    if name == "table_other_metrics":
        rows = []
        for lab, k in (("MAE (primary)", "mae"), ("RMSE", "mse"), ("Paired MAE difference (4 pairs)", "dmae")):
            rows.append([lab] + [N[f"sec_{k}_{m}"] for m in ("mol_boot", "clu_boot", "clu_cr_t", "clu_jack_t")])
        rows.append(["Spearman rho (150 test sets)", N["sp_mol"], N["sp_clu"], "&ndash;", "&ndash;"])
        return pd.DataFrame(rows, columns=["Metric", "Molecule bootstrap", "Cluster bootstrap", "Cluster-robust t", "Cluster jackknife (post hoc)"])
    if name == "table_negctl":
        rows = [[lab] + [N[f"sg_{ca}_{m}"] for m in ("mol_boot", "mol_t", "clu_boot", "clu_cr_t", "clu_jack_t")] + [N[f"sg_{ca}_deff"]] for lab, ca in (("Scaffold", "scaffold"), ("Butina d = 0.4", "butina_d04"), ("Butina d = 0.6", "butina_d06"))]
        return pd.DataFrame(rows, columns=["Analysis clusters", "Molecule bootstrap", "Molecule t", "Cluster bootstrap", "Cluster-robust t", "Cluster jackknife", "Median DEFF"])
    if name == "table_scorecard":
        return pd.DataFrame([[a, resolve(b), resolve(c)] for a, b, c in MT.SCORECARD], columns=["Hypothesis", "Pre-specified statement", "Outcome"])
    d = pd.read_csv(os.path.join(TAB, name + ".csv"), dtype=(str if name in ("table8_confirmatory", "table9_calibration", "table10_fixed_split", "table11_extension") else None))
    if name == "table1_datasets":
        d = d.drop(columns=["Raw"], errors="ignore"); d["Unique"] = d["Unique"].map(lambda x: f"{int(x):,}" if pd.notna(x) else ""); d["Scaffolds"] = d["Scaffolds"].map(lambda x: "" if pd.isna(x) else f"{int(x):,}")
        d["Singleton_frac"] = d["Singleton_frac"].map(lambda x: "" if pd.isna(x) else f"{x:.2f}"); d["Largest_frac"] = d["Largest_frac"].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
        d.columns = ["Dataset", "Unique molecules", "Analysed", "Scaffolds", "Singleton fraction", "Largest fraction"]
    if name == "table4_ablation": d.columns = ["Variant", "Coverage (%)", "Median width ratio"]; d["Coverage (%)"] = d["Coverage (%)"].map(lambda x: f"{x:.1f}"); d["Median width ratio"] = d["Median width ratio"].map(lambda x: f"{x:.2f}")
    if name == "table5_robustness":
        d = d.round(1)
        vals = []
        for c in d["Condition"]:
            if c == "sample=analyse=scaffold": vals.append(N["sec_mae_clu_jack_t"])
            elif c.startswith("10% label"): vals.append(N["rob_noise_scaffold_scaffold_clu_jack_t"])
            else:
                x, y = [g.replace("Butina d", "butina_d") for g in re.match(r"sample (.+) / analyse (.+)", c).groups()]; vals.append(N[f"rob_misspec_{x}_{y}_clu_jack_t"])
        d["Cluster jackknife (post hoc)"] = vals
    return d

figno = [0]
def add_fig(name, cap):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.line_spacing = 1.0; p.paragraph_format.keep_with_next = True
    w = 16.0 if name not in ("fig05_ablation", "fig07_error_analysis", "fig03_dataset_coverage_m20") else 15.5
    if name in ("fig04_design_effect", "fig09_deff_vs_structure"): w = 11.5
    p.add_run().add_picture(os.path.join(FIG, name + ".png"), width=Cm(w)); para(cap, size=10, spacing=1.0)

def trainfrac_block():
    if "f30_mol_boot" not in N or "f70_mol_boot" not in N: raise RuntimeError("training-fraction results missing")
    doc_text = ("<b>Training fraction.</b> Repeating the headline setting (MAE, m = 20) with 30% and 70% of scaffold clusters in training (full retraining, same five split seeds; [[f30_pools]] pools each) gave molecule-bootstrap coverage of [[f30_mol_boot]]% and [[f70_mol_boot]]%, "
                "cluster bootstrap [[f30_clu_boot]]% and [[f70_clu_boot]]%, cluster-robust t [[f30_clu_cr_t]]% and [[f70_clu_cr_t]]%, and jackknife [[f30_clu_jack_t]]% and [[f70_clu_jack_t]]%, against [[cov_mol_boot_20]]%, [[cov_clu_boot_20]]%, [[cov_clu_cr_t_20]]% and [[cov_clu_jack_t_20]]% at 50%. "
                "Because the pool shrinks as the training share grows, f = m/M rises and datasets with f above 0.10 drop out of the headline set; this experiment was added after the main analysis.")
    para(doc_text)

# ---------- assemble ----------
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.LEFT; t.paragraph_format.line_spacing = 1.0; add_runs(t, MT.TITLE, size=16, base_bold=True)
para("[Author names, affiliations and ORCID iDs to be supplied by the submitting author]", spacing=1.0)
para("<b>Abstract.</b> " + MT.ABSTRACT, spacing=1.5)
para("<b>Keywords:</b> " + MT.KEYWORDS, spacing=1.0)
for blk in MT.BLOCKS:
    k = blk[0]
    if k == "h1": doc.add_heading(ent(blk[1]), level=1)
    elif k == "h2": doc.add_heading(ent(blk[1]), level=2)
    elif k == "p": para(blk[1])
    elif k == "list":
        for it in blk[1]: p = para(it, style="List Bullet")
    elif k == "fig": add_fig(blk[1], blk[2])
    elif k == "table": df_table(load_table(blk[1]), blk[2], blk[3])
    elif k == "TRAINFRAC": trainfrac_block()
    if k == "table" and blk[1] == "table_scorecard": para(MT.NOT_DONE)
doc.add_heading("References", level=1)
for i, key in enumerate(ORDER, 1): p = para(f"({i}) " + fmt_ref(key), spacing=1.0); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)

# ---------- supporting information ----------
doc.add_page_break(); doc.add_heading("Supporting Information", level=1)
t3 = pd.read_csv(os.path.join(TAB, "table3_per_dataset_m20.csv")).round(2)
df_table(t3, "Table S1. Coverage (%) at 20 clusters per dataset (mean over models and seeds), median ICC and design effect, and median test-set size.", "")
df_table(pd.read_csv(os.path.join(TAB, "table6_mcnemar.csv")), "Table S2. Cell-level McNemar tests (275 cells; Holm correction). &lsquo;Cells where first method covers more&rsquo; counts cells where the first method had more discordant hits than the second.", "")
df_table(pd.read_csv(os.path.join(TAB, "table7_efficiency.csv")), "Table S3. Median computing time per test set (about 200 molecules, 20 clusters, 14 loss series, B = 500).", "")
add_fig("fig08_efficiency", "Figure S1. Computing time per test set.")
add_fig("fig09_deff_vs_structure", "Figure S2. Design effect at m = 20 versus mean scaffold-cluster size (dataset medians).")
add_fig("fig10_datasets", "Figure S3. Dataset overview: size after cleaning, singleton-scaffold fraction and largest-scaffold share.")
for blk in MT.SI_BLOCKS:
    if blk[0] == "h2": doc.add_heading(ent(blk[1]), level=2)
    elif blk[0] == "p": para(blk[1])
    elif blk[0] == "table": df_table(load_table(blk[1]), blk[2], blk[3])
    elif blk[0] == "fig": add_fig(blk[1], blk[2])
    elif blk[0] == "TRAINFRAC": trainfrac_block()
para("Further Supporting Information in the code package: PREREGISTRATION.md with SHA-256 and amendments; DATA_AUDIT.json; PROVENANCE.json (source URLs, SHA-256 of downloads); raw per-test-set results; the reference-verification ledger.", spacing=1.0)

open(os.path.join(SUB, "manuscript", "abstract_short_4_sentences.txt"), "w").write(re.sub(r"<[^>]+>", "", resolve(MT.ABSTRACT_SHORT)).replace("&ndash;", "-") + "\n")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SUB, "manuscript", "Final_Manuscript.docx")
os.makedirs(os.path.dirname(out), exist_ok=True); doc.save(out)
words = len(re.sub(r"\s+", " ", " ".join(p.text for p in doc.paragraphs)).split())
os.makedirs(os.path.join(SUB, "manuscript"), exist_ok=True); json.dump(dict(words_main_and_refs=words, n_refs=len(ORDER), refs=ORDER, numbers_used=len(N)), open(os.path.join(SUB, "manuscript", "build_info.json"), "w"), indent=1)
print("saved", out, "words:", words, "refs:", len(ORDER))
