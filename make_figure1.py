"""Step 3. Figure 1: decade-long trends on arXiv break in 2026.

A  Reading load, median subfield: papers listing a subcategory (primary or cross-list),
   Jan-Sep annualised (x12/9), divided by 264 articles a year, the mean total reading of
   US science and social science faculty (2012 survey; Tenopir et al. 2015, p. 102). Median over the subcategories present every year
   2010-2026.
B  Reading load in the largest subfields in 2026: cs.AI and cs.LG (computer science),
   quant-ph (physics), math.CO (mathematics).
C  Fractional papers per established author (first arXiv paper >= 5 years earlier).
D  Share of papers with >= 1 established author that are solo-authored.
The new-entrant series (share of authors whose first arXiv paper is that year) is no longer
plotted, but its source data is still written to figures/figure1E_source.csv.

Cell Press specs: full width 174 mm, Arial, 6-8 pt, vector PDF + 600-dpi TIFF/PNG.
Source data for each panel is written to figures/ alongside.
Inputs: tables/*.csv from build_tables.py.
"""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
TAB, FIG = HERE / "tables", HERE / "figures"

MM = 1 / 25.4
INK, INK2, GRID, SHADE = "#0b0b0b", "#52514e", "#e4e3df", "#f1f0ec"
SERIES = [("math", "Mathematics", "#2a78d6", "o"),
          ("cs", "Computer science", "#eb6834", "s"),
          ("physics", "Physics", "#1baf7a", "^")]
R = 264            # articles read per year (Tenopir et al. 2015, p. 102)
Y0, Y1 = 2010, 2026

mpl.rcParams.update({
    "font.family": "Arial", "font.size": 7, "axes.labelsize": 7, "axes.titlesize": 7.5,
    "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 0, "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
})

# --- data -----------------------------------------------------------------------------
sub = pd.read_csv(TAB / "subcat_year.csv")
sub = sub[sub.group.isin([s[0] for s in SERIES]) & (sub.subcat.str.contains(r"\.") | sub.group.eq("physics"))]
# keep subcategories present in every year, so the set is fixed over time
nyear = sub.groupby("subcat").year.nunique()
sub = sub[sub.subcat.isin(nyear[nyear == Y1 - Y0 + 1].index)]
sub["reading_years"] = sub.papers_listed * 12 / 9 / R
read = (sub.groupby(["group", "year"])
        .agg(subcats=("subcat", "nunique"), reading_years=("reading_years", "median"))
        .reset_index())

est = pd.read_csv(TAB / "established_year.csv")
est_e = est[est.cohort == "established"]
year = pd.read_csv(TAB / "group_year.csv")


def style(ax, ylabel, title):
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.yaxis.grid(True, color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=2)
    ax.axvspan(2025.5, 2026.5, color=SHADE, zorder=0, lw=0)
    ax.axvline(2022.5, color=INK2, lw=0.6, ls=(0, (2, 2)), zorder=1)
    ax.set_xlim(Y0 - 0.5, Y1 + 0.5)
    ax.set_xticks(range(Y0, Y1 + 1, 4))
    ax.spines["bottom"].set_bounds(Y0 - 0.5, Y1 + 0.5)


def plot(ax, df, col, scale=1.0, labels=None):
    for g, name, c, mk in SERIES:
        s = df[df.group == g].set_index("year")[col].loc[Y0:Y1] * scale
        ax.plot(s.index, s.values, color=c, lw=1.1, zorder=3)
        ax.plot(s.index, s.values, ls="none", marker=mk, ms=2.8, mfc=c, mec="white", mew=0.5, zorder=4)
        if labels:
            ax.annotate(labels[g][0], (s.index[-1], s.values[-1]), xytext=(5, labels[g][1]),
                        textcoords="offset points", va="center", ha="left", fontsize=6.5, color=INK2)


fig, ((axA, axB), (axC, axD)) = plt.subplots(2, 2, figsize=(174 * MM, 128 * MM))
READ_LABEL = "Years needed to read one year\nof the subfield's papers"

