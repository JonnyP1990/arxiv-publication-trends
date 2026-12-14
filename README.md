# arXiv analysis for "Science without scientists? In defence of human understanding"

Code and data for Figure 1. The figure shows that trends on arXiv that had held for about a decade changed direction in 2026:

| Panel | Measure |
|---|---|
| A | Reading load in the median subfield: years of reading needed to read one year of one's own arXiv subcategory |
| B | The same for the largest subfields in 2026: the two largest in computer science (cs.AI, cs.LG), and the largest in physics (quant-ph) and in mathematics (math.CO) |
| C | Papers per established author (fractional) |
| D | Share of established authors' papers that are solo-authored |

The share of authors who are new to arXiv is not plotted, but `make_figure1.py` still writes it to `figures/figure1E_source.csv` (see Robustness checks).

## Reproducing the figure

```
pip install -r requirements.txt
python extract.py path/to/arxiv-metadata-oai-snapshot.json   # step 1, optional (see Data)
python build_tables.py                                       # step 2, about 7 min
python make_figure1.py                                       # step 3
python robustness.py                                         # step 4, optional, about 4 min
```

| Step | Input | Output |
|---|---|---|
| `extract.py` | arXiv metadata snapshot | `data/arxiv_extract.jsonl.gz`, `data/extract_info.json` |
| `build_tables.py` | `data/arxiv_extract.jsonl.gz` | `tables/subcat_year.csv`, `tables/established_year.csv`, `tables/group_year.csv` |
| `make_figure1.py` | `tables/*.csv` | `figures/figure1.{pdf,png,tiff}`, `figures/figure1{A,B,CD,E}_source.csv` |
| `robustness.py` | `data/arxiv_extract.jsonl.gz` | `tables/robust_*.csv` (see Robustness checks) |

## Data

