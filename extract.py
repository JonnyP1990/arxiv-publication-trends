"""Step 1. Trim the arXiv metadata snapshot to the fields the analysis uses.

Input:  the Kaggle "Cornell-University/arxiv" snapshot (arxiv-metadata-oai-snapshot.json,
        one JSON record per line). Kaggle overwrites it weekly, so the trimmed extract
        written here is the archived input of record (arXiv metadata is CC0).
Output: data/arxiv_extract.jsonl.gz  one line per paper:
            {"id", "v1": "YYYY-MM", "categories", "authors_parsed"}
        data/extract_info.json       SHA-256 of the input, record counts, latest v1 month.

Usage:  python extract.py path/to/arxiv-metadata-oai-snapshot.json
"""
import gzip
import hashlib
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def v1_month(rec):
    """Year and month of the first version, from versions[0].created
    (e.g. "Mon, 2 Apr 2007 19:18:42 GMT")."""
    try:
        p = rec["versions"][0]["created"].split()
        return int(p[3]), MONTHS[p[2]]
    except (KeyError, IndexError, ValueError):
        return None


def main(path):
    DATA.mkdir(exist_ok=True)
    sha, n_in, n_out, latest = hashlib.sha256(), 0, 0, (0, 0)
    with open(path, "rb") as fh, gzip.open(DATA / "arxiv_extract.jsonl.gz", "wt", encoding="utf8") as out:
        for raw in fh:
            sha.update(raw)
            n_in += 1
            r = json.loads(raw)
            d = v1_month(r)
            if not d:
                continue
            latest = max(latest, d)
            out.write(json.dumps({"id": r["id"], "v1": f"{d[0]:04d}-{d[1]:02d}",
                                  "categories": r["categories"],
                                  "authors_parsed": r.get("authors_parsed") or []},
                                 ensure_ascii=False) + "\n")
            n_out += 1
    info = {"input_file": Path(path).name, "input_sha256": sha.hexdigest(),
            "records_in": n_in, "records_with_v1_date": n_out,
            "latest_v1_month": f"{latest[0]:04d}-{latest[1]:02d}"}
    (DATA / "extract_info.json").write_text(json.dumps(info, indent=2))
    print(info)


if __name__ == "__main__":
    main(sys.argv[1])
