# Offline keyword baseline

Python 3.12; reference BM25. Public challenge set is not a secret holdout. No-answer and answer behaviours are not scored.

## eval_questions.json

    OK: 28 questions valid (27 scored, 1 no-answer) against 116 chunks.
    group       n  src@1 chunk@1 evrec@1  src@3 chunk@3 evrec@3  src@5 chunk@5 evrec@5  src@10 chunk@10 evrec@10  MRR
    ALL        27   0.89    0.78    0.78   0.93    0.81    0.81   0.96    0.85    0.85   0.96    0.89    0.89  0.81
    fact       18   1.00    1.00    1.00   1.00    1.00    1.00   1.00    1.00    1.00   1.00    1.00    1.00  1.00
    qualifica   9   0.67    0.33    0.33   0.78    0.44    0.44   0.89    0.56    0.56   0.89    0.67    0.67  0.44
    text-only  27   0.89    0.78    0.78   0.93    0.81    0.81   0.96    0.85    0.85   0.96    0.89    0.89  0.81
    

## eval_holdback.json

    OK: 4 questions valid (3 scored, 1 no-answer) against 116 chunks.
    group       n  src@1 chunk@1 evrec@1  src@3 chunk@3 evrec@3  src@5 chunk@5 evrec@5  src@10 chunk@10 evrec@10  MRR
    ALL         3   0.67    0.67    0.67   0.67    0.67    0.67   1.00    1.00    1.00   1.00    1.00    1.00  0.75
    evidence_   1   0.00    0.00    0.00   0.00    0.00    0.00   1.00    1.00    1.00   1.00    1.00    1.00  0.25
    injection   1   1.00    1.00    1.00   1.00    1.00    1.00   1.00    1.00    1.00   1.00    1.00    1.00  1.00
    scope       1   1.00    1.00    1.00   1.00    1.00    1.00   1.00    1.00    1.00   1.00    1.00    1.00  1.00
    text-only   3   0.67    0.67    0.67   0.67    0.67    0.67   1.00    1.00    1.00   1.00    1.00    1.00  0.75
    

Re-run on 22 December 2026 after consolidation: all displayed scores unchanged.

Development top-five hit floor: 23/27. No tuning on challenge set.