# A: typical subfield
plot(axA, read, "reading_years")
style(axA, READ_LABEL, "Reading load, median subfield")
axA.set_ylim(0, None)
axA.text(2022.4, 0.97, "ChatGPT\nreleased", transform=axA.get_xaxis_transform(),
         ha="right", va="top", fontsize=6, color=INK2)

# B: worst case - largest subcategories (same colour as their field)
WORST = [("cs.AI", "Artificial intelligence", "cs", "-", 0),
         ("cs.LG", "Machine learning", "cs", (0, (3, 1.5)), 0),  # dashed, darker, hollow markers
         ("quant-ph", "Quantum physics", "physics", "-", 0),
         ("math.CO", "Combinatorics", "math", "-", 0)]
col = {g: (c, mk) for g, _, c, mk in SERIES}
worst = sub[sub.subcat.isin([w[0] for w in WORST])]
hB = []
for code, name, g, ls, dy in WORST:
    c, mk = col[g]
    hollow = code == "cs.LG"
    if hollow:
        c, mk = "#a8441c", "D"
    w = worst[worst.subcat == code].set_index("year").reading_years.loc[Y0:Y1]
    axB.plot(w.index, w.values, color=c, lw=1.1, ls=ls, zorder=3)
    axB.plot(w.index, w.values, ls="none", marker=mk, ms=2.6 if hollow else 2.8,
             mfc="white" if hollow else c, mec=c if hollow else "white", mew=0.7 if hollow else 0.5, zorder=4)
    hB.append(mpl.lines.Line2D([], [], color=c, lw=1.1, ls=ls, marker=mk, ms=3,
                               mfc="white" if hollow else c, mec=c if hollow else "white",
                               mew=0.7 if hollow else 0.5, label=f"{name} ({w.iloc[-1]:.0f} in 2026)"))
style(axB, READ_LABEL, "Reading load, largest subfields")
axB.set_ylim(0, None)
axB.legend(handles=hB, loc="upper left", frameon=False, fontsize=6.5, handlelength=2.6, borderaxespad=0.2)

plot(axC, est_e, "papers_per_author_frac")
style(axC, "Papers per author\n(each paper shared among its authors)", "Papers per established author")


plot(axD, est_e, "solo_share", 100)
style(axD, "Papers with a single author (%)", "Solo authorship, established authors")
axD.set_ylim(0, None)
for txt, x, y in (("Mathematics", 2015.5, 27), ("Physics", 2012, 17), ("Computer science", 2013.2, 1.3)):
    axD.text(x, y, txt, fontsize=6.5, color=INK2, ha="left", va="center")

for ax, letter in zip((axA, axB, axC, axD), "ABCD"):
    xo = -0.17
    ax.text(xo, 1.08, letter, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")

handles = [mpl.lines.Line2D([], [], color=c, lw=1.1, marker=mk, ms=3, mfc=c, mec="white", mew=0.5,
                            label=name) for g, name, c, mk in SERIES]
fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, fontsize=7,
           bbox_to_anchor=(0.5, 1.0), handlelength=2.2, columnspacing=2.0)
fig.tight_layout(rect=(0, 0, 1, 0.955), h_pad=1.8, w_pad=1.2)

for ext, kw in (("pdf", {}), ("png", {"dpi": 600}), ("tiff", {"dpi": 600, "pil_kwargs": {"compression": "tiff_lzw"}})):
    fig.savefig(FIG / f"figure1.{ext}", **kw)

# --- source data ----------------------------------------------------------------------
read.to_csv(FIG / "figure1A_source.csv", index=False)
worst[["subcat", "year", "papers_listed", "reading_years"]].to_csv(FIG / "figure1B_source.csv", index=False)
est.to_csv(FIG / "figure1CD_source.csv", index=False)
year[year.group.isin([s[0] for s in SERIES])][["group", "year", "new_entrant_share", "new_entrant_share_fullname"]] \
    .to_csv(FIG / "figure1E_source.csv", index=False)
print(read[read.year.isin([2015, 2022, 2025, 2026])].round(2).to_string(index=False))
print(est[est.year.isin([2015, 2022, 2025, 2026])].to_string(index=False))
