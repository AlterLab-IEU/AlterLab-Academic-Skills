# Live canary

Ordinary CI never calls a model, so a change can pass every check and still break what a skill
does with a live model. The canary is a small, fixed set of eval cases (`cases.txt`) that runs
against a live model, one run per arm, and a gate (`scripts/canary_gate.py`) that decides
whether the result is good enough. Added after the 2026-12 audit (finding #2).

## The set

Twelve cases, one per domain for 12 of the 18 domains. Every case triggers its skill, needs no
key, account or reachable host (`requires`), checks no artifacts, takes at most one fixture,
grants no `WebFetch`/`WebSearch`, and asks for no long-form deliverable. `cases.txt` names them
as `skill:eval-id`; edit it with a reason in the commit message.

## Running it

```bash
# Locally, on a Claude Code login (no API key needed)
uv run --frozen python scripts/run_evals.py --behavioral --runs 1 \
    --case-file benchmarks/canary/cases.txt --results-dir canary-results
python3 scripts/canary_gate.py canary-results

# In CI (needs the ANTHROPIC_API_KEY repo secret)
gh workflow run pytest.yml -f live=canary
```

A maintainer can also add the `live-canary` label to a pull request. The release workflow runs
the canary before it builds anything: a failing canary stops the release, and when the secret
is not set the release notes say the canary was not run.

## The gate

`canary_gate.py` reads the run's record and passes it when:

- the record is a canary run (exactly the cases in `cases.txt`);
- at least 10 of the 12 cases got a verdict (PASS or FAIL) on the skilled arm;
- at least 75% of the graded cases passed.

One run per case on a stochastic model means a FAIL now and then is expected. At the suite's
historical 90% pass rate (schema 1), all twelve pass only about 28% of the time, and losing four
or more, which fails the gate, happens by chance in about 3% of runs. The thresholds are
provisional until the first canary runs set a baseline.

The canary is a smoke test, not a measurement. The full behavioral suite
(`gh workflow run pytest.yml`, or locally per skill) is the measurement, and its results are
published with `scripts/publish_eval_records.py`.
