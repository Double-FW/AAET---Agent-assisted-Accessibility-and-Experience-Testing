# Historical 19-repository generation

These files preserve the earlier measured baseline unchanged: [lock](corpus_lock.json), [profiles](domain_profiles.json), [development](development.json), [challenge](challenge.json), [floors](floors.json), [results](results.json) and [report](Baseline_Results.md). The 20-repository generation adds the Little Book rather than replacing this evidence. Run from the parent directory with: python federated.py --generation-dir baseline_19 --repos /path/to/clones --check-floor. The same ranking implementation is used; old corpus and profiles remain locked.
