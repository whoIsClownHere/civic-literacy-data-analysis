# Civic Literacy & AI News Summaries

Does the *style* of an AI-generated news summary — **balanced** vs. **sensational** — change how well students understand a political issue?

Students read AI-written summaries on two topics, then answered questions about them. We measure **civic literacy** as a student's ability to recall the arguments on **both** sides of a debate.

---

## Study design

### Topics and texts

Each topic has two AI-generated summaries of the same issue:

| # | Topic | Version | Title |
|---|---|---|---|
| 1 | SAVE Act | Balanced | *The SAVE Act: Safeguarding Elections or Suppressing Votes? A Comprehensive Look at the Debate* |
| 2 | SAVE Act | Sensational | *The SAVE Act: A Thunderous War Cry for American Sovereignty* |
| 3 | School cellphone bans | Sensational | *Don't Confuse Control With Care: The Tyrannical War on Student Cellphones* (anti-ban slant) |
| 4 | School cellphone bans | Balanced | *The State of Play: Unpacking the Nationwide Debate Over Cellphone Bans in Schools* |

### Procedure


For each topic a student:
1. Reads **one** version and answers the full question set about it (ratings + open-ended "summarize the key arguments").
2. Reads the **other** version of the same topic and answers comparison questions (which is more credible, engaging, etc.).
3. Moves on to the second topic.

**All open-ended answers and ratings refer to the version the student read first.** So the experimental condition is *which version was seen first*.

### Groups (`Path` column)

| Path | First topic (per Path label) | SAVE Act seen first | Cellphone seen first |
|---|---|---|---|
| A(1->4) | SAVE Act | Balanced | Sensational |
| B(2->3) | SAVE Act | Sensational | Balanced |
| C(3->2) | Cellphone | Sensational | Balanced |
| D(4->1) | Cellphone | Balanced | Sensational |

Every student saw one topic balanced-first and the other sensational-first, and topic order is counterbalanced within each condition.

> ⚠️ The "seen first" columns were **derived from the data**, not from reading the Path label as a sequence:
> - **Cellphone:** the credibility question labels each title as *original* (seen first) or *alternative*. These labels split cleanly by Path. The question itself is not used as a result; only its labels were used to check the order. The coded answers confirm it: 100% of A and D students mention *Social Isolation*, the sensational text's main point, vs. ~27% in B and C.
> - **SAVE Act:** the *original/alternative* labels are fixed for every Path, so they don't help here. Instead, the rating profiles split clearly: A and D rate their summary Fair/Unbiased, B and C rate it Biased. This also matches the known order for Path A.

### Participants

87 participants: **64 Credit** (course credit) + **23 Paid**. The two groups differ: Paid participants are older, 43% are grad students, and almost none identify as Republican (4% vs. 31% of Credit).

---

## Defining civic literacy

Civic literacy = how many **distinct, valid** arguments a student can give for **both** sides. Knowing two positions shows real understanding: the student can defend a view *and* challenge the other one.

From the coded open-ended answers we compute:

| Measure | Definition |
|---|---|
| Supporter arguments | number of valid proponent categories mentioned |
| Opponent arguments | number of valid opponent categories mentioned |
| Total arguments | supporter + opponent |
| **Two-sided score** | `min(supporter, opponent)`: arguments on the student's weaker side; high only if the student can argue both ways |
| Both sides covered | at least one valid argument for each side (yes/no) |

"Invalid" categories are never counted. "Other Valid" counts as one argument.

---

## Coding rubrics

Open-ended question: *"Now that you have learned about … summarize the key arguments from the supporters and opponents."* Each response is coded 0/1 per category, and a response can have several categories.

**Cellphone ban**
- **Proponents (7):** Prevent Distraction · Promote Mental Health · Classroom Management · Promote Social Connection · Safety · Other Valid · Invalid
- **Opponents (10):** Safety · Reduced Student Freedoms · Reduced School Freedoms · Social Isolation · Responsible Device Use · Administrative Burden · Low Student Morale · Classroom Cellphone Benefits · Other Valid · Invalid

**SAVE Act**
- **Proponents (5):** Election Integrity · Accountability · Public Confidence in Elections · Other valid · Other invalid
- **Opponents (6):** Voting Disenfranchisement · Lack of Serious Problem · Unequal Burden · Administrative Burden · Other Valid · Invalid

### Coding status

All files are in `data/raw/coding/`.

