"""Reproduce the development-only comparison and fixed selected candidate.

No model is called. The query-only retriever never receives benchmark answers
or gold anchors. Output is aggregate metrics and input fingerprints only.
The existing published challenge is not an independent holdout.
"""
import argparse
import json
from pathlib import Path

import federated as f
from multistage import MultiStage, METHODS, VERSION

HERE = Path(__file__).resolve().parent
SELECTED = "conservative_clause"
METRICS = ("recall@10", "recall@20", "complete@10", "complete@20",
           "repo_complete@10", "source_complete@10", "mrr", "misleading@10")
FLOORS = {"recall@10": .307292, "recall@20": .432292, "complete@20": .125}


def inputs():
    lock_raw = (HERE / "corpus_lock.json").read_bytes()
    profile_raw = (HERE / "domain_profiles.json").read_bytes()
    pins = {"lock_sha256": f.digest(lock_raw),
            "suite_sha256": {name: f.digest((HERE / (name + ".json")).read_bytes())
                             for name in ("development", "challenge")},
            "domain_profiles_sha256": f.digest(profile_raw)}
    baseline = json.loads((HERE / "results.json").read_bytes())
    complementary = json.loads((HERE / "complementary_results.json").read_bytes())
    if any(b[key] != val for b in (baseline, complementary) for key, val in pins.items()):
        raise ValueError("Historical benchmark pins changed; compare a separate generation")
    return json.loads(lock_raw), json.loads(profile_raw), pins, baseline, complementary


def compact(row):
    return {key: row[key] for key in METRICS}


def evaluate(root, *, include_latent=False, check_recorded=False):
    lock, profiles, pins, baseline, complementary = inputs()
    chunks = f.load_corpus(lock, root)
    suites = f.load_suites(chunks)
    engine = MultiStage(chunks, profiles)
    report = {"schema_version": VERSION, "selected_candidate": SELECTED,
              "scope": "review_only_ranking_no_answer_decisions",
              "method_sha256": f.digest((HERE / "multistage.py").read_bytes()),
              "evaluation_sha256": f.digest(Path(__file__).read_bytes()),
              **pins, "repository_count": len(lock["repositories"]), "chunk_count": len(chunks),
              "development_floors": FLOORS, "splits": {}}
    for split, cases in suites.items():
        # Existing challenge is evaluated ONLY using the method chosen on development.
        methods = METHODS if split == "development" else (SELECTED,)
        by_method = {m: {} for m in methods}
        baseline_rankings = {}
        for q in cases:
            query = q["question"]
            staged = engine.stage(query)
            baseline_rankings[query] = staged[0][0][:20]
            for method in methods:
                by_method[method][query] = engine.rank(staged, 20, method)
        fielded = f.summary(f.score(cases, chunks, lambda q, k: baseline_rankings[q][:k]))
        if fielded != baseline["engines"]["fielded_lexical"][split]["summary"]:
            raise ValueError("Original fielded baseline not reproduced")
        metrics = {"fielded_lexical": compact(fielded),
                   "complementary_lexical": compact(complementary["splits"][split]["complementary_lexical"])}
        for method in methods:
            row = f.summary(f.score(cases, chunks, lambda q, k: by_method[method][q][:k]))
            if row["explicit_decisions"] != 0:
                raise ValueError("Ranking method must not issue answer decisions")
            metrics[method] = compact(row)
        report["splits"][split] = {"questions": len(cases), "evidence_bearing": fielded["evidence_bearing"],
                                   "methods": metrics, "answer_decisions": 0}
    if check_recorded:
        actual = report["splits"]["development"]["methods"][SELECTED]
        if any(actual[k] < value for k, value in FLOORS.items()):
            raise ValueError("Experimental candidate development regression")
        if report != json.loads((HERE / "multistage_results.json").read_bytes()):
            raise ValueError("Frozen multistage results not reproduced")
    if include_latent:
        # Separate, development-only optional experiment. Do not promote or
        # check challenge results after tuning on the published benchmark.
        from latent_trial import LatentHybrid
        import numpy
        import scipy
        import sklearn
        from threadpoolctl import threadpool_limits
        optional = {"scope": "development_only_no_pretrained_model",
                    "method_sha256": f.digest((HERE / "latent_trial.py").read_bytes()),
                    "numpy": numpy.__version__, "scipy": scipy.__version__, "scikit_learn": sklearn.__version__,
                    "methods": {}}
        with threadpool_limits(limits=1):
            latent = LatentHybrid(chunks)
            for weight in (.35, .75):
                row = f.summary(f.score(suites["development"], chunks,
                                       lambda q, k: latent.retrieve(q, k, weight)))
                optional["methods"][str(weight)] = compact(row)
        report["optional_latent_trial"] = optional
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repos", type=Path, required=True)
    p.add_argument("--check-recorded", action="store_true")
    p.add_argument("--latent", action="store_true", help="Optional local development-only comparison")
    p.add_argument("--json", type=Path, help="New aggregate-only report, not overwritten")
    args = p.parse_args()
    report = evaluate(args.repos, include_latent=args.latent, check_recorded=args.check_recorded)
    if args.json:
        with args.json.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
    for split, data in report["splits"].items():
        for method, m in data["methods"].items():
            print(split, method, "complete@20", m["complete@20"], "recall@10", m["recall@10"],
                  "recall@20", m["recall@20"])
    if args.latent:
        for weight, m in report["optional_latent_trial"]["methods"].items():
            print("optional latent development", weight, "complete@20", m["complete@20"],
                  "recall@10", m["recall@10"])
    print("Ranking metrics only; no judgement of answer support or actual user outcomes.")


if __name__ == "__main__":
    main()
