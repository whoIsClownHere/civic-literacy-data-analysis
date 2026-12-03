"""Shared data loading, constants and chart helpers for the analysis notebooks.

Every notebook reads one file: data/processed/analysis_data.xlsx
(rebuild it with `python scripts/build_analysis_data.py`).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter, MaxNLocator, PercentFormatter

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "processed" / "analysis_data.xlsx"

# ---------------------------------------------------------------- study constants
GROUPS = ["Balanced", "Sensational"]
TOPICS = {
    "SAVE": {"name": "SAVE Act", "survey_prefix": "SAVE ACT", "version": "SAVE First Version",
             "pro": "Supporter arguments (pro-SAVE Act)", "con": "Opponent arguments (anti-SAVE Act)"},
    "Cell": {"name": "Cellphone ban", "survey_prefix": "Cell Phone", "version": "Cell First Version",
             "pro": "Supporter arguments (pro-ban)", "con": "Opponent arguments (anti-ban)"},
}
LIKERT = ["Strongly disagree", "Somewhat disagree", "Neither agree nor disagree", "Somewhat agree", "Strongly agree"]
LIKERT_SCORE = {level: i + 1 for i, level in enumerate(LIKERT)}
RATING_BLOCKS = {
    "Coverage of all sides of the issue": ["Biased", "Fair", "Objective"],
    "How students liked the summary": ["Boring", "Enjoyable", "Lively", "Interesting", "Pleasing"],
    "Quality of the summary": ["Clear", "Coherent", "Comprehensive", "Concise", "Well-Written"],
    "Representativeness of the summary": ["Accurate", "Believable", "Disturbing", "Informative", "Sensationalistic"],
}

# ---------------------------------------------------------------- colors
BLUE, ORANGE, RED = "#2a78d6", "#eb6834", "#e34948"
GROUP_COLORS = {"Balanced": BLUE, "Sensational": ORANGE}
FREQ_COLORS = {"Often": "#104281", "Sometimes": "#2a78d6", "Never": "#86b6ef"}
LIKERT_COLORS = dict(zip(LIKERT, ["#b8285f", "#e27aa3", "#d3d2cc", "#4fae7a", "#157a45"]))
LIKERT_INK = dict(zip(LIKERT, ["white", "#0b0b0b", "#0b0b0b", "#0b0b0b", "white"]))
INK, INK2, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "figure.dpi": 110, "font.size": 11, "font.family": "sans-serif",
    "axes.edgecolor": "#c3c2b7", "axes.labelcolor": INK2, "axes.titlesize": 14,
    "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left",
    "axes.titlepad": 34, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
    "legend.frameon": False, "legend.fontsize": 10.5,
})


# ---------------------------------------------------------------- data
def load_data():
    """Analysis data: one row per survey participant."""
    return pd.read_excel(DATA_FILE, sheet_name="data", dtype={"Participant ID": str})


def rating_columns(df, topic):
    """{item name: column} for the 18 rating items of a topic."""
    prefix = TOPICS[topic]["survey_prefix"] + " - Describe"
    return {c.split(" - ")[-1]: c for c in df.columns if c.startswith(prefix)}


def code_columns(df, topic, side):
    """{category name: column} of the analysis codes for one side ('Pro' or 'Con')."""
    prefix = f"{topic} Code - {side} - "
    return {c[len(prefix):]: c for c in df.columns if c.startswith(prefix)}


# ---------------------------------------------------------------- formatting
def fmt_p(p):
    return "p < .001" if p < .001 else f"p = {p:.3f}".replace("0.", ".")


def group_label(g, n):
    return f"{g} summary (n={n})"


def top_legend(ax, **kw):
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), borderaxespad=0.4, handlelength=1.2, **kw)


def _mark_significant(ticklabels, significant):
    for lab, sig in zip(ticklabels, significant):
        lab.set_fontweight("bold" if sig else "normal")
        lab.set_color(INK if sig else MUTED)


# ---------------------------------------------------------------- charts
def count_bars(s, order, title, axis_label, horizontal=False, colors=None, figsize=(8, 4.5)):
    """Single-series bar chart of counts with 'n (pct)' labels."""
    counts = s.value_counts().reindex(order).fillna(0).astype(int)
    total = counts.sum()
    fig, ax = plt.subplots(figsize=figsize)
    pos = np.arange(len(counts))
    label = f"Participants who answered (n={total})"
    bar = ax.barh if horizontal else ax.bar
    bars = bar(pos, counts.values, 0.6, color=colors or BLUE, label=label)
    for b, v in zip(bars, counts.values):
        text = f"{v} ({v / total:.0%})"
        if horizontal:
            ax.text(v + counts.max() * 0.015, b.get_y() + b.get_height() / 2, text, va="center", fontsize=9.5, color=INK2)
        else:
            ax.text(b.get_x() + b.get_width() / 2, v + counts.max() * 0.015, text, ha="center", va="bottom",
                    fontsize=9.5, color=INK2)
    if horizontal:
        ax.set_yticks(pos, counts.index); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0); ax.set_xlabel(axis_label); ax.set_xlim(0, counts.max() * 1.22)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    else:
        ax.set_xticks(pos, counts.index); ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", length=0); ax.set_ylabel(axis_label); ax.set_ylim(0, counts.max() * 1.18)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_title(title)
    top_legend(ax)
    fig.tight_layout()
    return ax


def frequency_stack(df, cols, labels, title, figsize=(9, 4.5)):
    """100% stacked bars of Often / Sometimes / Never, one row per item (share of those who answered)."""
    levels = ["Often", "Sometimes", "Never"]
    rows = []
    for c, lab in zip(cols, labels):
        s = df[c].dropna()
        rows.append(s.value_counts(normalize=True).reindex(levels).fillna(0).rename(f"{lab}  (n={len(s)})"))
    t = pd.DataFrame(rows).sort_values(["Often", "Sometimes"], ascending=False)
    fig, ax = plt.subplots(figsize=figsize)
    left = np.zeros(len(t))
    for lev in levels:
        vals = t[lev].values
        ax.barh(t.index, vals, 0.62, left=left, color=FREQ_COLORS[lev], label=lev, edgecolor=SURFACE, linewidth=2)
        for y, (l, v) in enumerate(zip(left, vals)):
            if v >= 0.07:
                ax.text(l + v / 2, y, f"{v:.0%}", ha="center", va="center", fontsize=9.5,
                        color="white" if lev != "Never" else INK)
        left += vals
    ax.invert_yaxis(); ax.set_xlim(0, 1); ax.grid(False)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel("Share of participants who answered"); ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_title(title)
    top_legend(ax, ncol=3)
    fig.tight_layout()
    return ax


def grouped_bars(table, title, axis_label, n, pct=True, horizontal=True, figsize=(9, 5),
                 significant=None, note=None, series=None):
    """Balanced vs. Sensational bars. table: index = categories, columns = groups; n: {group: size}."""
    series = series or {g: (GROUP_COLORS[g], group_label(g, n[g])) for g in GROUPS}
    fig, ax = plt.subplots(figsize=figsize)
    pos, h = np.arange(len(table)), 0.36
    fmt = (lambda v: f"{v:.0%}") if pct else (lambda v: f"{v:.2f}")
    top = np.nanmax(table.values)
    for i, (g, (color, label)) in enumerate(series.items()):
        vals = table[g].values
        if horizontal:
            bars = ax.barh(pos + (i - 0.5) * h, vals, h * 0.92, color=color, label=label)
            for b, v in zip(bars, vals):
                ax.text(v + top * 0.012, b.get_y() + b.get_height() / 2, fmt(v), va="center", fontsize=9, color=INK2)
        else:
            bars = ax.bar(pos + (i - 0.5) * h, vals, h * 0.92, color=color, label=label)
            for b, v in zip(bars, vals):
                ax.text(b.get_x() + b.get_width() / 2, v + top * 0.015, fmt(v), ha="center", va="bottom",
                        fontsize=10, color=INK2)
    if horizontal:
        ax.set_yticks(pos, table.index); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0); ax.set_xlim(0, top * 1.15); ax.set_xlabel(axis_label)
        if pct: ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ticklabels = ax.get_yticklabels()
    else:
        ax.set_xticks(pos, table.index); ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", length=0); ax.set_ylim(0, top * 1.18); ax.set_ylabel(axis_label)
        if pct: ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ticklabels = ax.get_xticklabels()
    if significant is not None:
        _mark_significant(ticklabels, significant)
    if note:
        ax.annotate(note, xy=(0, 0), xycoords="figure fraction", xytext=(10, 6), textcoords="offset points",
                    fontsize=9.5, color=INK2)
    ax.set_title(title)
    top_legend(ax, ncol=2)
    fig.tight_layout(rect=(0, 0.04 if note else 0, 1, 1))
    return ax


def likert_chart(df, group_col, items, title):
    """Diverging stacked bars per item: disagree left of 0, agree right, neutral split across 0.
    items: {item name: column}."""
    fig, axes = plt.subplots(len(items), 1, figsize=(10, 1.25 * len(items) + 1.3), sharex=True)
    for ax, (item, col) in zip(axes, items.items()):
        t = pd.crosstab(df[group_col], df[col], normalize="index").reindex(index=GROUPS, columns=LIKERT).fillna(0)
        for y, g in enumerate(GROUPS):
            row = t.loc[g]
            start = -(row.iloc[0] + row.iloc[1] + row.iloc[2] / 2)
            for lev in LIKERT:
                v = row[lev]
                ax.barh(y, v, 0.72, left=start, color=LIKERT_COLORS[lev], edgecolor=SURFACE, linewidth=2)
                if v >= 0.08:
                    ax.text(start + v / 2, y, f"{v:.0%}", ha="center", va="center", fontsize=9, color=LIKERT_INK[lev])
                start += v
        ax.set_yticks([0, 1], [f"{g} (n={df.loc[df[group_col] == g, col].notna().sum()})" for g in GROUPS])
        ax.invert_yaxis(); ax.tick_params(axis="y", length=0); ax.grid(axis="y", visible=False)
        ax.spines["left"].set_visible(False)
        ax.axvline(0, color=MUTED, linewidth=1)
        ax.set_title(item, fontsize=12, pad=6)
        ax.set_xlim(-1, 1)
    axes[-1].xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{abs(v):.0%}"))
    axes[-1].set_xlabel("←  Share who disagreed          |          Share who agreed  →")
    fig.suptitle(title, x=0.01, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.legend(handles=[Patch(color=LIKERT_COLORS[l], label=l.replace("Neither agree nor disagree", "Neutral"))
                        for l in LIKERT], loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=5,
               handlelength=1.2, columnspacing=1.2)
    fig.tight_layout(rect=(0, 0, 1, 0.9))


def agree_chart(agree, n, labels=None, significant=None, title="Agreement with each description of the summary",
                note=None, block_breaks=(2.5, 7.5, 12.5)):
    """Share who agreed with each rating item, Balanced vs. Sensational (horizontal grouped bars)."""
    fig, ax = plt.subplots(figsize=(9, 10))
    pos, h = np.arange(len(agree)), 0.38
    for i, g in enumerate(GROUPS):
        bars = ax.barh(pos + (i - 0.5) * h, agree[g], h * 0.92, color=GROUP_COLORS[g], label=group_label(g, n[g]))
        for b, v in zip(bars, agree[g]):
            ax.text(v + 0.01, b.get_y() + b.get_height() / 2, f"{v:.0%}", va="center", fontsize=8.5, color=INK2)
    for y in block_breaks:
        ax.axhline(y, color="#c3c2b7", linewidth=1)
    ax.set_yticks(pos, labels or agree.index); ax.invert_yaxis(); ax.tick_params(axis="y", length=0)
    if significant is not None:
        _mark_significant(ax.get_yticklabels(), significant)
    ax.grid(axis="y", visible=False); ax.set_xlim(0, 1.08)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel("Share of students who agreed" + (f"\n{note}" if note else ""))
    ax.set_title(title)
    top_legend(ax, ncol=2)
    fig.tight_layout()
    return ax


def arguments_heatmap(df, group_col, sup_col, opp_col, n, cap=4):
    """Side-by-side heatmaps: supporter (x) vs. opponent (y) argument counts per student, by group."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
    ticks = [str(i) if i < cap else f"{cap}+" for i in range(cap + 1)]
    for ax, g in zip(axes, GROUPS):
        sub = df[df[group_col] == g]
        grid = pd.crosstab(sub[opp_col].astype(int).clip(upper=cap), sub[sup_col].astype(int).clip(upper=cap),
                           normalize="all").reindex(index=range(cap + 1), columns=range(cap + 1)).fillna(0)
        cmap = LinearSegmentedColormap.from_list(g, [SURFACE, GROUP_COLORS[g]])
        ax.imshow(grid.values, cmap=cmap, vmin=0, vmax=0.35, origin="lower")
        for (y, x), v in np.ndenumerate(grid.values):
            if v > 0:
                ax.text(x, y, f"{v:.0%}", ha="center", va="center", fontsize=9.5, color="white" if v > 0.2 else INK)
        ax.set_xticks(range(cap + 1), ticks); ax.set_yticks(range(cap + 1), ticks)
        ax.grid(False); ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_xlabel("Supporter arguments")
        ax.set_title(group_label(g, n[g]), fontsize=12, pad=8)
    axes[0].set_ylabel("Opponent arguments")
    fig.suptitle("Supporter vs. opponent arguments per student", x=0.01, ha="left", fontsize=14,
                 fontweight="bold", color=INK)
    fig.tight_layout()
