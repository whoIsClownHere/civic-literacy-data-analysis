"""Build data/processed/analysis_data.xlsx, the single file every notebook reads.

One row per survey participant (87). Contains:
  - study design (recruitment group, Path, which summary version was read first)
  - the survey answers, minus the questions marked as not valid
  - one set of argument codes per topic, plus the civic-literacy measures
      cellphone: Final Code (Ryan + Billie) for Credit, Audrey for Paid
      SAVE Act:  Eden

Run from the repository root:  python scripts/build_analysis_data.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl.styles import Font

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed" / "analysis_data.xlsx"

SURVEY = RAW / "survey" / "CompleteDataWithDemographics_Cleaned.xlsx"
CELL_FINAL = RAW / "coding" / "cellphone" / "Cellphone Ban Final Coding.xlsx"
CELL_AUDREY = RAW / "coding" / "cellphone" / "Cellphone Ban Paid Participants Coding_Audrey - Sheet1.csv"
SAVE_EDEN = RAW / "coding" / "save_act" / "SAVE Act Coding_Eden - Sheet1.csv"

# Survey questions that are not valid and are left out
REMOVED_QUESTIONS = [
    # direct comparisons of the two summaries (5 per topic)
    "After reading both summaries, which do you find more credible?",
    "If you don't feel either summary is credible, please expand on why.",
    "Which summary did you find more engaging?",
    "Which of the summaries had better quality?",
    "Which summary did you feel was more representative",
    # opinions before / opinion change, SAVE affected groups
    "SAVE ACT - What were your opinions on the Save Act before today?",
    "SAVE ACT - How did your opinions on the Save Act change based on what you learned today?",
    "SAVE ACT - Are there any groups of people you can think of who may be adversely or disproportionately affected",
    "Cell Phone - If yes, what were your opinions on cellphone bans in schools before today?",
    "Cell Phone - How did your opinions on cellphone bans in schools change based on what you learned today?",
]
N_REMOVED = 15

# Rubric categories, in the column order used by every coding file: (side, name, keyword in the source column)
CELL_CATS = [
    ("Pro", "Prevent Distraction", "distraction"), ("Pro", "Promote Mental Health", "mental health"),
    ("Pro", "Classroom Management", "classroom management"), ("Pro", "Promote Social Connection", "social connection"),
    ("Pro", "Safety", "safety"), ("Pro", "Other Valid", "other valid"), ("Pro", "Invalid", "invalid"),
    ("Con", "Safety", "safety"), ("Con", "Reduced Student Freedoms", "student freedom"),
    ("Con", "Reduced School Freedoms", "school freedom"), ("Con", "Social Isolation", "social isolation"),
    ("Con", "Responsible Device Use", "responsible device"), ("Con", "Administrative Burden", "administrative"),
    ("Con", "Low Student Morale", "morale"), ("Con", "Classroom Cellphone Benefits", "benefits"),
    ("Con", "Other Valid", "other valid"), ("Con", "Invalid", "invalid"),
]
SAVE_CATS = [
    ("Pro", "Election Integrity", "integrity"), ("Pro", "Accountability", "accountability"),
    ("Pro", "Public Confidence in Elections", "confidence"), ("Pro", "Other Valid", "other valid"),
    ("Pro", "Invalid", "invalid"),
    ("Con", "Voting Disenfranchisement", "disenfranchisement"), ("Con", "Lack of Serious Problem", "serious problem"),
    ("Con", "Unequal Burden", "unequal"), ("Con", "Administrative Burden", "administrative"),
    ("Con", "Other Valid", "other valid"), ("Con", "Invalid", "invalid"),
]

# Which summary version each Path read first (derived from the data; see README)
SAVE_FIRST = {"A(1->4)": "Balanced", "B(2->3)": "Sensational", "C(3->2)": "Sensational", "D(4->1)": "Balanced"}
CELL_FIRST = {"A(1->4)": "Sensational", "B(2->3)": "Balanced", "C(3->2)": "Balanced", "D(4->1)": "Sensational"}
FIRST_TOPIC = {"A(1->4)": "SAVE Act", "B(2->3)": "SAVE Act", "C(3->2)": "Cellphone", "D(4->1)": "Cellphone"}


def norm(text):
    """Response text -> matching key (lowercase letters and digits only)."""
    return "" if pd.isna(text) else re.sub(r"[^a-z0-9]", "", str(text).lower())


def to_code(value):
    """'1', '1.0', '1 - note' -> 1; '0' -> 0; blank or 'DIS' -> missing. (Rule: if a cell has a number, use it.)"""
    m = re.match(r"^\s*([01])", "" if pd.isna(value) else str(value))
    return int(m.group(1)) if m else np.nan


def read_codes(path, cats, first_col, prefix):
    """One coder block -> DataFrame indexed by Participant ID with 0/1 columns '<prefix> - Pro/Con - <name>'."""
    raw = pd.read_excel(path, dtype=str) if path.suffix == ".xlsx" else pd.read_csv(path, dtype=str)
    src = list(raw.columns[first_col:first_col + len(cats)])
    for (side, name, key), col in zip(cats, src):
        assert key in col.lower() and ("proponent" if side == "Pro" else "opponent") in col.lower(), \
            f"{path.name}: '{col}' is not {side} {name}"
    out = pd.DataFrame({f"{prefix} - {side} - {name}": raw[col].map(to_code).values
                        for (side, name, _), col in zip(cats, src)},
                       index=pd.Index(raw.iloc[:, 0].str.strip(), name="Participant ID"))
    return out, raw.iloc[:, 1].map(norm).set_axis(out.index)


def civic_measures(code, prefix):
    """Civic-literacy measures from 0/1 category codes (blank if any code is missing)."""
    cols = [c for c in code.columns if c.startswith(f"{prefix} Code - ")]
    pro = [c for c in cols if " - Pro - " in c and not c.endswith("Invalid")]
    con = [c for c in cols if " - Con - " in c and not c.endswith("Invalid")]
    m = pd.DataFrame(index=code.index)
    m[f"{prefix} Supporter Arguments"] = code[pro].sum(axis=1)
    m[f"{prefix} Opponent Arguments"] = code[con].sum(axis=1)
    m[f"{prefix} Total Arguments"] = m.sum(axis=1)
    m[f"{prefix} Two-Sided Score"] = m[[f"{prefix} Supporter Arguments", f"{prefix} Opponent Arguments"]].min(axis=1)
    m[f"{prefix} Both Sides Covered"] = (m[f"{prefix} Supporter Arguments"] > 0) & (m[f"{prefix} Opponent Arguments"] > 0)
    return m.astype(object).where(code[cols].notna().all(axis=1), np.nan)


# ---------------------------------------------------------------- survey
survey = pd.read_excel(SURVEY)
removed = [c for c in survey.columns if any(q in c for q in REMOVED_QUESTIONS)]
assert len(removed) == N_REMOVED, removed
survey = survey.drop(columns=removed)
Q_CELL = next(c for c in survey.columns if c.startswith("Cell Phone - Now that"))
Q_SAVE = next(c for c in survey.columns if c.startswith("SAVE ACT - Now that"))

# ---------------------------------------------------------------- coding files
cell_final, cell_final_keys = read_codes(CELL_FINAL, CELL_CATS, 36, "Cell Code")   # Final Code block
cell_audrey, cell_audrey_keys = read_codes(CELL_AUDREY, CELL_CATS, 2, "Cell Code")
save_eden, save_eden_keys = read_codes(SAVE_EDEN, SAVE_CATS, 2, "SAVE Code")
assert not set(cell_final.index) & set(cell_audrey.index)

# ---------------------------------------------------------------- participant IDs (survey has none: match by answer text)
def ids_from(keys, topic_question):
    lookup = {k: pid for pid, k in keys.items() if k}
    return survey[topic_question].map(norm).map(lookup)


links = pd.DataFrame({"cell_final": ids_from(cell_final_keys, Q_CELL), "cell_audrey": ids_from(cell_audrey_keys, Q_CELL),
                      "save_eden": ids_from(save_eden_keys, Q_SAVE)})
assert not links.apply(lambda r: r.dropna().nunique() > 1, axis=1).any(), "Coding files disagree on a participant ID"
survey["Participant ID"] = links.bfill(axis=1).iloc[:, 0]
assert survey["Participant ID"].notna().all() and survey["Participant ID"].is_unique

# ---------------------------------------------------------------- analysis codes
cell_code = pd.concat([cell_final, cell_audrey])
cell_code["Cell Code Source"] = np.where(
    cell_code.index.isin(cell_final.index),
    np.where(cell_final.reindex(cell_code.index).notna().all(axis=1), "Final (Ryan + Billie)", "Unresolved (Ryan + Billie)"),
    "Audrey")

save_code = save_eden.copy()
save_code["SAVE Code Source"] = np.where(save_code.notna().all(axis=1), "Eden", "Incomplete")
no_answer = survey.loc[survey[Q_SAVE].isna(), "Participant ID"]          # blank answer = no score, not zero
save_code.loc[save_code.index.isin(no_answer), save_code.columns[:-1]] = np.nan
save_code.loc[save_code.index.isin(no_answer), "SAVE Code Source"] = "No answer"

# ---------------------------------------------------------------- assemble (survey participants only)
design = pd.DataFrame({
    "Participant ID": survey["Participant ID"],
    "Category": survey["Category"],
    "Path": survey["Path"],
    "First Topic": survey["Path"].map(FIRST_TOPIC),
    "SAVE First Version": survey["Path"].map(SAVE_FIRST),
    "Cell First Version": survey["Path"].map(CELL_FIRST),
})
answers = survey.drop(columns=["Participant ID", "Category", "Path"])
data = pd.concat([design, answers], axis=1).set_index("Participant ID")
for block in [cell_code, civic_measures(cell_code, "Cell"), save_code, civic_measures(save_code, "SAVE")]:
    data = data.join(block, how="left")
data = data.reset_index()

not_in_survey = sorted((set(cell_code.index) | set(save_code.index)) - set(data["Participant ID"]))

# ---------------------------------------------------------------- codebook
MEASURES = {
    "Supporter Arguments": "Valid proponent categories mentioned",
    "Opponent Arguments": "Valid opponent categories mentioned",
    "Total Arguments": "Supporter + Opponent",
    "Two-Sided Score": "min(Supporter, Opponent): depth on the weaker side",
    "Both Sides Covered": "At least one valid argument for each side",
}


def describe(col):
    topic = "SAVE Act" if col.startswith("SAVE") else "Cellphone"
    if col in design.columns:
        return "Design", {
            "Participant ID": "ID from the coding files (numeric = Credit, P# = Paid)",
            "Category": "Recruitment: Credit (course credit) or Paid",
            "Path": "Presentation order group A/B/C/D",
            "First Topic": "Topic shown first",
            "SAVE First Version": "SAVE Act summary read first (Balanced / Sensational); ratings and open answers refer to it",
            "Cell First Version": "Cellphone summary read first (Balanced / Sensational); ratings and open answers refer to it",
        }[col]
    if col.endswith("Code Source"):
        return f"{topic} coding", "Which coder the codes come from; blanks for 'Unresolved', 'Incomplete', 'No answer'"
    if " Code - " in col:
        who = "Eden" if topic == "SAVE Act" else "Final Code for Credit, Audrey for Paid"
        return f"{topic} coding", f"1 = argument mentioned, 0 = not ({who})"
    if col.split(" ", 1)[-1] in MEASURES:
        return f"Civic literacy ({topic})", MEASURES[col.split(" ", 1)[1]]
    return "Survey", "Survey question (original wording)"


codebook = pd.DataFrame([(c, *describe(c)) for c in data.columns], columns=["Column", "Group", "Description"])

# ---------------------------------------------------------------- write
OUT.parent.mkdir(parents=True, exist_ok=True)
with pd.ExcelWriter(OUT, engine="openpyxl") as xl:
    data.to_excel(xl, sheet_name="data", index=False)
    codebook.to_excel(xl, sheet_name="codebook", index=False)
    for name, width in [("data", 18), ("codebook", 60)]:
        ws = xl.sheets[name]
        ws.freeze_panes = "B2"
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for col_cells in ws.columns:
            ws.column_dimensions[col_cells[0].column_letter].width = width

print(f"Wrote {OUT.relative_to(ROOT)}: {data.shape[0]} participants x {data.shape[1]} columns")
print("Cellphone codes:", data["Cell Code Source"].value_counts(dropna=False).to_dict())
print("SAVE Act codes: ", data["SAVE Code Source"].fillna("Not coded").value_counts().to_dict())
print("Coded but not in the survey (left out):", not_in_survey)