The source is the arXiv metadata snapshot that Cornell University distributes on Kaggle (`Cornell-University/arxiv`, file `arxiv-metadata-oai-snapshot.json`). Kaggle overwrites this file every week, so it cannot be downloaded again in the version used here. `extract.py` therefore cuts it down to the four fields the analysis needs: arXiv ID, month of the first version, categories, and parsed author names. The resulting file, `arxiv_extract.jsonl.gz`, is the archived input of record. It is too large for GitHub and is archived on Zenodo: [doi:10.5281/zenodo.25205890](https://doi.org/10.5281/zenodo.25205890). `data/extract_info.json` records the SHA-256 hash of the snapshot used, the record counts, and the latest submission month. To reproduce the figure from the archive, download `arxiv_extract.jsonl.gz` from Zenodo, put it in `data/`, and start at step 2.

arXiv metadata is released under CC0. The code is released under the MIT licence (see `LICENSE`).

Snapshot used: downloaded on 20 November 2026. It holds 3,252,452 records, and the latest first-version submission month is November 2026. The SHA-256 hash of the uncompressed JSON file is
`fd9d52c78984cba17b04c33fb083ec873fe9dfd28bdf887104dade76c25dd4b6`.
The extract is 159 MB.

## Definitions

- **Time window.** Only papers whose first version was submitted between January and September are counted, in every year from 2010 to 2026. This makes 2026 comparable with earlier years. It also leaves out arXiv's limit of two submissions a month per author, which started on 1 October 2026.
- **Field.** Each paper's field is taken from its primary (first-listed) category: mathematics (`math`), computer science (`cs`) or physics. Physics covers `astro-ph`, `cond-mat`, `gr-qc`, `hep-*`, `math-ph`, `nlin`, `nucl-*`, `physics` and `quant-ph`.
- **Subfield.** A subfield is an arXiv subcategory, such as `math.CO`. For physics, a whole archive such as `quant-ph` also counts as a subfield. A paper counts towards every subcategory it lists, whether as its primary category or as a cross-list, because those are the papers a specialist sees in their daily listing. Panel A takes the median over the subcategories that exist in every year from 2010 to 2026 (40 in computer science, 32 in mathematics, 51 in physics), so the set of subfields stays the same over time.
- **Reading load.** Papers listed in January to September, multiplied by 12/9 to give a full year, divided by 264 articles a year. In a 2012 survey of faculty at five US universities, science and social science faculty reported reading about 264 scholarly articles a year (Tenopir et al. 2015, p. 102). That figure is the mean self-reported reading in the past month, multiplied by 12. It counts reading on any topic, and "reading" means going beyond the title and abstract into the body of the article. The median was lower, 15 articles a month (about 180 a year), so 264 is a generous upper bound on what one person can read in their own subfield.
- **Author identity.** Author names come from arXiv's `authors_parsed` field, with accents and punctuation removed and letters lower-cased. Panels C and D use surname plus all forenames. The new-entrant series uses surname plus first initial, which counts fewer people as new; `figure1E_source.csv` also gives the full-name version. The first key tends to split one person into several when their name is written in different ways; the second tends to merge different people who share a surname and initial. arXiv has no author identifiers, so no key is exact.
- **Established author.** An author whose first arXiv paper, in any category back to 1991, was posted at least five years before the year in question. The cut-off moves with each year, so the group is defined the same way every year.
- **Papers per author (fractional).** Each paper is divided equally among its *n* authors (1/*n* each). The credit given to established authors is then divided by the number of distinct established authors.
- **Solo share.** Among papers with at least one established author, the share that have exactly one author.
- **New entrants.** Among a year's distinct authors, the share whose first arXiv paper appears in that year.

## Robustness checks

`robustness.py` tests the main objections to Figure 1. The figures below compare January to September 2025 with January to September 2026.

| Table | Question | Result |
|---|---|---|
| `robust_name_key.csv` | Does the result depend on how names are matched? | With the surname + first-initial key, output per established author and solo share still rise in 2026 in all three fields. Output: maths 0.98 → 1.27, computer science 1.24 → 1.47, physics 0.62 → 0.70. Solo share: maths 24.7% → 30.1%, computer science 3.9% → 7.0%. One difference: under this key, computer science output per author rises steadily from 2015 to 2025 instead of staying flat. This is expected, because merging namesakes inflates counts more as a field grows. The decade-long decline in computer science output per author therefore relies on the full-name key. |
| `robust_fixed_cohort.csv` | Is the rolling definition of "established" doing the work? | A fixed group of authors, all of whom first posted in 2013 or earlier, also breaks in 2026. Their solo share had been falling (maths 18.0% in 2022 → 15.6% in 2025) and rises in 2026 (18.8%). Their output per author jumps (maths 0.79 → 0.97). |
| `robust_concentration.csv` | Is the rise driven by a few very prolific authors? | No. The most prolific 1% of authors do take a larger share of authorships (maths 5.5% → 7.0%), but excluding them, output per author still rises: maths 0.65 → 0.76, computer science 0.39 → 0.43, physics 0.28 → 0.31. The median author still posts one paper. |
| `robust_subfield_growth.csv` | Is AI simply a popular field attracting more people? | From 2022 to 2025, subfields grew because more people joined. Papers per author stayed flat (cs.AI ×0.99, cs.LG ×0.94, math.CO ×0.96). From 2025 to 2026, papers per author rose: cs.AI ×1.17, cs.LG ×1.13, quant-ph ×1.16, math.CO ×1.27. cs.CV is the exception (×1.02). |
| `robust_newcomers.csv` | Are newcomers behind the surge? | No. The share of papers with any first-time author falls in 2026 in all three fields. Among papers that do have a first-time author, more are solo-authored, with the largest change in computer science (3.7% → 6.7%). |
| `robust_monthly.csv` | Was 2026 a rush to submit before the 1 October 2026 cap? | No. Monthly maths submissions climb from July to September 2026, and October, the first month of the cap, is higher still (8,850, against 4,055 in October 2025). November 2026 is incomplete in the snapshot. |

## Caveats

- Author name keys are approximate (see above, and the name-key check under Robustness checks).
- From 31 October 2025, arXiv's computer science section stopped accepting review and position papers unless they have passed peer review. If this has any effect, it lowers computer science output in 2026.
- arXiv is moderated, and new authors need an endorsement before they can post. This may limit how fast new entrants can grow.
- The rise in reading load from 2010 to 2015 partly reflects mathematicians and physicists adopting arXiv during that period.
- These are descriptive counts. They do not show that AI tools caused the 2026 changes.

## Reference

Tenopir, C., King, D. W., Christian, L. & Volentine, R. (2015). Scholarly article seeking, reading, and use: a continuing evolution from print to electronic in the sciences and social sciences. *Learned Publishing* 28, 93–105. https://doi.org/10.1087/20150203
