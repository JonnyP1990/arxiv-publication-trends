"""Step 4 (optional). Robustness checks for Figure 1, from data/arxiv_extract.jsonl.gz.

Same conventions as build_tables.py (Jan-Sep windows, primary-category group, author
keys, first arXiv year). Each check answers an objection a reader might raise:

1  tables/robust_name_key.csv
   "Is it an artefact of how names are matched?"  Panels C and D recomputed with the
   surname + first-initial key instead of surname + full forenames.
2  tables/robust_fixed_cohort.csv
   "Is the rolling 'established' definition doing the work?"  Panels C and D for a
   fixed cohort: authors whose first arXiv paper was in 2013 or earlier, 2014-2026.
3  tables/robust_concentration.csv
   "Is the rise driven by a handful of hyper-prolific authors?"  Distribution of papers
   per author (whole counts, full-name key) by group and year; fractional papers per
   author with and without the most prolific 1% of authors.
4  tables/robust_subfield_growth.csv
   "Is AI just a hot field attracting more people?"  For each subcategory, papers listing
   it and distinct authors of those papers (2018-2026), so subfield growth can be split
   into more people vs more papers per person.
5  tables/robust_newcomers.csv
   "Where are the newcomers?"  Share of papers with at least one first-time author,
   with only first-time authors, and the solo share of papers with a first-time author.
6  tables/robust_monthly.csv
   "Was 2026 a rush before arXiv's 1 October 2026 submission cap?"  Monthly papers per
   group, all months, 2024 onwards (the latest month in the snapshot is incomplete).

Prints a short summary. Usage: python robustness.py   (about 4 min)
"""
import csv
from collections import Counter, defaultdict
from statistics import median

from build_tables import GAP, GROUPS, LAST_MONTH, TAB, group_of, papers

FIELDS = ["math", "cs", "physics"]
COHORT_MAX_FIRST, COHORT_FROM = 2013, 2014
CONC_YEARS = (2019, 2022, 2025, 2026)
SUB_FROM = 2018
MONTHLY_FROM = 2024


def write(name, header, rows):
    with open(TAB / name, "w", newline="", encoding="utf8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print("wrote", name)


def main():
    first = {"initial": {}, "full": {}}
    for y, m, cats, k_init, k_full in papers():
        for key, ks in (("initial", k_init), ("full", k_full)):
            f = first[key]
            for k in ks:
                if f.get(k, 9999) > y:
                    f[k] = y

    # 1, 2: (check, group, year) -> fractional credit, authors, papers, solo papers
    frac, auth, pap, solo = Counter(), defaultdict(set), Counter(), Counter()
    # 3: (group, year) -> author -> [whole papers, fractional credit]
    conc = defaultdict(lambda: defaultdict(lambda: [0, 0.0]))
    # 4
    ids, sub_pap, sub_auth = {}, Counter(), defaultdict(set)
    # 5
    nc = Counter()
    # 6
    monthly = Counter()

    for y, m, cats, k_init, k_full in papers():
        g = group_of(cats[0])
        if y >= MONTHLY_FROM:
            monthly[(g, y, m)] += 1
        if m > LAST_MONTH or y < 2010 or not k_full:
            continue
        if y >= SUB_FROM:
            aid = [ids.setdefault(k, len(ids)) for k in k_full]
            for c in set(cats):
                if group_of(c) in GROUPS:
                    sub_pap[(c, y)] += 1
                    sub_auth[(c, y)].update(aid)
        if g not in GROUPS:
            continue

        def add(check, ks, n):
            if ks:
                key = (check, g, y)
                frac[key] += len(ks) / n
                auth[key].update(ks)
                pap[key] += 1
                solo[key] += n == 1

        add("initial_key", [k for k in k_init if first["initial"][k] <= y - GAP], len(k_init))
        if y >= COHORT_FROM:
            add("fixed_cohort", [k for k in k_full if first["full"][k] <= COHORT_MAX_FIRST], len(k_full))
        if y in CONC_YEARS:
            for k in k_full:
                a = conc[(g, y)][k]
                a[0] += 1
                a[1] += 1 / len(k_full)

        nc[(g, y)] += 1
        for key, ks in (("initial", k_init), ("full", k_full)):
            new = [first[key][k] == y for k in ks]
            if any(new):
                nc[(g, y, key, "any")] += 1
                nc[(g, y, key, "any_solo")] += len(ks) == 1
                if all(new):
                    nc[(g, y, key, "only")] += 1

    rows = lambda check: [(g, y, len(auth[k]), pap[k], round(frac[k] / len(auth[k]), 4),
                           round(solo[k] / pap[k], 4))
                          for k in sorted(pap) if k[0] == check for _, g, y in [k]]
    hdr = ["group", "year", "authors", "papers", "papers_per_author_frac", "solo_share"]
    write("robust_name_key.csv", hdr, rows("initial_key"))
    write("robust_fixed_cohort.csv", hdr, rows("fixed_cohort"))

    out = []
    for (g, y), per in sorted(conc.items()):
        whole = sorted((v[0] for v in per.values()), reverse=True)
        fr = sorted((v[1] for v in per.values()), reverse=True)
        n, top = len(whole), max(1, len(whole) // 100)
        out.append((g, y, n, median(whole), round(sum(x >= 5 for x in whole) / n, 4),
                    sum(x >= 20 for x in whole), whole[0],
                    round(sum(whole[:top]) / sum(whole), 4),
                    round(sum(fr) / n, 4), round(sum(fr[top:]) / (n - top), 4)))
    write("robust_concentration.csv",
          ["group", "year", "authors", "median_papers", "share_authors_5plus", "authors_20plus",
           "max_papers", "top1pct_share_of_authorships", "papers_per_author_frac",
           "papers_per_author_frac_excl_top1pct"], out)

    write("robust_subfield_growth.csv",
          ["subcat", "group", "year", "papers_listed", "authors", "papers_per_author"],
          [(c, group_of(c), y, v, len(sub_auth[(c, y)]), round(v / len(sub_auth[(c, y)]), 4))
           for (c, y), v in sorted(sub_pap.items())])

    out = []
    for (g, y), n in sorted((k, v) for k, v in nc.items() if len(k) == 2):
        r = [g, y, n]
        for key in ("full", "initial"):
            a = nc[(g, y, key, "any")]
            r += [round(a / n, 4), round(nc[(g, y, key, "only")] / n, 4),
                  round(nc[(g, y, key, "any_solo")] / a, 4) if a else ""]
        out.append(r)
    write("robust_newcomers.csv",
          ["group", "year", "papers",
           "share_with_newcomer", "share_newcomers_only", "solo_share_of_newcomer_papers",
           "share_with_newcomer_initialkey", "share_newcomers_only_initialkey",
           "solo_share_of_newcomer_papers_initialkey"], out)

    write("robust_monthly.csv", ["group", "year", "month", "papers"],
          [(g, y, m, v) for (g, y, m), v in sorted(monthly.items()) if g in GROUPS])


if __name__ == "__main__":
    main()
