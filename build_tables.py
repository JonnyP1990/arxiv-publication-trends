"""Step 2. Build the tables behind Figure 1 from data/arxiv_extract.jsonl.gz.

All counts use papers whose first version (v1) was submitted January-September, so
2026 is comparable with earlier years and unaffected by arXiv's submission cap of
1 October 2026. Years 2010-2026.

Group      = arXiv field of the paper's primary (first-listed) category: math, cs,
             physics (astro-ph, cond-mat, gr-qc, hep-*, math-ph, nlin, nucl-*,
             physics, quant-ph), stat, etc.
Author key = arXiv's parsed names, accents and punctuation stripped, lower-cased:
             "full"    surname + all forenames (main key; splits name variants)
             "initial" surname + first initial (merges namesakes); sensitivity check
             for new entrants.
First year = the year of an author's earliest arXiv paper in any category (from 1991).

Writes
  tables/subcat_year.csv       subcategory x year: papers listing it as primary or
                               cross-list (what a specialist sees in their daily listing)
  tables/established_year.csv  group x year x cohort ("all" authors, or "established" =
                               first arXiv paper >= 5 years earlier, rolling): distinct
                               authors, papers with >= 1 such author, fractional papers
                               per author (each paper split 1/n among its n authors),
                               share of those papers that are solo-authored
  tables/group_year.csv        group x year: papers, distinct authors, share of authors
                               whose first arXiv paper is that year, under both keys

Usage: python build_tables.py
"""
import csv
import gzip
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, TAB = HERE / "data" / "arxiv_extract.jsonl.gz", HERE / "tables"
Y0, Y1, LAST_MONTH, GAP = 2010, 2026, 9, 5
GROUPS = {"math", "cs", "stat", "physics"}
PHYSICS = {"astro-ph", "cond-mat", "gr-qc", "hep-ex", "hep-lat", "hep-ph", "hep-th", "math-ph",
           "nlin", "nucl-ex", "nucl-th", "physics", "quant-ph"}


def group_of(cat):
    arch = cat.split(".")[0]
    return "physics" if arch in PHYSICS else arch


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s).strip()


def author_keys(parsed):
    """(initial keys, full keys), each de-duplicated within the paper, order kept."""
    k_init, k_full = [], []
    for p in parsed:
        sur, fore = norm(p[0]), norm(p[1] if len(p) > 1 else "")
        if sur:
            k_init.append(f"{sur}|{fore[:1]}")
            k_full.append(f"{sur}|{fore}")
    return list(dict.fromkeys(k_init)), list(dict.fromkeys(k_full))


def papers():
    with gzip.open(SRC, "rt", encoding="utf8") as fh:
        for line in fh:
            r = json.loads(line)
            y, m = map(int, r["v1"].split("-"))
            cats = r["categories"].split()
            yield y, m, cats, *author_keys(r["authors_parsed"])


def write(name, header, rows):
    TAB.mkdir(exist_ok=True)
    with open(TAB / name, "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print("wrote", name)


def main():
    # pass 1: each author's first arXiv year, under both keys
    first_init, first_full = {}, {}
    for y, m, cats, k_init, k_full in papers():
        for first, ks in ((first_init, k_init), (first_full, k_full)):
            for k in ks:
                if first.get(k, 9999) > y:
                    first[k] = y

    # pass 2: counts, Jan-Sep 2010-2026
    listed = Counter()
    frac, coh_papers, coh_solo, coh_authors = Counter(), Counter(), Counter(), defaultdict(set)
    grp_papers, grp_init, grp_full = Counter(), defaultdict(set), defaultdict(set)
    for y, m, cats, k_init, k_full in papers():
        if not (Y0 <= y <= Y1 and m <= LAST_MONTH):
            continue
        for c in set(cats):
            listed[(c, y)] += 1
        g = group_of(cats[0])
        grp_papers[(g, y)] += 1
        grp_init[(g, y)].update(k_init)
        grp_full[(g, y)].update(k_full)
        if g not in GROUPS or not k_full:
            continue
        n = len(k_full)
        est = [k for k in k_full if first_full[k] <= y - GAP]
        for cohort, ks in (("all", k_full), ("established", est)):
            if ks:
                key = (g, y, cohort)
                frac[key] += len(ks) / n
                coh_authors[key].update(ks)
                coh_papers[key] += 1
                coh_solo[key] += n == 1

    write("subcat_year.csv", ["subcat", "group", "year", "papers_listed"],
          [(c, group_of(c), y, v) for (c, y), v in sorted(listed.items())])
    write("established_year.csv",
          ["group", "year", "cohort", "authors", "papers", "papers_per_author_frac", "solo_share"],
          [(g, y, c, len(coh_authors[k]), coh_papers[k], round(frac[k] / len(coh_authors[k]), 4),
            round(coh_solo[k] / coh_papers[k], 4)) for k in sorted(coh_papers) for g, y, c in [k]])
    rows = []
    for (g, y) in sorted(grp_papers):
        a_init, a_full = grp_init[(g, y)], grp_full[(g, y)]
        rows.append((g, y, grp_papers[(g, y)], len(a_full),
                     round(sum(first_init[k] == y for k in a_init) / len(a_init), 4) if a_init else "",
                     round(sum(first_full[k] == y for k in a_full) / len(a_full), 4) if a_full else ""))
    write("group_year.csv", ["group", "year", "papers", "distinct_authors",
                             "new_entrant_share", "new_entrant_share_fullname"], rows)


if __name__ == "__main__":
    main()
