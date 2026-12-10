# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [4.2.0] — 2026-12-10

### Reliability repair after the 2026-12 external audit

An outside audit of 4.1.0 (static, on `84fc282`) raised twelve findings. Each was checked against
the code before anything changed; three reproduced as defects (#5, #7, #8) and two turned out
wider than reported (#4, #12).

**Fixed**

- **One YAML reader for every script (#7).** Eight hand-written frontmatter readers disagreed
  with YAML and with each other. `skills.json` shipped seven `compatibility` values with literal
  `\"` escapes (scvi-tools, pdf-explore, generate-image, infographics, scientific-schematics,
  paper-2-web, scientific-slides); `gen_catalog` read nested contributor keys as `metadata.org` /
  `metadata.role`; a single-quoted description kept its quotes. `scripts/skill_frontmatter.py`
  replaces all eight and is checked against PyYAML on every SKILL.md and agent file.
- **Two paper-reviewer agents had frontmatter strict YAML rejects** (`domain_reviewer_agent`,
  `methodology_reviewer_agent`); their descriptions are now quoted.
- **Every headline count must equal the catalog (#8).** The check passed when the total was merely
  among the numbers found. Now every headline skill and domain count in the READMEs, CLAUDE.md,
  pyproject.toml, package.json, marketplace.json and CITATION.cff must match.
- **Reinstalling never leaves less than before (#5).** `install()` deleted a skill folder before
  rendering the new one, so a failed render left nothing, and files a user added were lost. It now
  renders every skill first, stages, checks, swaps with renames and rolls back on failure; files
  the user added or changed are copied to `<dest>/.alterlab-backup/`.
- **Eval arms no longer see undeclared credentials (#4).** Both arms inherited the runner's whole
  environment, so a "keyless" case could pass on a key set on the runner. Credential-shaped
  variables are withheld unless the case declares `requires: env:NAME`; each case records what
  was withheld (names only).
- **Three install lines named packages PyPI does not have** (found by #12):
  `alterlab-neuropixels` (`spykingcircus` → `spikeinterface[spykingcircus2]`, `unitmatch` →
  `UnitMatchPy`, and a UnitMatch usage example for an API the package does not have) and
  `alterlab-lamindb` (`lamindb-clinical` → `omop`). Skill versions 1.1.1 and 1.1.2.

**Added**

- **Security scan reads shipped Markdown (#3).** Runnable code blocks in the 1,404 shipped
  Markdown files, more secret shapes in every shipped text file, hidden Unicode controls and
  instruction-override phrases. `SECURITY_SCAN.md` now says it is a pattern scan and lists what it
  does not cover. Nothing was found.
- **Prompt-injection eval cases** (`injection-*`) for `alterlab-paper-reviewer` and
  `alterlab-citation-verifier`.
- **Runtime dependency manifest (#12).** `RUNTIME_DEPENDENCIES.md`: 245 packages skills install at
  run time, 184 with no version bound, the newest PyPI release on the recorded date; CI fails when a
  skill installs a name PyPI does not have. Releases attach `runtime-dependencies.json`. Every
  `uv run` in CI uses `--frozen`.
- **Live canary (#2).** Twelve keyless cases run live on demand, on PRs labelled `live-canary`,
  and before every release; a failing canary stops the release.
- **Publishing eval records (#1).** `scripts/publish_eval_records.py` stores sanitized records
  with a hash manifest under `eval-records/`; CI recomputes every published summary. No run is
  published yet; the 4.x figures remain the maintainer's report.
- **Real-loader discovery (#9).** `scripts/loader_activation.py` installs each profile into the
  real Claude Code loader: every profile registers every skill (241/241 for the full bundle,
  CLI 2.1.341), checked in CI. Activation through the real `Skill` tool has a harness; not run yet.
- **A newcomer's first screen** in the README (English and Turkish): what a skill is, what
  happens when you ask, a real citation-check example, a glossary, and a table that points each
  reader (Claude Code, the Claude app, another agent) to the right install.
- **Answer-key review records and outside cases (#10, #11).** Every benchmark task records who
  checked its answer keys (all five: the authors only); `benchmarks/REVIEW_PROTOCOL.md`; a
  "Case that breaks a skill" issue form for outside researchers.

**Not done here:** the live runs these tools make possible (canary, activation, the five
workflows never run live, a schema-2 re-run to publish), expert review of the answer keys, and
version bounds in skill text (it would change 100+ skills, so it waits for their eval re-run).

### Fixed — `alterlab-qualitative-methods` (skill 1.1.1)

Reported in #29 and first fixed in #30 by neverbiasu. Each finding was reproduced on 4.1.0
(`3ab6d03`) before it was changed.

- **The thematic-network recipe no longer fails in a clean folder.** It saved to
  `figures/thematic_network.png` without creating `figures/`, so it ended in `FileNotFoundError`.
  It now creates the folder first. (#30)
- **`references/python_workflows.md` names its packages** (`pandas`, `scikit-learn`, `networkx`,
  `matplotlib`) with one install line. (#30)
- **One year for Braun & Clarke's *Thematic analysis: A practical guide*.**
  `references/qualitative-frameworks.md` cited 2021 and `SKILL.md` 2022. Both now use 2022 (#30),
  the copyright year and the year the authors cite it under (Sage released it in October 2021).
  The 2019 paper the frameworks heading cites is now in that file's reference list.
- **Each recipe runs on its own.** The word-frequency recipe used a `transcripts` variable that
  only the coding recipe defined (`NameError` when run alone); it now loads the transcripts itself.
- **The coding recipe handles thin input.** With no transcripts it stopped at
  `ValueError: No objects to concatenate`, and with transcripts that matched no keyword at
  `KeyError: 'code'`. It now stops with a message naming the expected files, and returns an empty
  table when nothing matches.
- **The thematic-network figure is readable.** `spring_layout(k=2)` spread the nodes so far that
  edges crossed each other and ran across unrelated theme nodes (7 crossing pairs on networkx
  3.7); the default spacing gives three clusters with no crossings. The `tight_layout()` call,
  which only raised a warning on this figure, is gone.
- New `tests/test_qualitative_methods_recipes.py` checks, without the recipe packages, that every
  recipe block stands alone, creates its output folder before saving, that the install line names
  all four packages, and that the book is cited under one year.

## [4.1.0] — 2026-11-05

A second reliability repair, prompted by an external review of 4.0.0 (commit `6fa2616`). Every
finding was reproduced on that commit before it was changed; the mapping of all 20 findings to
fixes, tests and remaining limits is in
[`docs/reliability-review-4.0.0.md`](docs/reliability-review-4.0.0.md). No skills were added
or removed. This release changes report schemas and status vocabulary (see *Compatibility*).

### Changed — citation verification (`alterlab-citation-verifier`, tool 2.0.0, report schema 2)

- **Existence and metadata are separate.** A DOI that resolves no longer clears the cited
  metadata: an author the record does not list makes the entry `PAC` (flag
  `UNSUPPORTED_AUTHOR`, names in `metadata.authors.unsupported`). "et al." and BibTeX "and
  others" are honoured; missing record metadata is `unknown` / `not_checked`, never agreement.
- **Surnames are compared token-wise**, never by substring ("Li" no longer matches "Williams"),
  with explicit variants: accents, LaTeX, German umlauts, particles, compound surnames,
  organisations by name or acronym.
- **Absence from indexes is not fabrication.** It is `NOT_FOUND` (run verdict
  `REVIEW_REQUIRED`); an unregistered DOI or nonexistent arXiv ID is `ID_INVALID`. The script
  no longer emits `TF`, which is reserved for an analyst's conclusion after a documented manual
  search. Malformed DOIs are reported.
- **One unreachable source no longer stops verification**: it is recorded as not checked, the
  other sources are still asked, and the host is paused for 60 s.
- **Retraction status is three-state** (`flagged`, `not_flagged_in_checked_sources`,
  `unknown`) with the sources that answered and the time; `retracted` is `null` when unknown.
- The citation-audit workflow reports `NOT_FOUND` and `ID_INVALID` instead of relabelling
  absence as `TF`, and counts found works whose retraction status is unknown.

### Changed — scholarly retrieval (`alterlab-research-lookup`, output schema 2)

- Query terms keep every script (Turkish, Greek, CJK); nothing is transliterated.
- Explicit search syntax (`--terms`, quotes, AND / OR / NOT, parentheses) is parsed and
  translated per index; where an index cannot express it the query is labelled approximate or
  the index is skipped with a reason (`query_translation`).
- De-duplication never merges on an empty or truncated key; preprint and published versions
  with different DOIs stay separate; every merged record keeps `merged_from` provenance.
- The default order is relevance; `--rank cited` orders by one declared index (`--cite-index`).
  `--rank auto` was removed.
- New `--since` / `--until`, translated per index and re-checked client-side; "recent"
  wording is disclosed, never turned into a hidden filter.

### Changed — presentation validation (`alterlab-scientific-slides`)

- `validate_presentation.py` reports `status` valid / invalid / blocked / partial with a
  `checks` list and exits 0 / 1 / 2 / 3. A missing required parser, an unsupported format
  (including `.ppt`) or a missing compiler is `blocked`, never a pass; `valid` is true only for
  status valid. `--json` added.
- PPTX font sizes are resolved through the inheritance chain (paragraph, list styles, layout and
  master placeholders, master text styles, presentation default, autofit); grouped shapes and
  table cells are checked; unresolved sizes make the check incomplete.

### Changed — evaluation tooling

- `run_benchmark.py` (scoring schema 2): conflicting duplicate answers for one item are
  `unresolved_conflict`, never correct; evidence text is kept; label accuracy is reported
  separately from two deterministic evidence checks, other evidence is `needs_review`
  (`--export-evidence-review`). Published benchmark numbers are schema 1 and not directly
  comparable.
- `run_evals.py` (results schema 2): `--regrade` exit codes now reflect every requested file
  (0 / 1 / 2 / 3, as `--behavioral`); `--judge` applies to `--behavioral` (default `substance`)
  and is recorded with its prompt hash; both arms are graded on identical substantive criteria,
  with routing and skill-vocabulary assertions as separate dimensions; `--audit-rubrics` lists
  rubric text that requires internal names; declared output files are checked by
  `scripts/artifact_checks.py` before the workspace is deleted and stored with hashes.
- New `scripts/aggregate_results.py`: reproducible summaries from versioned records with
  explicit selection rules and denominators. The raw records behind the published 4.0.0 totals
  are not in the repository, so those totals cannot be reconstructed from this checkout.
- New `scripts/activation_eval.py` with 40 hand-written activation cases (English and Turkish,
  ambiguous, distractor and unavailable-skill cases over realistic install profiles).
- New `scripts/check_workflow_run.py` and minimal fixtures for the seven dynamic workflows.
- Dev dependencies gain `python-pptx`, `pypdf` and `pymupdf<2`, so the slide-validator tests run
  instead of skipping.

### Live validation recorded (2026-11-05, Claude Code CLI login, no API key)

- Activation set, one vote per case: 39 / 40 counted successes; one false activation
  (`docs/activation.md`, raw records in `benchmarks/activation/results/`).
- Judge calibration: literal 12 / 13, substance 13 / 13 (`docs/evals.md`).
- Dynamic workflows: see `docs/workflow-validation.md` for which workflows were run live and
  which remain dry-run only.

### Compatibility

- Citation verifier: consumers that treated `TF` as "absent from the indexes" must read
  `NOT_FOUND` / `ID_INVALID`; `summary.verdict` can now be `REVIEW_REQUIRED`; `retracted` can
  be `null`. All v1 keys are still present.
- citation-audit workflow: `counts.TF` is gone; read `counts.NOT_FOUND` and `counts.ID_INVALID`.
- Research lookup: the default order changed from citation count to relevance; `--rank auto`
  is an error.
- Slide validator: exit codes and the meaning of `valid` changed.
- Eval results: `run_evals.py` writes `schema_version` 2; the default rubric judge for
  `--behavioral` is now `substance`, so new runs are not directly comparable with the 4.0.0
  results (literal judge). Use `--judge literal` for comparison.

## [4.0.0] — 2026-11-04

**Why a major version.** These changes alter what existing users, scripts and installs get back:

- **Keys are optional.** Every skill does what it claims with no external API key, account or
  licence; a credential only adds something and is declared in `metadata.credentials`, and
  `scripts/check_keyless.py` fails the suite on a regression. A keyed backend asked for without
  its key exits with a message instead of answering from another backend
  (`alterlab-remote-compute` still requires an explicit `--backend`, so a cluster script is
  never run locally by omission).
- **No contact address by default.** User-Agents and `mailto` parameters no longer carry a
  maintainer email; set `ALTERLAB_CONTACT_EMAIL` or pass `--mailto` to send one.
- **Skills hand off instead of answering.** When a request matches a routing row, the skill
  names the better sibling by id and stops.
- **Statuses, counts and exit codes changed meaning.** `claim_faithfulness.py` never returns
  `VERIFIED`; `verify_citations.py` reports `PARTIAL` and exits `3` when entries go
  unprocessed; workflows return `status: complete | partial | blocked` and count only completed
  or validated work (`claims_checked`, `major_concerns`, `flow.screened`);
  `run_evals.py --behavioral` exits `0`/`1`/`2`/`3`; helper scripts exit `2` on invalid input.
- **A different archive for the Claude app.** `alterlab-<domain>-<version>.zip` is a
  skills-directory bundle, not a claude.ai upload; upload `skill-<name>-<version>.zip`.
  Installs need `python3` and add the skills a selected skill depends on (`--no-deps` to skip).
- **A skill and two MCP servers were removed.** `alterlab-openalex` is gone (241 skills), and
  the `alterlab-core` and `alterlab-databases` plugins no longer bundle the `openalex` and
  `zotero` MCP servers or prompt for their settings (see *Removed*).

A reliability repair: incomplete, failed, or weakly supported work can no longer appear
successfully verified. No skills were added; one was removed (see *Removed*). Prompted by an
external audit; every reported defect was reproduced before it was fixed.

### Live behavioral evaluation

Every skill's eval cases were answered once with the skill and once without it, through the
Claude Code CLI login with no API key, from 2026-10-15 to 2026-11-04. Method, per-domain
results and limits: `docs/behavioral-results.md`.

- 241 of 241 skills, 1,598 cases: 1,532 graded, 50 not runnable here (they need a key,
  connector, host or program the runner lacks), 16 infrastructure errors or refusals.
- With the skill, 1,380 of 1,532 graded cases passed (90.1%); without it, 804 of the
  same cases (52.5%). The skill turned a bare FAIL into a PASS on 571 cases and the reverse
  on 2. The skilled answer faces more checks than the bare one, grading reads only the final
  message, and each case ran once.
- On the 1,525 cases with both a first and a final run, skilled PASS went from 1,109 to 1,325
  (fixes to skills, evals and the harness in between; not a controlled comparison).
- Every case the skill made worse was read by hand, twice. The first pass fixed missing
  routing rows (eleven), two timeouts that were skill defects and the alpha-vantage contact
  prompt. The second pass took the 27 still left: hand-off scope in seven skills, how answers
  report their method in eleven, script and instruction defects (datacommons, scientific-slides,
  matchms, pdb, scvi-tools) and one unregistered DOI in a pubmed eval. 25 of the 27 now
  pass with the skill, and the skill hurts on 2 cases suite-wide.
- `alterlab-openalex`'s cases are not counted (the skill was removed), and every skill that
  used OpenAlex was rewritten and re-run.

### Changed — behavior that can affect existing users

- **Keyless-first, enforced.** Every skill does what it claims with no external API key,
  account or licence: Claude's own tools (WebSearch, WebFetch, Read), keyless public APIs, local
  libraries and simulators, and Claude's own reasoning instead of a second paid LLM. A credential
  only *adds* something (the user's own account or data, a higher rate limit, a paid service the
  user asks for by name) and is declared as `metadata.credentials: "optional: NAME (what it
  adds)"`. 55 skills were rewritten or re-declared for this, among them perplexity, parallel-web,
  research-lookup, bgpt-search, pyzotero, generate-image, infographics, scientific-schematics,
  paper-2-web, fred, alpha-vantage, denario, datacommons, uspto, brenda, cosmic, drugbank,
  pymatgen, hypogenic, modal, remote-compute and the seven lab-platform skills.
  `scripts/check_keyless.py` and `tests/test_keyless.py` fail the suite on any regression. A
  keyed backend that the user asks for and whose key is missing exits with a clear message; it
  never answers silently from another backend.
- **No maintainer email in requests.** The suite no longer sends a hard-coded contact address in
  User-Agents or `mailto` parameters (citation verifier, MCP connectors, DergiPark, TR Dizin, YÖK
  Akademik). A contact address is opt-in via `ALTERLAB_CONTACT_EMAIL` or `--mailto`.
- **Hand-off rule on all 241 skills.** When a request matches a routing row, the skill names the
  better sibling by id in its first line and stops, instead of answering anyway.
- **Behavioral eval confinement.** Answer arms run in a private mount namespace that hides the
  checkout and every worktree, with a private temp root holding only their own workspace, fresh
  scratch dirs, hidden installed plugins and skills, Write/Edit scoped to the workspace, a
  sanitised environment and a tripwire that blocks the run if the checkout changes. Background
  jobs an arm leaves behind are killed when its call ends (the runner is a child subreaper).
- **Behavioral evals** (`scripts/run_evals.py --behavioral`) exit `0` only when every selected
  case produced a verdict and passed; `1` failed, `2` blocked (nothing graded), `3` partial.
  The nightly CI job is gone (it graded 0 of 224 and 0 of 214 cases while showing success,
  because its API key secret was empty); behavioral grading is manual, normally run locally in
  Claude Code. Both arms now run in isolated temp directories with `--safe-mode
  --disable-slash-commands --strict-mcp-config`, so this repo's CLAUDE.md and installed plugins
  no longer prime the baseline. Results are written to `eval-results/` as JSON.
- **`claim_faithfulness.py` never returns `VERIFIED`.** Heuristic support is
  `LEXICAL_MATCH_REQUIRES_REVIEW`; llm-tier support is `MODEL_JUDGED_SUPPORT_REQUIRES_REVIEW`;
  every result has `counts_as_verified: false`, `evidence_scope`, `method`, `requires_review`
  and `fallback_reason`. Guards abstain on wrong figures, reversed or unmatched comparisons,
  population mismatches, and tentative or associational evidence, and veto a model's support.
- **`verify_citations.py` 1.2.0** (`alterlab-citation-verifier` 1.2.0): a new brace-aware
  BibTeX parser (single-line entries, indented closing braces, nested and quoted values,
  `@string`, `@type(...)`, mixed BibTeX + free-form input) with input accounting — every
  detected entry is parsed, rejected (line, key, reason) or unsupported. A run that leaves
  entries unprocessed is `PARTIAL` and exits `3`; it can no longer report PASS.
- **Workflows** (`alterlab-workflows`, and the maintainer `/skill-freshness-audit`) return
  `status: complete | partial | blocked`, `status_reasons`, and a per-stage `coverage` account
  (requested / dispatched / completed / failed / unresolved / retried). A report path is
  returned only after the file is read back. Meaning changes: citation-audit `claims_checked`
  counts returned verdicts (not dispatched claims) and a flag needs two *completed* re-checks
  to count; review-panel `major_concerns` lists validated concerns only, with unchecked ones in
  `unverified`; screening `flow.screened` counts resolved records only, with failed ones kept
  as `unresolved`. "Independent" wording is now "separate": same-model agents are not
  independent verification.
- **Packaging:** `scripts/build_bundles.py` is the single packaging path, used by
  `install.sh`, `release.yml`, and `check_claudeai_compat.py --package`. Installs need
  `python3` and add the skills a selected skill depends on (`--no-deps` to skip). The six
  skills that cite shared handoff files carry byte-identical copies in `<skill>/shared/`.
  Paths in skills are skill-relative; agents and commands use `${CLAUDE_PLUGIN_ROOT}`.
  `alterlab-<domain>-<version>.zip` archives are skills-directory bundles, **not** claude.ai
  uploads; upload `skill-<name>-<version>.zip` instead (frontmatter sanitized, shared files and
  notices included, companions listed in the release notes and `release-manifest.json`).
  Every installed or packaged skill carries `LICENSE`, `NOTICE`, and `THIRD_PARTY_NOTICES.md`.
- **Helper scripts** (`sample_size.py`, `omega.py`, `icr.py`, `tesvik_score.py`,
  `score_docentlik.py`) reject invalid or non-finite input with a message and exit `2`
  instead of printing impossible numbers (e.g. `n = -1024` for `p = 1.2`) or a traceback.
  Outputs for valid inputs are unchanged.

### Added

- Eval runner: a `requires` field (`env:`/`cmd:`/`net:`/`mcp:`; unmet cases are "not runnable
  here", counted apart and never FAIL), `output_contains` lists of alternatives, directory
  fixtures, `--collect-only`, `--wait-on-limit`, `--regrade`, a substance judge with
  `--calibrate-judge` (8 hand-labelled pairs), `--case`, `denied_tools` in run records, and the
  answering endpoint on record. `scripts/eval_sweep.sh` (parallel sweeps with claim locks; a list
  line may carry per-skill arguments), `scripts/defect_scan.py` (missing inputs, denied tools,
  crashed scripts, blocked hosts) and `docs/local-eval-runbook.md` (defect sweeps on a local
  model, never reported as Claude results).
- Eval fixtures for the cases that named input they did not ship (synthetic or clearly
  fictional data, real checkable identifiers for live lookups), with stricter assertions naming
  the facts an answer must find. Fixtures are excluded from every release archive.
- `scripts/run_benchmark.py` and `benchmarks/`: a five-task live benchmark (citation
  integrity, manuscript review, systematic-review screening, analysis checking, doçentlik
  pre-screening) with synthetic fixtures, anchored expected answers, deterministic scoring of
  false approvals, false accusations, and abstentions, and a skilled-vs-bare comparison.
  Results: `docs/benchmark-results.md`.
- `docs/behavioral-results.md`: the live evaluation of every skill, skilled vs bare, per domain,
  with the cases that could not run here, a hand triage of every case the skill made worse, and
  the known limits.
- `benchmarks/harness-canary/`: a test-only skill proving the live harness tells PASS from
  FAIL and delivers bundled files to the skilled arm.
- Tests: fake-CLI behavioral-runner tests, adversarial claim-faithfulness fixtures, 184 BibTeX
  parser tests, workflow fault injection (null, throw, missing/duplicate/unknown IDs, partial
  output, failed report), packaging and isolated-install tests, helper input-domain tests.
- `docs/CATALOG.md` (the per-domain skill tables, moved out of the README).

### Removed

- **`alterlab-openalex`** (databases), so the suite has 241 skills and the databases domain 38.
  OpenAlex now meters keyless use: requests without a key share a $0.10/day budget per IP
  address, and searches and filtered lists fail with HTTP 429 once it is spent, so real use
  needs an OpenAlex account. The suite must work without logging in to a third-party service.
  OpenAlex is removed from the other skills' scripts, instructions, evals and workflows as well.
  Replacements, all keyless: `alterlab-citation-verifier` resolves references against
  Crossref / Semantic Scholar / Europe PMC / arXiv, with Open Library for books (plus doi.org
  and the Retraction Watch flag via Crossref);
  `alterlab-citation-graph` builds citation graphs from OpenCitations + Semantic Scholar;
  `alterlab-research-lookup` handles scholarly search and metadata. Routing rows that named
  `alterlab-openalex` now name research-lookup, citation-graph, pubmed, arxiv or
  citation-verifier.
- **The `openalex` and `zotero` MCP servers** bundled with `alterlab-core` and
  `alterlab-databases`, and their `userConfig` fields (`openalex_api_key`, `zotero_library_id`,
  `zotero_library_type`, `zotero_api_key`), so installing a plugin no longer prompts for a
  credential. The keyless `crossref` server stays. Zotero stays supported through
  `alterlab-pyzotero`'s keyless path: Zotero desktop's local API (`localhost:23119`) and
  exported .bib / CSL-JSON files.

### Fixed — skills and scripts (found by the live sweep)

- research-lookup `--force-backend parallel` quietly answered from Perplexity without the key.
- citation-mgmt `format_bibtex.py` found no entries in a messy `.bib` (now brace-aware, dedupes
  by key, DOI or title+year).
- generate-image lost a paid image when the output folder did not exist; pdf-explore's p-value
  pattern missed `P <`; plotly, seaborn, eda, neurokit2, pyhealth, geo, chembl and others
  documented installs their `allowed-tools` blocked (now install-free `uv run --with` recipes).
- clinical-decision's validator crashed on gene names and its survival script printed a survival
  probability as the median's confidence interval; iso13485's gap analyser counted a quality
  policy as the Quality Manual; pydicom's anonymiser left identifiers nested in sequences and its
  windowing skipped the rescale; treatment-plans' style file printed "Diabetes Treatment Plan /
  23-year-old" on every plan.
- fda's client retried HTTP 429 forever; gene-db's batch lookup returned POLK for POLQ (alias
  match); gtex returned 250 of 655 sQTLs (no paging); reactome overwrote a `.tsv` input with its
  results; alphafold-db downloads failed with curl's default User-Agent; bioservices' KEGG
  `find`/`conv` crash on today's KEGG (REST fallback documented); zinc-db decoded ZINC-22 tranche
  letters wrongly.
- Eval errors corrected against primary sources: a rubric that tied NM_000059 to BRCA1 (it is
  BRCA2), an ENA accession that does not exist, SB3 callback wiring that raises, a dask z-score
  that holds the array in memory, a Levene pre-test the skill advises against, windowing applied
  to raw stored values.
- timesfm's `compatibility` exceeded the 500-character spec limit; remote-compute keeps
  `--backend` required so a cluster script is never run locally by omission.
- Eval runner: arms' background jobs outlived the run and starved later arms; parallel runs
  finishing in the same second could overwrite each other's results file; Anthropic's own API
  host was labelled as a non-Claude endpoint; the CLI's newer acceptable-use refusal ("can't
  help with this … legal/aup") was scored INFRA_ERROR instead of REFUSED; saved results kept
  e-mail addresses that answers echoed from the login context (now `[email redacted]`, reserved
  example domains kept).
- Routing gaps that made the skilled answer worse than the bare model on near-miss requests:
  deep-research (thesis supervision → thesis-supervisor), jaspar (protein-protein interaction
  networks → string-db), literature-review (DOI → BibTeX → citation-mgmt; manuscript prose →
  scientific-writing), scientific-slides (manuscript prose → scientific-writing) and uspto
  (compound look-ups → pubchem); then aeon (it wrote its own Navier-Stokes solver instead of
  naming fluidsim), datacommons (clinical trials → clinicaltrials; bibliometrics →
  research-lookup), histolab (single-cell .h5ad → scanpy), primekg (one molecule's SMILES and
  descriptors → rdkit) and tiledbvcf (differential expression → pydeseq2).
- chembl's broad activity queries (EGFR IC50 ≤ 100 nM is 10,665 records) timed out iterating
  the client 20 records per request; the skill now counts first and pages the REST API at
  `limit=1000`. biorxiv's `--author` scanned a year of bioRxiv (about 1,400 requests) and timed
  out; it now asks Europe PMC's server-side author filter (seconds), with the scan kept as
  `--author-source scan`.
- Services that need a login in practice (found by a probe of every host on a default path):
  Semantic Scholar's shared keyless search pool is exhausted in practice, so it is best-effort
  in citation-verifier and research-lookup, and a reference with no DOI can be TF on Crossref
  plus Europe PMC, arXiv or Open Library; geomaster's only ERA5 route was the Copernicus CDS
  (an account), now Google's public ARCO-ERA5 Zarr store read anonymously; pyhealth assumed
  credentialed MIMIC-IV, now the open MIMIC-IV / eICU demos by default; alpha-vantage's
  fundamentals needed a contact e-mail for www.sec.gov, now contact-free efts.sec.gov and
  data.sec.gov.
- citation-verifier checked a bibliography's heading line and intro paragraph as references;
  once TF no longer waited on Semantic Scholar they would have been reported as fabricated. Text
  that is not a reference is now skipped and counted apart, and a thin free-form entry can be
  unverified at most.

### Fixed — documentation

- README and README.tr-TR rewritten (1,151 → ~200 lines): they state what has and has not been
  checked, drop the "instant expertise" / "expert-level" / "every reference" claims and the
  incorrect claude.ai bundle claims, correct the citation version (2.1.0 → 3.0.1), and explain
  the per-skill licenses (201 MIT; 40 others, including 4 non-commercial CC-BY-NC-4.0 and 7
  GPL/LGPL). PROVENANCE.md counts (180/13 → 242/18) and the catalog site's copy are corrected.


## [3.0.1] — 2026-09-23

A patch release so installed plugins pick up a routing fix: Claude Code refreshes a plugin only
when its version changes, so the fix merged after v3.0.0 reached no existing install.

### Fixed

- **`alterlab-skill-finder` 1.2.0** — tested against the published v3.0.0 plugin with headless
  Claude Code: *"use AlterLab skills"* and `alterflow` routed correctly, but when the best-fit
  skill's plugin was not installed (for example `alterlab-kvkk-dmp` with only
  `alterlab-essentials`), the router called it, got *Unknown skill*, and searched for tools until
  it ran out of turns. It now checks the skill is installed and otherwise names the plugin with
  its install command (`/plugin install alterlab-<domain>@alterlab-academic-skills`, then
  `/reload-plugins`) or the release zip for the Claude app, and offers an installed stopgap.
- The router's domain map named three skills that do not exist (`alterlab-grant-writer`,
  `alterlab-sec-edgar`, `alterlab-irb-consent`); it now names `alterlab-research-grants`,
  `alterlab-edgartools`, and `alterlab-research-ethics`, and lists the skills added in v3.0.0.
  `tests/test_skill_name_refs.py` fails on any backticked `alterlab-*` name in a SKILL.md that is
  not a real skill or plugin.

### Upgrading

`claude plugin marketplace update alterlab-academic-skills`, then
`claude plugin update alterlab-core@alterlab-academic-skills` (or re-upload
`skill-alterlab-skill-finder-3.0.1.zip` in the Claude app).

## [3.0.0] — 2026-09-23

September 2026 refresh for Claude Opus 5.5 and current Claude Code. It fixes two plugins that
could not be installed or loaded in v2.6.x, adds a **workflows** domain whose plugin ships seven
Claude Code dynamic workflows, adds skills for AI-use disclosure and TÜBİTAK BİDEB fellowships
(**3 new skills**, corpus **239 → 242**, **17 → 18** domains), corrects the licence of the four
skills derived from a non-commercial upstream, and re-verifies every skill against the libraries, APIs, standards, and funder rules current on
2026-09-23. Each domain was reviewed by an independent agent that checked claims against the live
package or upstream source and ran code where it could; findings that could not be verified are
left unchanged and listed as such, not guessed.

**Why 3.0.0.** A few changes can break existing setups:

- The bundled **PubMed MCP server is removed**, along with its `ncbi_email` / `ncbi_api_key` plugin
  settings. PubMed stays available through the `alterlab-pubmed` skill, which calls NCBI
  E-utilities directly (optional `NCBI_API_KEY`).
- **Core subagents' tool lists are now enforced**: agents that used to run with every tool run
  only with the tools their role declares.
- The **paper-draft handoff schema** no longer requires `zh_tw` keywords; bilingual fields moved
  to a generic `secondary {lang, …}` (the old keys stay accepted as deprecated aliases). The RQ
  Brief's FINER scores are now on a 1-5 scale.
- `ALTERLAB_MODEL` defaults to `claude-opus-5-5`, and scripts use the request shape current
  models require.
- **Licence correction:** `alterlab-deep-research`, `alterlab-paper-writer`,
  `alterlab-paper-reviewer`, and `alterlab-research-pipeline` now declare `CC-BY-NC-4.0`, the
  licence of the upstream they adapt (they wrongly said MIT), and the `alterlab-core` plugin
  declares `MIT AND CC-BY-NC-4.0`. Commercial use of those four skills needs the upstream
  author's permission.

### Upgrading from 2.x

- **Claude Code plugins:** `claude plugin marketplace update alterlab-academic-skills`, then
  `claude plugin update <plugin>@alterlab-academic-skills` for each installed plugin (or use
  `/plugin` inside Claude Code). Add a free OpenAlex API key with
  `/plugin configure alterlab-core@alterlab-academic-skills`; the old `ncbi_email` /
  `ncbi_api_key` values are simply no longer read.
- **PubMed:** if you used the bundled `pubmed` MCP tools, use the `alterlab-pubmed` skill
  (optionally `export NCBI_API_KEY=...` for 10 requests/second) or a host's PubMed connector.
- **Handoff JSON:** code that writes paper drafts should move `keywords.zh_tw` / `abstract.chinese`
  to `keywords.secondary` / `abstract.secondary` `{lang, …}` (the old keys still validate); RQ
  Brief FINER scores are 1-5.
- **Scripts:** set `ALTERLAB_MODEL` to pin a model other than `claude-opus-5-5`.
- **Claude app (no terminal):** download the new per-skill zips from the v3.0.0 release and
  re-upload the skills you use.
- **Commercial users:** the four core pipeline skills above are CC-BY-NC 4.0; see
  [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). The other 238 skills keep their own
  licences (MIT for most).

### Fixed — plugins and connectors

- **`alterlab-core` could not be installed** from the marketplace: its entry listed agent
  *directories*, which the loader rejects. `agents` now lists the 35 agent files.
- **`alterlab-social-science-workflow` installed but failed to load**: a `strict: false` entry
  declaring components conflicted with the domain's own `plugin.json`. Standalone domains now get
  metadata-only `strict: true` entries. Hook files are auto-discovered instead of declared (the
  file-path form is rejected in marketplace entries).
- **Bundled MCP servers**: the third-party PubMed server died at startup for every user (an
  unpinned `mcp` 2.x broke `mcp-simple-pubmed`'s FastMCP import) and refused to start without a
  contact email, so it is removed (see *Why 3.0.0*). `openalex-mcp` never read the
  `OPENALEX_MAILTO` we set, and OpenAlex retired its mailto pool — plugins gain an optional,
  sensitive **`openalex_api_key`** setting passed as `OPENALEX_BEARER_TOKEN`. Credentials are
  prompted through `userConfig`; the OpenAlex, Crossref, and Zotero servers are pinned to versions
  verified on 2026-09-23, and a real install shows all three connecting.
- **`mcp-servers/`**: every tool whose upstream API returns a JSON array (AlphaFold DB, Reactome,
  …) failed under FastMCP 4 ("structured_content must be a dict"); arrays are now wrapped, and
  `get_alphafold_prediction` returns a compact per-model summary. All 13 tools pass live calls.
- **Core subagents ran with every tool.** All 35 declared `allowed-tools:`, a skill field that
  subagents ignore. They now declare `tools:` per role — reviewers get no `Edit`, so they cannot
  rewrite the manuscript in place — while the seven agents that query scholarly MCP servers keep
  inheriting all tools.
- New loader-contract tests (`tests/test_plugin_manifest.py`) pin all of the above; each fix was
  also verified with `claude plugin validate` and real installs.

### Added

- **`alterlab-workflows` plugin** — seven Claude Code dynamic workflows, run as
  `/alterlab-workflows:<name>`: `citation-audit`, `review-panel`, `claim-stress-test`,
  `systematic-review-screening` (dual blinded screening, Cohen's kappa computed in code),
  `rebuttal`, `grant-mock-panel`, `literature-map`. Independent agents, adversarial re-checks of
  every flag, tallies in code rather than in a model's head.
- **`alterlab-research-workflows`** (240th skill) — documents the workflows and runs the same
  stages as staged playbooks wherever the Workflow runtime is unavailable (claude.ai, the API).
- **`alterlab-ai-use-disclosure`** (writing-tools) — drafts generative-AI disclosure statements
  in English and Turkish for manuscripts, grant proposals, peer review, theses, and figures. A
  venue → policy → placement decision tree covers policies read on 2026-09-23: ICMJE, Springer
  Nature, Elsevier, Wiley, Taylor & Francis, Sage, IEEE, PLOS, arXiv; NIH (NOT-OD-25-132,
  NOT-OD-23-149), NSF, UKRI, ERC, TÜBİTAK; YÖK's 2024 ethics guide; EU AI Act Article 50.
  `scripts/disclosure_builder.py` emits the statement and exits non-zero when a venue forbids
  the declared use (for example, NIH reviewers using AI on applications).
- **`alterlab-tubitak-bideb`** (turkish-academia) — matches researchers to TÜBİTAK BİDEB
  programmes (2219, 2218, 2221, 2232-A/B, 2236-A, 2224-A, 2223-B) from calls read on
  2026-09-23, pre-screens the computable gates (PhD window, age, months in Türkiye, language
  score, call periods) with a stdlib script, and builds the document checklist, a research-plan
  scaffold weighted to the published criteria, and TÜBİTAK's generative-AI disclosure.
- **Dependabot** — weekly GitHub Actions updates and monthly uv dev-tooling updates, grouped
  into one PR each.
- **Bundles** — `alterlab-essentials` (core, workflows, research-tools, writing-tools,
  methodology, databases) and `alterlab-complete` (everything), dependency-only plugins in
  `plugins/`.
- **`scripts/workflow_dryrun.mjs`** — validates a workflow's `meta` literal and runs its whole
  control flow against a mocked runtime in three fake-data modes; `tests/test_workflows.py` and a
  CI step (Node 24) dry-run every script.
- **`/skill-freshness-audit`** (`.claude/workflows/`) — a report-only maintainer workflow that
  finds stale versions, removed APIs, moved endpoints, and retired model IDs, re-verifying each
  finding before reporting it.

### Changed

- **Model convention** — `ALTERLAB_MODEL` defaults to `claude-opus-5-5` (reviewed 2026-09-23).
  `skills/core/shared/model_env.md` documents `openrouter_slug()` (gateway scripts derive
  `anthropic/claude-opus-5.5` instead of storing a second literal) and the request shape current
  models require: adaptive thinking, explicit effort, no sampling parameters, no prefill, no
  forced tool choice.
- **Core orchestration** — `alterlab-workflow-orchestration` 1.1.0 documents the primitives as
  verified on 2026-09-23 (subagent `tools` field, three-level nesting, fork mode, dynamic
  workflows, agent teams); `alterlab-skill-finder` 1.1.0 routes multi-agent jobs to the packaged
  workflows; `alterlab-research-pipeline` 2.7.0 has language-neutral stages and constraints that
  state their reasons instead of shouting.
- **CI** — Actions at current majors on the Node 24 runtime; Spec Conformance now also enforces
  the 500-character `compatibility` limit offline (`check_spec --no-external`); the weekly link
  check no longer skips `alterlab-digital-humanities` (an unanchored `.git` exclude regex matched it).
  Release pages now carry the version's CHANGELOG section (`scripts/release_notes.py`, tested)
  instead of a generic blurb.
- **Docs** — README (EN + TR; the Turkish README gained the missing social-science section),
  project instructions, catalog site, and `CITATION.cff` (stale since 2.1.0) updated.
- **`alterlab-docentlik-eligibility` 2.2.0 covers every ÜAK temel alan** (it modelled only
  Sağlık): TABLO 1–6 and 8–13 of the 2026 Mart term, the latest with per-field criteria, are
  transcribed from ÜAK's own PDFs with verbatim rule quotes and SHA-256 hashes. `--alan` applies
  each field's author-share rule (an equal split in six fields; a narrower *başlıca yazar* in
  Fen, Mühendislik, and Ziraat), the 100/90 totals, the article minimums with their alternative
  routes, and item caps; the remaining minimums come back as a manual checklist. Ambiguous
  wording is flagged, never resolved silently, and the scorer still never issues an ELIGIBLE
  verdict. Sağlık stays the default and reproduces v2.1 results.
- **`alterlab-tubitak-proposal` 1.2.0 adds 3501** (Kariyer Geliştirme): the ≤7-year post-PhD
  window, doçent-or-below, 1,500,000 TL and 36-month caps, and the five evaluation criteria,
  checked against TÜBİTAK's call page on 2026-09-23.
- **`alterlab-paper-writer` 2.6.2** — the AI-tool citation examples follow APA's September 2025
  and MLA's August 2025 guidance instead of the 2023 ChatGPT examples.

### Fixed — licensing

- The four `core/` skills adapted from Imbad0202/academic-research-skills (CC-BY-NC 4.0)
  declared `license: MIT`. They now declare `CC-BY-NC-4.0` (added to the audit's licence
  vocabulary), and `gen_marketplace.py` derives each plugin's licence from its skills instead of
  hard-coding MIT. `THIRD_PARTY_NOTICES.md` and `NOTICE` describe the corrected state, and the
  per-skill licence table is regenerated.
- `alterlab-mermaid` is Apache-2.0 (it ports SuperiorByteWorks-LLC/agent-project), but its
  attribution section said the files were MIT; the notice now matches, and the source is
  credited in `THIRD_PARTY_NOTICES.md`.

### Re-verified — every domain

Every skill gained a routing table naming real sibling skills (and near-miss evals where the
confusion is real). Highlights, by domain:

- **core** — `verify_citations.py` 1.1.0 no longer passes a hijacked DOI (a full reference was
  parsed as a bare DOI), a fabricated title-only reference, or a retraction recorded in
  Crossref's `updated-by`; rate limits now yield `unverified`, never a false TF. Subagent tool
  lists take effect (`tools:`, not the ignored `allowed-tools:`), the FINER scale is one 1-5
  scale, and bilingual abstracts are English plus the author's language (Turkish, Traditional
  Chinese, …) instead of hard-wired zh-TW.
- **databases** — follows retired and moved services (USPTO PEDS/PatentsView → Open Data
  Portal, GWAS Catalog REST v2, COSMIC's scripted downloads, ClinVar's 2025 XML, AlphaFold DB v6
  fields, the retired PharmGKB API host) and fixes silent wrong answers: gnomAD's LOEUF cutoff is
  < 0.45, DepMap's 0/1/2 mutation coding, truncated cBioPortal/FDA/PubMed results, and UniProt,
  JASPAR, and Entrez queries that returned nothing. BRENDA's SOAP calls and the USPTO TSDR key
  header had never worked.
- **bioinformatics** — anndata 0.13, biopython 1.88, deeptools 4.0 (Rust rewrite, removed
  flags), CELLxGENE Census LTS 2025-11-08, ESM at Biohub, AlphaFold 3, boltz 2.2, chai_lab 0.6,
  lamindb 2.10; unverified TODO blocks resolved against upstream; the bioservices workflow no
  longer crashes at import.
- **cheminformatics** — rdkit 2026.03, datamol 0.13, molfeat 1.0, deepchem 2.8, PrimeKG's
  successor OptimusKG; descriptors and metrics that do not exist are gone, and the molecular
  dynamics examples no longer crash or reuse a 4 fs timestep for production.
- **clinical-research** — CONSORT 2025, SPIRIT 2025, ICH E6(R3), CTCAE v6.0, and the FDA QMSR in
  force since 2 Feb 2026; the DICOM anonymizer kept private tags and missed PHI tags.
- **data-science** — pymc 6.3 on ArviZ 1.x (scripts rewritten; model weights were misaligned
  with model names), scikit-learn 1.9, dask 2026.8, polars 1.44 with the 2.0 changes, networkx
  3.7, lightning 2.6.
  Batch B: TimesFM 2.5/3.0 (examples ported off the removed 1.x API and re-run; intervals were
  mislabeled), transformers 5 (TensorFlow removed), zarr 3.4, statsmodels 0.15, torch-geometric
  2.8, stable-baselines3 2.9; vaex examples silently scored training rows as test data.
- **visualization** — matplotlib 3.11, plotly 7.1, Mermaid 12; image-model IDs that returned 404
  replaced (checked against OpenRouter's live list); a failed image review was logged as a
  made-up passing score, and an API key was visible in `ps`.
- **writing-tools** — NIH and NSF 2026 rules, NeurIPS 2026 / ICML 2026 / ICLR 2027 venue
  changes, CONSORT/SPIRIT 2025; about 35 references to template files that never existed
  removed; paper-2-web's documented flags did not parse.
- **domain-specific** — examples that gave wrong numbers fixed (PennyLane's H2 energy in Bohr
  units, geopandas areas in Web Mercator, swapped hillshade trigonometry); Qiskit 2.5, cirq 1.7,
  PennyLane 0.45, astropy 8.0, pymatgen, aeon 1.6.
- **document-tools** — markitdown 0.1.8 (API reference rewritten from the 0.0.x interface),
  open-notebook v1.14 payloads, a valid OpenRouter slug in the snippets.
- **research-tools** — OpenAlex's per-IP metering and API key, Parallel's GA endpoints (extract
  always failed), Perplexity citations that were never captured, research-ethics updates (EO
  14292 and the July 2026 US policy).
- **finance-economics** — edgartools 5.x (SEC fair-access identity; attributes that did not
  exist), FRED's v2 bulk endpoint and retries, denario examples moved off retired default
  models, Alpha Vantage error bodies that arrive with HTTP 200 now raise, Treasury Fiscal Data
  pagination fixed.
- **lab-integrations** — protocols.io endpoints that had been made up were rewritten from the
  official API docs; PyLabRobot 0.2.2 snippets run on its simulator (27 `drop_tips()` calls
  crashed); the LabArchives scripts called methods that do not exist and sent the access
  password in plain text; the Opentrons templates run clean in `opentrons_simulate` 9.1.
- **turkish-academia** — ÜAK Mart 2026 doçentlik rules (the ≥40 rule's scope, başlıca yazar),
  teşvik tables rebuilt from the Yönetmelik, TÜBİTAK 1001/1002-A forms and its generative-AI
  guide, TİTCK committee and permit routing, TR Dizin article requirements, KVKK transfer rules.
- **faculty-life** — AACSB 2026 standards, the January 2026 NIH RPPR guide, Sherpa Romeo → Jisc
  Open Policy Finder, bioRxiv/medRxiv's new DOI prefix 10.64898; NIH report due dates came out up
  to three days late.
- **methodology** — TOP 2025, CONSORT 2025, Welch's t-test by default; routing fix.
- **social-science-workflow** — the 17-skill spine re-verified against current releases
  (Mesa 3.5 among them) with helper-script fixes.

Unverifiable items were left unchanged and noted; proposed new skills from the review are in
[`ROADMAP.md`](ROADMAP.md).

## [2.6.1] — 2026-07-02

### Added

- **One-click per-skill install bundles.** Releases now attach a
  `skill-<name>-<version>.zip` for every individual skill, structured with the skill
  folder at the archive's top level (`<name>/SKILL.md` …) so it drops straight into the
  Claude app (**Customize ▸ Skills → Upload a skill**) — no terminal, no re-zipping.
  `scripts/build_bundles.py` gains `--skills` / `--skills-only` to build these into
  `dist/skills/` locally, `tests/test_bundles.py` locks the structure (every skill
  covered, valid, top-level `SKILL.md`, byte-deterministic), and the README
  "install in the Claude app" path now points non-technical users at these one-file
  downloads.

## [2.6.0] — 2026-07-02

Front-door routing — most users don't know 239 skill names by heart. A new core router turns
*"use AlterLab skills for this"* into the right skill(s), and a keyword launches clarify-first
multi-agent orchestration. **1 new skill** takes the core category **9 → 10** and the corpus
**238 → 239**, still 100% eval coverage across 17 domains.

### Added

- **`alterlab-skill-finder`** — the AlterLab front door and multi-agent launcher. In **Route** mode
  (default) it classifies a task, maps it across all 17 domains via a generated skill index, and
  names the concrete skill(s) it picked (and why) — so users never have to memorize skill names. On
  the **`alterflow`** keyword (aliases `alterresearch` / `ultralab`) it switches to **Orchestrate**
  mode: it first asks a few scoping/clarifying questions, then selects the skills the goal needs and
  runs a dynamic multi-agent workflow composing them (via `alterlab-research-pipeline`,
  `alterlab-ssci-orchestrator`, or `alterlab-workflow-orchestration`). It defers to a named skill
  when the user already knows it, and to `alterlab-workflow-orchestration` when the user is
  hand-designing workflow mechanics.
- **`scripts/gen_skill_index.py`** + **`references/skill_index.md`** — a generated, always-current
  index of every skill grouped by domain with a one-line "use when", the routing table the finder
  reads. A new `tests/test_skill_index.py` and `gen_skill_index.py --check` fail CI if a skill is
  added or renamed without regenerating the index.

### Changed

- **`social-science-workflow` is now a standalone-installable plugin** — the domain folder carries
  its own generated `.claude-plugin/plugin.json` (explicit `skills` array of all 17 skills), so it
  can be used on its own (`claude --plugin-dir skills/social-science-workflow`) in addition to the
  umbrella marketplace install (`/plugin install alterlab-social-science-workflow@alterlab-academic-skills`).
  `gen_marketplace.py` emits and drift-checks it (`STANDALONE_PLUGIN_DOMAINS`); the tooling ignores
  the `.claude-plugin/` dir (skills are discovered by `SKILL.md` presence). Refreshed the domain's
  marketplace blurb to the full 17-skill even-handed spine, and added the missing
  `alterlab-social-science-workflow` to the README's installable-plugins list.

## [2.5.0] — 2026-07-02

Social-science domain expansion — makes `social-science-workflow` methodologically even-handed
(it was quantitative-positivist by construction) and closes a correctness gap (complex-survey
analysis). **6 new skills** take the domain **11 → 17** and the corpus **232 → 238**, still 100%
eval coverage across 17 domains. Every library API was web-verified to its current version before
shipping; where the field standard is R (survey/srvyr, mice, metafor, lme4) and the repo already
shells to R, the R path is documented as authoritative.

### Added — correctness & analysis modules

- **`alterlab-survey-analysis`** — design-based inference for complex-sample surveys (GSS/ANES/
  ESS/DHS): declare a design (weights/strata/PSU/FPC) before estimating; Taylor + replicate-weight
  SEs; post-stratification / raking / GREG; design-adjusted GLMs; correct domain estimation. Uses
  Python samplics (stable) / svy (successor, pin+re-verify) or R survey + srvyr. Fixes the
  falsely-narrow-CI error of analyzing weighted surveys unweighted.
- **`alterlab-qualitative-analysis`** — codebook / thematic / content analysis with intercoder
  reliability done correctly (Krippendorff's alpha primary, + CIs; Cohen/Fleiss kappa), a stdlib
  nominal-alpha calculator with a bootstrap CI, human↔LLM double-coding, and the crucial branch:
  a coefficient for content-analytic coding, consensus-and-reflexivity for reflexive TA.
- **`alterlab-multilevel-models`** — mixed-effects / hierarchical models (statsmodels MixedLM,
  bambi; R lme4 / glmmTMB / brms) that enforces the reporting items reviews find under-reported
  (full fixed+random spec, centering, variance components + ICC, estimation, assumptions,
  comparisons, effect sizes).
- **`alterlab-meta-analysis`** — effect-size pooling under fixed/random effects (statsmodels
  meta_analysis; R metafor), heterogeneity (I²/τ²/Q), forest/funnel plots, publication-bias tests
  (Egger, trim-and-fill), PRISMA reporting.
- **`alterlab-missing-data`** — principled missingness: forces an MCAR/MAR/MNAR statement, then
  MICE with **Rubin's-rules pooling** or FIML (statsmodels MICE, R mice), with the explicit caveat
  that single imputation and sklearn IterativeImputer understate SEs.

### Added — the qualitative validity gate

- **`alterlab-ssci-reflexivity-gate`** — the qualitative analog of the measurement gate: positionality
  + Lincoln & Guba trustworthiness (credibility/transferability/dependability/confirmability),
  fail-closed against ungrounded interpretivist generalization, with a stdlib
  `trustworthiness_checklist.py` linter and a Design-Passport stanza.

### Changed

- **`alterlab-ssci-orchestrator`** (1.0.0 → 1.1.0) — routing table gains the survey / qualitative /
  multilevel / meta-analysis rows and a missing-data cross-cutting step; the measurement stage now
  paradigm-selects `measurement-gate` (quant) vs `reflexivity-gate` (qual); the Design Passport
  gains the positionality/trustworthiness block; `passport.py` routes the new modules.

`confusion_matrix.py` reports zero new routing gaps; the new skills carry near-miss deferrals to
survey-design, text-as-data, measurement-gate, causal-inference, statsmodels, deep-research, and
statistical-analysis.

## [2.4.0] — 2026-07-02

Social-science methods spine — a new **17th domain**, `social-science-workflow`, adds a
stage-gated pipeline of **11 skills**: a thin **orchestrator**, four **discipline-enforcing
validity gates** a study passes through before it is analyzed or written (**design** — pin the
identifying assumption; **measurement** — reliability is not validity; **sampling** —
power/precision/saturation, not a rule of thumb; **inference** — the claim may not exceed the
design), and six pluggable **analysis modules** (causal-inference, SEM/psychometrics, QCA, SNA,
ABM, text-as-data) the orchestrator dispatches to. Each skill ships loaded-on-demand references,
stdlib helper scripts where useful, and vignette-in / routing-out evals with near-miss negatives.
Every analysis-module library was web-verified to its current API before shipping (no invented
flags; QCA has no maintained Python package, so it shells to R). **221 → 232 skills** (new
`social-science-workflow` 0 → 11), 100% eval coverage across 16 → 17 domains.

### Added — validity gates

- **`alterlab-ssci-design-gate`** — routes a study to its design family (experiment / DiD / IV /
  RDD / ITS / fixed-effects / observational / qualitative / mixed) by the data-generating process
  and **pins the identifying assumption** the causal claim rests on before any estimation. Stdlib
  `design_router.py`.
- **`alterlab-ssci-measurement-gate`** — enforces *reliability ≠ validity*: requires McDonald's
  omega (not Cronbach's alpha alone, which assumes tau-equivalence), the four validities, and
  measurement invariance before any cross-group comparison. Routes CFA to the psychometrics module.
- **`alterlab-ssci-sampling-gate`** — gates frame, method, and size, matching the **sizing logic
  to the inference** (a-priori power / precision / saturation) and the generalization claim to the
  sample type. Stdlib `sample_size.py` (Acklam inverse-normal).
- **`alterlab-ssci-inference-gate`** — the terminal auditor: refuses causal language without a
  defended assumption, corrects p-value / CI misreadings, flags uncorrected multiplicity and
  optional stopping, and scopes generalization to the frame. Stdlib `claim_audit.py` linter.

### Added — orchestrator + analysis modules

- **`alterlab-ssci-orchestrator`** — thin stage-gated coordinator; holds a single YAML **Design
  Passport**, enforces gate order with PASS / WARN / BLOCK semantics (design & inference gates are
  fail-closed), and dispatches the right analysis module. Extends `alterlab-workflow-orchestration`;
  does no analysis itself. Stdlib `passport.py` state machine.
- **`alterlab-causal-inference`** — DiD / IV / RDD / panel FE / PSM / CATE via the verified stack
  (statsmodels, linearmodels, pyfixest, DoWhy, EconML, rdrobust); names the identifying assumption,
  estimates, then runs a refutation. Stdlib `estimator_router.py`.
- **`alterlab-sem-psychometrics`** — CFA / SEM / EFA / IRT / measurement invariance via semopy,
  factor_analyzer, pingouin/girth; computes McDonald's omega from standardized loadings (no library
  returns it directly). Stdlib `omega.py`.
- **`alterlab-qca`** — csQCA / mvQCA / fsQCA (calibrate → truthTable → minimize). No maintained
  Python library exists, so it **shells to R's QCA package** via Rscript and documents that
  dependency honestly.
- **`alterlab-sna`** — centrality, community detection (native Louvain / greedy-modularity in
  networkx, Leiden via igraph), and ERGM (R statnet); adds SNA method-choice discipline over the
  existing `alterlab-networkx` computation.
- **`alterlab-abm-mesa`** — agent-based modeling on the **current Mesa 3 AgentSet API** (the removed
  `mesa.time` schedulers are not used); emphasizes replication + parameter sweeps + pattern-oriented
  validation.
- **`alterlab-text-as-data`** — topic modeling (BERTopic / LDA / NMF), embeddings
  (sentence-transformers), dictionary methods, and supervised classification, with a topic-reliability
  procedure. Stdlib `text_method_router.py`.

The 11 skills carry mutual `prefer alterlab-x` routing and near-miss evals against existing
methodology / survey / statistics / networkx / transformers skills; `confusion_matrix.py` reports
zero new routing gaps. The gates and modules *call* the existing qualitative-methods, mixed-methods,
survey-design, statistical-analysis, statsmodels, and networkx skills rather than rebuilding them.

Foundation-model skills — the suite gains a **runnable structure-prediction** cluster, the
**protein-design** cluster that completes the design→fold→score loop, single-cell + genomics
foundation models, figure-QA and single-PDF exploration, and the provider-agnostic GPU dispatch
layer they build on. **210 → 221 skills** (bioinformatics 30 → 38, domain-specific 17 → 18,
visualization 8 → 9, document-tools 2 → 3), still 100% eval coverage.

### Added

- **`alterlab-scgpt`** (bioinformatics) — scGPT single-cell foundation model (Cui 2024):
  zero-shot / fine-tuned cell-type annotation, embeddings, and batch integration on AnnData.
- **`alterlab-borzoi`** (bioinformatics) — Borzoi (Linder 2025, `calico/borzoi`): sequence →
  genome-wide functional tracks and non-coding variant effect scoring / in-silico mutagenesis.
- **`alterlab-figure-qa`** (visualization) — render-then-verify publication-figure QA:
  data-fidelity, label legibility floor/ceiling, bbox-collision detection, 300-dpi export.
- **`alterlab-pdf-explore`** (document-tools) — deep single-PDF Q&A: parse once, answer across
  sections/figures/appendices, extract-every-instance, read values off charts.
- **Aggregated MCP connectors** (`mcp-servers/`) — four standalone FastMCP servers wrapping the
  highest-traffic data clusters behind typed tool surfaces: `structures` (RCSB PDB + AlphaFold
  DB + Complex Portal), `variants` (gnomAD + ClinVar/NCBI), `chemistry` (PubChem + BindingDB),
  and `genes-ontologies` (MyGene + UniProt + QuickGO + Reactome). Stdlib-HTTP only (dep:
  `fastmcp`), credentials read from env, graceful error objects. Their `.mcp.json` manifests
  are shape-validated by `tests/test_mcp_manifest.py` (the academic-server bundle requirement is
  scoped to the core/databases skill plugins), and the connector code is covered by
  `SECURITY_SCAN.md` and CI lint/compile.

- **`alterlab-proteinmpnn`** (bioinformatics) — ProteinMPNN (Dauparas 2022): fixed-backbone
  inverse folding with fixed positions, tied/symmetric chains, and AA bias.
- **`alterlab-ligandmpnn`** (bioinformatics) — LigandMPNN (Dauparas 2023): ligand/metal/
  nucleic-acid-aware pocket and active-site sequence design.
- **`alterlab-rfdiffusion`** (bioinformatics) — RFdiffusion (Watson 2023): de-novo backbone
  generation, motif scaffolding, binder design, symmetry. Completes the design→fold→score loop
  with proteinmpnn + alphafold.

- **`alterlab-remote-compute`** (domain-specific) — provider-agnostic `submit → poll → harvest`
  dispatch across SLURM/HPC (`sbatch`/`sacct`) and managed GPU APIs (Modal, RunPod, GCP Batch /
  Vertex AI), with a stdlib-only `scripts/dispatch.py`. The prerequisite the GPU model skills
  dispatch through; generalizes the single-provider `alterlab-modal`.
- **`alterlab-alphafold`** (bioinformatics) — AlphaFold2 folding via ColabFold (Mirdita et al.
  2022): MMseqs2 MSAs, monomer + AF2-Multimer complexes, pLDDT/pTM/ipTM/PAE confidence, and
  design self-consistency checks.
- **`alterlab-boltz`** (bioinformatics) — Boltz-2 (Passaro & Wohlwend 2025, `jwohlwend/boltz`),
  an open AlphaFold3-style model: protein + ligand (SMILES/CCD) co-folding, protein–nucleic-acid
  assemblies, and binding-affinity prediction.
- **`alterlab-chai`** (bioinformatics) — Chai-1 (Chai Discovery 2024, `chaidiscovery/chai-lab`):
  multi-entity complex prediction from a single typed FASTA, strong on antibody–antigen, with
  optional MSAs and restraints.

The three folders carry mutual `prefer alterlab-x` routing (alphafold ↔ boltz ↔ chai) and
near-miss evals; `confusion_matrix.py` reports zero new routing gaps.

The "review & trust" release: implements the external repo-review roadmap end to end —
new activation/collision benchmarks, a CI-attested trust manifest, formalized agents/teams
and portability docs, the final body splits, and sharper cross-skill routing. Still
**210 skills across 16 domains**, 210 / 210 with executable evals; audit clean (0 errors,
0 warnings), full test suite green.

### Added

- **Trust manifest** — generated, CI-enforced [`SECURITY_SCAN.md`](SECURITY_SCAN.md)
  (`scripts/gen_security_scan.py`): the full outbound-host allowlist (66 domains, each
  categorized) plus a static attestation of **no shell-pipe, no `os.system` / `shell=True`,
  no `eval`/`exec` on input, no hardcoded secrets**. `--check` fails on drift, `--strict`
  on any violation.
- **Activation harness** — `scripts/run_evals.py --activation` measures auto-selection rate
  (does the model pick the right skill from its description among same-domain distractors)
  against Anthropic's 90% bar, and reports the cross-fire rate. `--shard i/n` drives a
  **nightly rotating 1/7 behavioral** CI job so the whole corpus is LLM-judged each week.
- **Cross-skill confusion matrix** — `scripts/confusion_matrix.py` statically ranks sibling
  cross-firing risk by trigger-noun overlap and flags routing gaps; a test guards against
  dangling near-miss deferral targets.
- **claude.ai compatibility guard** — `scripts/check_claudeai_compat.py` (frontmatter
  whitelist check + `--package` to strip the `compatibility` key for uploads).
- **Agents & teams catalog** — generated [`docs/agents-and-teams.md`](docs/agents-and-teams.md)
  formalizing the 35 pipeline subagents into 4 named teams.
- **Portability statement** — generated [`docs/portability.md`](docs/portability.md):
  portable-core vs. Claude-Code/SDK-specific fields.
- Guards: `tests/test_no_readme_in_skill_root.py`, and a `frontmatter-yaml-unsafe`
  audit check + per-skill test.

### Changed

- Sharpened **42 confusable sibling descriptions** with explicit `prefer alterlab-x` routing
  (quantum, protein/structure DBs, cheminformatics toolkits, single-cell, pathology,
  plotting, RL, citation-verifier vs paper-writer, research-lookup vs parallel-web).
- Split the final **17 over-500-line** SKILL.md bodies into `references/`; the body-length
  ratchet is now **empty** — every skill is held to the 500-line soft cap.
- Documented the noun/tool-vs-gerund naming rationale in `CONTRIBUTING.md`; added
  README trust/portability links and `docs/evals.md` activation + shard sections.
- Regenerated `marketplace.json` — restored the `core` plugin's stale
  `commands` / `agents` / `hooks` entries.
- Softened the "Evals 210/210" badge to "Eval coverage 210/210" to match the honest wording.

### Fixed

- Reconciled the 209→210 skill-count drift (`CLAUDE.md`, `pyproject.toml`) and core 8→9;
  corrected the README's "39 agents" → **35** to match disk.
- Removed the two skill-root `README.md` files (the Agent Skills spec forbids `README.md`
  at a skill root); research-lookup content preserved under `references/`.
- Frontmatter YAML in `alterlab-histolab` and `alterlab-qutip` (an unquoted `:` in
  `description` broke strict parsing → Agent Skills spec failure). `audit_skills.py` now
  flags this class at the source, so — unlike the recurrences in v2.2.0 — it cannot slip
  past the tolerant parser again.

## [2.2.0] — 2026-06-10

The "elevation" release: a research-backed accuracy and depth pass over the whole
pre-existing corpus, plus one new core skill — **210 skills across 16 domains**,
210 / 210 with executable evals.

### Added

- **`alterlab-workflow-orchestration`** (core): composes AlterLab skills into
  multi-agent agentic workflows — parallel subagent fan-out, sequential pipelines,
  judge panels, adversarial verification, and loop-until-clean review cycles —
  mapped onto current Claude Code subagent / Claude Agent SDK orchestration patterns.

### Changed

- **Research-backed elevation of 191 pre-existing skills**: corrected regulation and
  API details (e.g. Akademik Teşvik MADDE 6/7–6/9 scope exclusions), slimmed
  oversized bodies into `references/`, refreshed eval rubrics, and bumped
  `metadata.version` on every touched skill.
- README (EN/TR) eval-coverage wording now states precisely what runs where: the
  schema + trigger-coverage gate runs in CI on every PR; the behavioral pass
  (claude CLI + LLM judge) runs on demand via `workflow_dispatch`.

### Fixed

- Frontmatter YAML in `alterlab-perplexity` and `alterlab-tubitak-proposal`
  (unquoted `:` in `description` broke parsing → Agent Skills spec failures).
- Re-added the suite mention to 5 rewritten descriptions; body-length ratchet
  brought back to green (4 stale entries delisted, 2 bodies re-slimmed under the
  500-line soft cap).
- Behavioral evals CI lane no longer runs on a weekly cron without credentials
  (manual `workflow_dispatch` only; requires the `ANTHROPIC_API_KEY` repo secret).

## [2.1.0] — 2026-06-06

A roadmap-clearing content release: **26 new skills across the four v2.1–v2.4 roadmap
domains**, lifting the corpus from **183 → 209 skills across 13 → 16 domain categories**,
with day-one executable evals on every new skill (coverage holds at **209 / 209**).

### Added

- **Turkish-academia suite (12 skills — the release flagship)** under
  `skills/turkish-academia/`: `alterlab-dergipark`, `alterlab-trdizin`, `alterlab-yok-tez`,
  `alterlab-yok-akademik`, `alterlab-yokatlas`, `alterlab-tubitak-proposal`,
  `alterlab-docentlik-eligibility`, `alterlab-akademik-tesvik`, `alterlab-tr-academic-style`,
  `alterlab-tr-research-ethics`, `alterlab-kvkk-dmp`, and `alterlab-aperta`. Each is wired to
  a **verified national-platform endpoint** (DergiPark's platform-wide OAI-PMH feed, the
  TR Dizin REST/Elasticsearch API, the YÖK Tez / YÖK Akademik / YÖKATLAS portals, TÜBİTAK
  ARDEB PBS, and ULAKBİM Aperta), and encodes the live regulatory rules (ÜAK doçentlik
  tables, the Akademik Teşvik Yönetmeliği scoring, KVKK Law 6698 as amended by Law 7499,
  and the TR Dizin/ULAKBİM ethics-committee trigger).
- **Faculty Life (6 skills)** under `skills/faculty-life/`: `alterlab-syllabus-ai-policy`,
  `alterlab-grant-reporting`, `alterlab-recommendation-letters`, `alterlab-accreditation-aol`,
  `alterlab-redcap-cdisc`, and `alterlab-preprint-deposition`.
- **Methodology (3 skills)** under `skills/methodology/`: `alterlab-preregistration-discipline`,
  `alterlab-test-selection-guard`, and `alterlab-results-transparency` — superpowers-style
  discipline gates (Iron Laws, Excuse-vs-Reality rationalization tables, Red-Flags-STOP lists)
  applied to research methods.
- **Bioinformatics pipelines (25 → 30)**: `alterlab-nf-core-sarek` (nf-core/sarek variant
  calling), `alterlab-qiime2-amplicon` (16S/ITS microbiome), `alterlab-rnaseq-quant`
  (salmon/kallisto), `alterlab-blast` (NCBI BLAST+), and `alterlab-squidpy-spatial`
  (spatial transcriptomics).
- **Day-one evals on all 26 new skills**: every new skill ships `evals/evals.json` on the
  canonical [agentskills.io](https://agentskills.io) schema, so eval coverage stays at
  **209 / 209**, CI-gated on every PR via `scripts/run_evals.py --strict`.

### Changed

- **Phase-0 infrastructure** ahead of the expansion: the contributor `template/` was fixed to
  the canonical eval schema; the generated `.claude-plugin/marketplace.json` gained first-class
  top-level `description` and `version` fields plus `metadata.author`; and three new domain
  plugins (`alterlab-turkish-academia`, `alterlab-faculty-life`, `alterlab-methodology`) join
  the marketplace, bringing it to **16 plugins**.
- **Version bumped to 2.1.0** across the three sources of truth (`pyproject.toml`,
  `package.json`, `.claude-plugin/marketplace.json`); `skills.json` and both READMEs
  regenerated to **209 skills / 16 domains**.

## [2.0.0] — 2026-06-06

### ⚠️ Breaking — action required for 1.x installs

- **Marketplace plugins are now per-domain scoped.** Through 1.2.0 every one of the
  13 domain plugins declared `source: "./"`, so installing *any* single plugin pulled in
  **all 183 skills** (a string `source` resolves the plugin root to the repo root, and the
  marketplace `skills` array is *additive* to default `skills/` auto-discovery — see
  [`docs/design/scoping-spike.md`](docs/design/scoping-spike.md)). Each plugin now points at
  its own folder (`source: "./skills/<domain>"`), so **installing a domain plugin loads only
  that domain's skills**. If you installed `alterlab-core` at 1.x and relied on it bringing in
  the whole suite, that no longer happens: **install each domain plugin you actually use**
  (`alterlab-databases`, `alterlab-writing-tools`, …) from the same marketplace. The
  `install.sh` path lets you cherry-pick whole domains and/or individual skills directly.

### Added

- **Behavioral evals across the corpus**: `evals/evals.json` backfilled so **183 / 183 skills**
  ship executable evals on the canonical [agentskills.io](https://agentskills.io) schema,
  run in CI on every PR via `scripts/run_evals.py --strict` (plus a weekly `--behavioral` lane).
- **Three new skills**: `alterlab-citation-verifier` (core), `alterlab-pdf-extract` and
  `alterlab-citation-graph` (research-tools) — bringing the corpus from 180 to **183 skills**.
- **Core pipeline wiring registered in the marketplace**: slash commands (`/cite-check`,
  `/lit-review`, `/review-paper`, `/research-pipeline`), the deep-research and paper-reviewer
  **agents**, a `figure-stamp` hook (`skills/core/hooks/hooks.json`), and an **academic MCP
  bundle** (`skills/core/.mcp.json`, `skills/databases/.mcp.json`) with setup notes in
  `references/mcp_setup.md`.
- **A `claim-faithfulness` integrity gate** wired into the research pipeline (Stage 2.5 / 4.5).
- **Per-domain bundles**: `scripts/build_bundles.py` emits `dist/<domain>.zip` (13 bundles,
  each vendoring `shared/`) for upload to agents that take zipped skills.
- **Catalog + docs site**: `skills.json` machine-readable catalog (`scripts/gen_catalog.py`)
  and a static site (`docs/site/index.html`, published via `.github/workflows/gh-pages.yml`).
- **Provenance & governance**: `CITATION.cff`, `PROVENANCE.md`, `ROADMAP.md`, `V2_PLAN.md`,
  K-Dense provenance notes, GitHub issue templates, and `scripts/install.sh` (resolves
  `~/.claude/skills/` vs the cross-tool `~/.agents/skills/`, idempotent, `--project` support).

### Fixed

- **Verified bug batch (6 classes, 14 skill/reference/script files)**: doubled `uv uv pip`
  invocation; an Opentrons pipette-mount error; hardcoded model IDs in MarkItDown/TimesFM/
  schematic + infographic AI scripts; a wrong RDKit API call; a scrambled contact email; and
  bad pandas quantile dict keys in the EDA skill. Spanned cheminformatics, data-science,
  databases, document-tools, lab-integrations, and visualization.

### Changed

- **Eval schema migrated to the canonical agentskills.io shape** (`scripts/migrate_eval_schema.py`,
  validated against `docs/evals.schema.json`): legacy `query → prompt`,
  `expected_behavior → expected_output`, and `should_trigger` survives as an `assertions`
  entry (`should_trigger` / `should_not_trigger`), so behavioral coverage does not regress.
- **Single version source-of-truth: 2.0.0.** `pyproject.toml`, `package.json`, and
  `.claude-plugin/marketplace.json` (top-level + all 13 plugins) now agree; the hardcoded
  version in `gen_marketplace.py` is gone and `tests/test_versioning.py` asserts the three
  stay in sync plus a per-skill `metadata.version` presence check.
- **CI caps gated**: byte-compile (`compileall skills/`), `ruff check`, strict evals, and the
  body-length **ratchet** now run on every PR. The SKILL.md description cap dropped
  **1536 → 1024** (zero trims: largest real description is 886 chars); the 500-line body soft
  cap is a *down-only ratchet* over a frozen 21-skill backlog (hard cap 1500); bundles enforce
  a 30 MB hard ceiling with a 5 MB / 200-file warn.
- **`shared/` promoted to versioned JSON Schemas** under `skills/core/shared/schemas/`
  (bibliography, rq_brief, review_report, paper_draft, integrity_report, material_passport,
  synthesis, revision_roadmap, response_to_reviewers) with worked examples.
- **Mermaid references flattened** one level (`alterlab-mermaid/references/diagrams/*.md` →
  `references/`) to satisfy the one-level-deep spec rule, with citations re-pointed atomically.
- **`compatibility` and `metadata.version` backfilled across all 183 skills** (compatibility
  was on 8; version was missing on 10).
- **Turkish README regenerated** (`README.tr-TR.md`) with an EN/TR parity gate; spec-conformance
  workflow (`scripts/check_spec.py`, `.github/workflows/spec-conformance.yml`) added.

### Deprecated

- Installing a single domain plugin as a proxy for "install everything." The 1.x whole-suite
  side effect is gone; compose the suite by installing the domain plugins (or `install.sh`
  targets) you need.

## [1.2.0] — 2026-06-03

### Added
- **Cross-agent install**: documented `npx skills add AlterLab-IEU/AlterLab-Academic-Skills`
  (the open [agentskills.io](https://agentskills.io) standard — also works in Cursor, Codex,
  Gemini CLI, and Copilot), plus the HTTPS-marketplace and `--plugin-dir` local-dev paths.
- **Marketplace metadata**: each of the 13 domain plugins now carries `category`, `keywords`,
  `author`, `homepage`, and `version` (powers the `/plugin → Discover` UI), emitted by
  `scripts/gen_marketplace.py`.
- **Behavioral evals**: `evals/evals.json` for the core pipeline skills following Anthropic's
  trigger/should-not-trigger format, plus `scripts/run_evals.py`.
- **Contributor scaffold**: `template/` (canonical `SKILL.md` + `evals/` stub) and a
  Skill Quality Standards rubric in `CONTRIBUTING.md`.
- `THIRD_PARTY_NOTICES.md` and this `CHANGELOG.md`; `.editorconfig` and a `scripts` block
  in `package.json` for family consistency with the sibling AlterLab repos.

### Changed
- **Descriptions rewritten for triggering** across all 13 domains: lead with what the skill
  does + an explicit "Use when …" trigger clause, third person, with the suite label moved to
  the end (it previously prefixed 99/180 descriptions, wasting the highest-signal tokens).
- `audit_skills.py`: description cap raised to the documented 1536; new lints for reserved
  words in `name`, leading suite-boilerplate, missing trigger clause, and non-third-person
  descriptions; cross-skill `references/` citations now resolve instead of false-positiving.

## [1.1.0] — 2026-06-03

### Removed
- The `docx`, `pdf`, `pptx`, `xlsx` document skills — they were Anthropic's proprietary
  document-skills code (`© Anthropic, PBC, All rights reserved`; no redistribution or
  derivative works) and had been incorrectly relabeled MIT. Removed for license compliance.
- The `consciousness-council`, `dhdna-profiler`, and `what-if-oracle` skills — non-clinical
  content citing self-published deposits as research; removed from `clinical-research/`.

### Added
- **Installable plugin marketplace** (`.claude-plugin/marketplace.json`, 13 domain plugins)
  generated by `scripts/gen_marketplace.py`; corrected README install instructions.
- `uv`-based CI with a committed `uv.lock`; a marketplace `--check` gate.

### Fixed
- 19 skills invoked a `scripts/generate_schematic.py` path that did not exist in their dir;
  removed the boilerplate where irrelevant and redirected to the schematics/image skills.
- Split two over-length skill bodies into `references/`; repaired dangling citations; fixed an
  LDA citation (Blei, Ng & Jordan 2003); removed unsourced vendor benchmarks; added a
  regex-de-identification caveat and third-party data-egress notes; replaced `curl | bash`.
- Corrected skill counts (180) and the frontmatter schema across README, README.tr-TR,
  CLAUDE.md, and CONTRIBUTING.

## [1.0.0] — 2026-03-24

- Initial public release of the AlterLab Academic Skills collection.

[4.2.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v4.2.0
[4.1.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v4.1.0
[4.0.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v4.0.0
[2.1.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v2.1.0
[2.0.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v2.0.0
[1.2.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v1.2.0
[1.1.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v1.1.0
[1.0.0]: https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/releases/tag/v1.0.0
