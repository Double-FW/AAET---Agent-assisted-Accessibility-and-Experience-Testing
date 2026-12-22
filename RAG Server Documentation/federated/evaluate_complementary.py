"""Measure the frozen complementary candidate on the unchanged 20-domain snapshot.

The reported historical challenge is published, not a blind holdout.
No source text, gold answer values or derived corpus are written by this runner.
"""
import argparse
import json
from pathlib import Path

import federated as f
from complementary import ComplementaryLexical, VERSION

HERE = Path(__file__).resolve().parent
METRICS = ("recall@5", "recall@10", "recall@20", "complete@10", "complete@20",
           "repo_complete@10", "source_complete@10", "repo_evidence_recall@20",
           "mrr", "misleading@10")


def evaluate(root, check_floor=False):
    lock_bytes = (HERE / "corpus_lock.json").read_bytes()
    lock = json.loads(lock_bytes)
    chunks = f.load_corpus(lock, root)
    suites = f.load_suites(chunks)
    profiles_bytes = (HERE / "domain_profiles.json").read_bytes()
    profiles = json.loads(profiles_bytes)
    # Compare to the original published baseline after verifying the same experiment inputs.
    old = json.loads((HERE / "results.json").read_bytes())
    pins = {
        "lock_sha256": f.digest(lock_bytes),
        "suite_sha256": {n: f.digest((HERE / (n + ".json")).read_bytes()) for n in suites},
        "domain_profiles_sha256": f.digest(profiles_bytes),
    }
    if any(old[key] != value for key, value in pins.items()):
        raise ValueError("Historical comparison inputs differ; do not silently repin")
    report = {"schema_version": "1.0.0", "method_version": VERSION,
              "method_sha256": f.digest((HERE / "complementary.py").read_bytes()), **pins,
              "scope": "ranking_only_review", "repository_count": len(lock["repositories"]),
              "source_count": sum(r["source_count"] for r in lock["repositories"]),
              "chunk_count": len(chunks), "splits": {}}
    candidate = ComplementaryLexical(chunks, profiles)
    fielded = f.v2.FieldedLexical(chunks)
    for split, qs in suites.items():
        a = f.summary(f.score(qs, chunks, fielded.retrieve))
        b = f.summary(f.score(qs, chunks, candidate.retrieve))
        original = old["engines"]["fielded_lexical"][split]["summary"]
        if a != original:
            raise ValueError("Historical fielded summary not reproduced: " + split)
        report["splits"][split] = {
            "questions": a["questions"], "evidence_bearing": a["evidence_bearing"],
            "fielded_lexical": {k: a[k] for k in METRICS},
            "complementary_lexical": {k: b[k] for k in METRICS},
            "delta": {k: None if a[k] is None or b[k] is None else round(b[k] - a[k], 6)
                      for k in METRICS},
            "explicit_answer_decisions": b["explicit_decisions"],
        }
    if check_floor:
        floors = json.loads((HERE / "complementary_floors.json").read_bytes())
        # Development floors are regression protection, not evidence of adoption.
        for key, floor in floors.items():
            actual = report["splits"]["development"]["complementary_lexical"][key]
            if actual is None or actual < floor:
                raise ValueError("Experimental development regression: " + key)
        saved = json.loads((HERE / "complementary_results.json").read_bytes())
        if saved != report:
            raise ValueError("Frozen experimental summary not reproduced; review before updating")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos", type=Path, required=True)
    parser.add_argument("--check-floor", action="store_true")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    result = evaluate(args.repos, args.check_floor)
    if args.json:
        # Caller chooses private/local output; never overwrite an existing report.
        with args.json.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
    for name, split in result["splits"].items():
        row = split["complementary_lexical"]
        print(name, "recall@10", row["recall@10"], "complete@20", row["complete@20"],
              "repo_complete@10", row["repo_complete@10"])
    print("Ranking comparison only; no answer decisions or production approval.")


if __name__ == "__main__":
    main()