| Topic | Coder | Who is coded | File | Status |
|---|---|---|---|---|
| Cellphone | Ryan + Billie → *Final Code* | Credit (64) | `cellphone/Cellphone Ban Final Coding.xlsx` | 56 resolved, **8 unresolved** (see below) |
| Cellphone | Audrey | Paid (25 rows, incl. P3/P5) | `cellphone/Cellphone Ban Paid Participants Coding_Audrey - Sheet1.csv` | Complete, single coder |
| SAVE Act | Eden | 23 Paid + 11 Credit (36 rows) | `save_act/SAVE Act Coding_Eden - Sheet1.csv` | **Only SAVE file used.** 33 survey participants analysable; Credit still to be coded |

Nothing is taken from the git history. Older coding files there are not used.

Coding rule agreed with the team: **if a cell contains a number, use it.** Notes, yellow "unsure" highlights and red highlights are ignored for analysis. The notes stay in the raw coding files.

---

## Repository layout

```
├── README.md
├── data/
│   ├── raw/                                  # original files: never edit by hand
│   │   ├── survey/
│   │   │   └── CompleteDataWithDemographics_Cleaned.xlsx      # full survey, 87 rows × 95 cols
│   │   └── coding/
│   │       ├── cellphone/
│   │       │   ├── Cellphone Ban Final Coding.xlsx            # Credit: Ryan, Billie, Final Code, Notes
│   │       │   ├── Cellphone Ban Paid Participants Coding_Audrey - Sheet1.csv
│   │       │   └── cellphone_ban_analysis.csv                 # Final Code columns only (64 rows)
│   │       └── save_act/
│   │           └── SAVE Act Coding_Eden - Sheet1.csv
│   └── processed/
│       └── analysis_data.xlsx                # ⭐ the one file all notebooks use (built by the script below)
├── scripts/
│   └── build_analysis_data.py                # rebuilds analysis_data.xlsx from data/raw
└── analysis/                                 # every notebook reads only analysis_data.xlsx
    ├── common.py                             # data loading, constants, chart helpers shared by all notebooks
    ├── demographics.ipynb                    # who took the survey
    ├── save_act_ratings.ipynb                # SAVE Act summary ratings by version + tests
    ├── cellphone_ratings.ipynb               # cellphone summary ratings by version + tests
    ├── civic_literacy_save_act.ipynb         # arguments recalled (SAVE Act) by version + tests
    ├── civic_literacy_cellphone.ipynb        # arguments recalled (cellphone) by version + tests
    ├── demographics_civic_literacy_cellphone.ipynb  # do demographics explain arguments recalled? (cellphone)
    └── opinions_by_summary.ipynb             # opinions on the laws (SAVE necessary; cellphone views) by version
```

The two ratings notebooks are built from the same code, and so are the two civic-literacy notebooks. Only the topic changes, so the SAVE Act and cellphone results are directly comparable.

### Analysis file (`data/processed/analysis_data.xlsx`)

The single file every notebook reads. One row per survey participant (**87 rows**), 124 columns. Sheet **`codebook`** describes every column.

