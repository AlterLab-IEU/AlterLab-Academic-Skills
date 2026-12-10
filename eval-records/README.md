# Published eval records

Each folder here is one published evaluation run: the sanitized `run_evals.py` records it was
computed from (`records/*.json.gz`), the summary `aggregate_results.py` produced from them
(`summary.md`, `summary.json`), and `MANIFEST.json` with every file's sha256 and the exact
aggregation command.

Anyone can check a published figure:

```bash
uv run python scripts/publish_eval_records.py verify            # every run here
uv run python scripts/publish_eval_records.py verify eval-records/<run-id>
```

`verify` re-hashes every file and recomputes each summary from the published records alone;
CI runs it on every change. How a run is published, and what sanitizing does, is in
[`docs/eval-aggregation.md`](../docs/eval-aggregation.md#publishing-records-scriptspublish_eval_recordspy).

No run has been published yet. The figures in
[`docs/behavioral-results.md`](../docs/behavioral-results.md) predate this folder and cannot be
recomputed from the repository.
