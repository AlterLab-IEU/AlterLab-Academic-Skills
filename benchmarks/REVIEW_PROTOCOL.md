# Expert review of benchmark answer keys

A benchmark is only as good as its answer keys. The five tasks in this folder were written for
the suite, four of them drafted by a Claude agent, and the same model family that wrote the
keys is the one being scored, so a shared blind spot would never show up as an error. The 2026-12
audit asked for answer keys checked by domain experts outside that loop (finding #10). This page
is how a task gets there, and `task.json` records where each task stands.

## What `review` records

Every `task.json` carries a `review` block; `scripts/run_benchmark.py` refuses a task without
one, and every result file reports it as `answer_key_review`.

```json
"review": {
  "status": "expert-reviewed",
  "reviewers": [
    {"name": "Dr. A. Reviewer", "affiliation": "Department of Nursing, Example University",
     "field": "systematic reviews in nursing", "date": "2027-02-14",
     "scope": "all 3 cases: every label and anchor; protocol eligibility criteria",
     "conflicts": "none"}
  ],
  "note": "Two labels changed after review (B7, C2); see commit 1a2b3c4."
}
```

| `status` | Meaning |
|---|---|
| `author` | Written and checked only by the suite's authors (today: all five tasks). |
| `expert-reviewed` | At least one named domain expert outside the authoring loop checked the answer keys; every reviewer field is filled. |

## Who can review

Someone who does this work professionally in the task's field (the `domain` line of the task),
who did not write the task, and who is not paid by or reporting to its author for this review.
Name a conflict when there is one (a co-author, the same department); it does not disqualify,
it is recorded.

## What the reviewer checks

1. **The fixtures are plausible** for the field: nothing a practitioner would find impossible.
2. **Every expected label or number** against the fixture and the field's own standard (PRISMA
   2020, the ÜAK tables, the test-selection rules, the reporting guideline named in the task).
   For a number, recompute it.
3. **Every anchor** points at the text that justifies the answer.
4. **Ambiguity**: an item a competent expert could label two ways is rewritten or removed, not
   kept with one "right" answer.

The reviewer returns, per item: agree, disagree (with the correct answer and the reason), or
ambiguous. A disagreement changes the key in a commit that names the reviewer's finding.

## After review

Set `status` to `expert-reviewed`, fill `reviewers`, and say in `note` what changed. Results
scored against a key before its review are not comparable with results after it; publish them
as separate runs (`scripts/publish_eval_records.py`).