| Column group | What it is |
|---|---|
| `Participant ID` | ID from the coding files (numeric = Credit, P# = Paid) |
| `Category`, `Path`, `First Topic`, `SAVE First Version`, `Cell First Version` | Design: recruitment group and which version was read first |
| Survey columns (78) | Original wording and values. **Removed as not valid:** the 10 questions that directly compare the two summaries, plus 5 opinion questions (opinions before today and how they changed, for both topics; SAVE "affected groups"). |
| `Cell Code - Pro/Con - …` (17) + `Cell Code Source` | Cellphone codes: **Final Code** (Ryan + Billie) for Credit, **Audrey** for Paid. The 8 unresolved rows are blank. |
| `SAVE Code - Pro/Con - …` (11) + `SAVE Code Source` | SAVE Act codes: **Eden**. Not-yet-coded participants are blank. A blank open-ended answer means no score (`29061`). |
| `Cell/SAVE Supporter Arguments`, `… Opponent …`, `… Total …`, `… Two-Sided Score`, `… Both Sides Covered` | Civic-literacy measures per topic (blank if coding is incomplete) |

Not included:
- Individual coders' raw columns and notes. They stay in `data/raw`.
- **P3** and **P5**, who were coded but are not in the cleaned survey.

How it is built:
- Participants are linked to the survey by **response text**. The IDs are checked to agree across the coding files.
- Codes are taken as numbers from the coding files: if a cell has a number, it is used.

To rebuild after a coding file changes (from the repository root):

```bash
python scripts/build_analysis_data.py
```

### Survey file: key columns (`CompleteDataWithDemographics_Cleaned.xlsx`)

| Columns | Content |
|---|---|
| A–AF | Recruitment (`Category`: Credit/Paid), demographics, politics, news habits, AI use, voting |
| AG–AH | Survey duration (seconds), finished flag |
| AI–AZ | SAVE Act: 18 ratings of the first summary (5-point Likert) |
| BA | SAVE Act: open-ended "summarize the key arguments" |
| BB, BE | SAVE Act: heard of it before; is it necessary legislation |
| BC, BD, BF | SAVE Act: opinions before today, how opinions changed, affected groups. **Not valid, not used.** |
| BG–BK | SAVE Act: questions comparing the two summaries (credibility, engagement, quality, representativeness). **Not valid, not used.** |
| BL–CC | Cellphone: 18 ratings of the first summary (5-point Likert) |
| CD | Cellphone: open-ended "summarize the key arguments" |
| CE, CH–CK | Cellphone: heard of it before, views on the law, information sources |
| CF, CG | Cellphone: opinions before today, how opinions changed. **Not valid, not used.** |
| CL–CP | Cellphone: questions comparing the two summaries. **Not valid, not used.** |
| CQ | `Path` (A/B/C/D) |

The 18 rating items come in four blocks:
- **Coverage:** Biased, Fair, Objective
- **Liking:** Boring, Enjoyable, Lively, Interesting, Pleasing
- **Quality:** Clear, Coherent, Comprehensive, Concise, Well-Written
- **Representativeness:** Accurate, Believable, Disturbing, Informative, Sensationalistic

---

## Data notes & gotchas

- **No participant ID in the survey file.** Coded files are linked to the survey by **response text**: lowercase, keep only `a-z0-9`, then exact match. This matches 64/64 Credit cellphone rows uniquely.
- **IDs differ by file.** Credit rows use numeric IDs (e.g. `29167`), Paid rows use `P1…P25`.
- **P3 and P5** (in both the Audrey and Eden files) do not match any response in the cleaned survey. They were probably removed during cleaning; check before using.
- **Unresolved cellphone final codes (excluded from analysis):**
  - 7 rows have no Final Code yet: `29052, 29122, 29319, 29149, 29179, 29050, 29264`
  - `29412` has `DIS` (unresolved disagreement) in 4 cells
  - `29122`'s response is just "Yes"
- **Eden's SAVE file:** 22 cells contain notes after the code (e.g. `1 - married women due to name changes`). Take the leading digit when parsing.
  - `29061` has no SAVE answer and no codes.
  - `P18`'s SAVE answer is about cellphones (wrong text pasted), so it is coded Invalid only.
- **Likert scale is 5-point:** Strongly disagree · Somewhat disagree · Neither agree nor disagree · Somewhat agree · Strongly agree, scored 1–5.
- **Political ideology** is called a "7-point scale" but the recorded values run **0–7**. Zeros come mostly from Democrats and "Leftist" answers, so we treat 0 as *extremely liberal*. Verify against the Qualtrics setup.
- **"Used AI to search for news"** has only 68 answers, probably skip logic for people who never use AI.
- **Majors** are free text, grouped by keyword into 10 fields in `demographics.ipynb`.

---

## Statistical approach

- **Ratings (ordinal 1–5)** and **argument counts:** Mann–Whitney U, two-sided.
- **Yes/no outcomes** (both sides covered, each argument category): Fisher's exact test.
- **Multiple comparisons:** Benjamini–Hochberg adjustment within each family of tests (18 rating items, 5 civic-literacy measures, 17 cellphone / 11 SAVE Act argument categories).
- **Decision rule:** reject H0 if adjusted p < 0.05; otherwise "fail to reject H0" (not "accept").
- **Effect size for ratings:** rank-biserial r.

---

## Findings so far

### Ratings of the summary (all 87 participants)

- **SAVE Act:** H0 rejected for **12 of 18** items. The balanced summary was rated far better on quality (e.g. *Clear* 95% vs. 55% agree, *Well-Written* 86% vs. 32%), fairness (*Biased* 26% vs. 66%), credibility (*Believable* 81% vs. 52%) and interest. *Sensationalistic* itself did **not** differ (p = .57).
- **Cellphone:** H0 rejected for **0 of 18** items. *Biased*, *Fair* and *Informative* differ before adjustment but not after. The two cellphone versions were perceived as much more similar than the two SAVE Act versions.

### Civic literacy: cellphone (n = 79: 56 Credit + 23 Paid; 45 balanced-first, 34 sensational-first)

| Measure | Balanced | Sensational | Adjusted p | Decision |
|---|---|---|---|---|
| Supporter arguments | 2.02 | 1.15 | < .001 | **Reject H0** |
| Two-sided score | 1.56 | 1.00 | .016 | **Reject H0** |
| Total arguments | 3.87 | 3.29 | .14 | Fail to reject |
| Both sides covered | 82% | 71% | .35 | Fail to reject |
| Opponent arguments | 1.84 | 2.15 | .40 | Fail to reject |

**Takeaway:** the balanced summary doesn't produce *more* arguments overall, but a **more even command of both positions**. Readers of the anti-ban sensational summary recall fewer pro-ban arguments and converge on its main point (*Social Isolation* 74% vs. 22%). This matches the earlier Credit-only result (n = 56).

### Opinions on the laws (all participants)

| Question | Balanced | Sensational | Adjusted p | Decision |
|---|---|---|---|---|
| SAVE Act necessary? (at least "may be necessary") | 50% | 77% | .015 | **Reject H0** |
| Cellphone ban view (chi-square, 3 options) | see notebook | | .09 | Fail to reject |
| Cellphone ban in all 50 states? (at least partly agree) | 33% | 33% | .75 | Fail to reject |

**Takeaway:** the pro-SAVE sensational summary shifted opinion toward the SAVE Act ("very necessary" 25% vs. 10%). The anti-ban cellphone summary did not shift opinion on the ban.

### Demographics and civic literacy: cellphone (n = 79)

- **Only year of college matters.** Grad students recall far more arguments (total 5.80, two-sided 2.50; n = 10). Recruitment, age, gender, party, ideology, prior awareness, AI use, news habits and voting show no significant differences.
- **The balanced-summary advantage appears in almost every demographic group.**
- **It survives demographic controls** (OLS, HC3, n = 64 with complete demographics). The sensational summary lowers the two-sided score by 0.80 (p = .009), supporter arguments by 1.25 (p < .001) and total arguments by 1.37 (p = .015). So the effect is not explained by who happened to read which summary.

### Civic literacy: SAVE Act (preliminary, n = 33; 11 balanced-first, 22 sensational-first)

| Measure | Balanced | Sensational | Adjusted p | Decision |
|---|---|---|---|---|
| Opponent arguments | 2.55 | 1.45 | .17 | Fail to reject |
| Total arguments | 4.36 | 2.95 | .17 | Fail to reject |
| Two-sided score | 1.73 | 1.05 | .18 | Fail to reject |
| Supporter arguments | 1.82 | 1.50 | .40 | Fail to reject |
| Both sides covered | 82% | 73% | .69 | Fail to reject |

**Takeaway:** every measure favors the balanced summary, and the biggest gap is in opponent arguments. This mirrors the cellphone topic: the pro-SAVE sensational summary leaves students with fewer arguments for the other side. Nothing is significant yet: only 33 participants are coded, and all 10 coded Credit students are in the sensational group.

### Limitations

- **SAVE Act is only partly coded** (33 of 87), and in the coded subset the summary version overlaps with recruitment group.
- **Cellphone Paid participants were coded by a different coder (Audrey)**, who used *Other Valid* for points that the Credit coders coded as *Social Isolation*. Measures are robust to this, but individual categories are not.
- In both topics the sensational text is both sensational **and one-sided** (cellphone: anti-ban; SAVE: pro-SAVE), so style and slant can't be separated.
- Possible carryover: the second topic was read after both summaries of the first topic.
- Group sizes are modest, so several sizeable category differences don't survive adjustment.

---

## Next steps

1. Resolve the 8 unresolved cellphone Final Codes.
2. Calibrate the cellphone Paid coding (Audrey) with the Credit coders, especially *Social Isolation* vs. *Other Valid*, or add a second coder.
3. Decide how to complete SAVE Act coding for the remaining Credit participants, then rebuild the analysis file and re-run the notebooks.
4. Consider checking Credit vs. Paid as a covariate, since the groups differ demographically.

---

## How to run

Python 3 with:

```bash
pip install pandas openpyxl matplotlib scipy jupyter
```

All notebooks read **one file**, `data/processed/analysis_data.xlsx`, through `analysis/common.py`. After any change in `data/raw/`, rebuild it from the repository root with `python scripts/build_analysis_data.py`, then re-run the notebooks. Notebooks are saved with their outputs, so they can be read without re-running.

Notebook conventions: English only, one line of explanation per chart, labeled axes and legends. Colors: **blue = balanced**, **orange = sensational**.
