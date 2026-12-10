# Security Scan & Trust Manifest

> **Generated** — do not edit by hand. Regenerate with `python3 scripts/gen_security_scan.py`; CI fails if this file is stale (`--check`) or if the attestation is violated (`--strict`).

This manifest is a static **pattern** scan of what a user installs (`skills/**` and the `mcp-servers/**` connectors): **276 Python**, **3 shell** and **6 `.mcp.json`** files, the runnable code blocks in **1404 Markdown** files (the SKILL.md files and references Claude follows), and **1996** shipped text files for secrets and hidden characters. It lets a cautious lab check the suite's posture without reading every file. **It is not a security audit**: see [What this scan does not cover](#what-this-scan-does-not-cover).

## Attestation

| Check | Result |
|-------|--------|
| No os.system() | ✅ none |
| No subprocess shell=True | ✅ none |
| No builtin eval() on input | ✅ none |
| No builtin exec() on input | ✅ none |
| No curl or wget piped to sh or python | ✅ none |
| No rm -rf on / or ~ | ✅ none |
| No hardcoded OpenAI key | ✅ none |
| No hardcoded Anthropic key | ✅ none |
| No hardcoded AWS key | ✅ none |
| No hardcoded GitHub token | ✅ none |
| No hardcoded Slack or Google key | ✅ none |
| No private key block | ✅ none |
| No hardcoded generic secret | ✅ none |
| No hidden Unicode controls (bidi, tag, zero-width) | ✅ none |
| No instruction-override phrases in skill text | ✅ none |

**Overall (pattern scan only):** ✅ none of the patterns above was found in the shipped files. This does not show the code or instructions are safe in every respect; see below.

## Outbound network allowlist

Every host the shipped skill code references, reduced to its registrable domain. All are legitimate scientific/academic APIs, first-party LLM backends (which require a **user-supplied** key), infrastructure/CDN, or documentation placeholders. No telemetry or analytics endpoints.

| Domain | Category | Refs |
|--------|----------|------|
| `alphavantage.co` | other (review) | 2 |
| `arxiv.org` | Preprints / literature | 14 |
| `bindingdb.org` | Binding affinities | 3 |
| `biorxiv.org` | Preprints / literature | 5 |
| `brenda-enzymes.org` | Enzymes | 5 |
| `broadinstitute.org` | Genomics | 3 |
| `cancerhotspots.org` | other (review) | 1 |
| `cbioportal.org` | Cancer genomics | 3 |
| `census.gov` | other (review) | 1 |
| `chatgpt.com` | other (review) | 1 |
| `civicdb.org` | other (review) | 2 |
| `clinicaltrials.gov` | Clinical trials | 2 |
| `clinpgx.org` | Pharmacogenomics | 3 |
| `crossref.org` | Scholarly metadata | 9 |
| `datacommons.org` | Open data | 14 |
| `depmap.org` | Cancer dependency | 1 |
| `dergipark.org.tr` | Turkish journals (DergiPark) | 7 |
| `doaj.org` | Open-access journals | 2 |
| `docking.org` | Compound libraries | 4 |
| `doi.org` | DOI resolver | 27 |
| `drugbank.ca` | Drugs | 1 |
| `dsmz.de` | other (review) | 4 |
| `ebi.ac.uk` | EMBL-EBI | 18 |
| `elixir.no` | Bioinformatics infra | 3 |
| `ensembl.org` | Genomics | 3 |
| `europepmc.org` | Literature (Europe PMC) | 1 |
| `example.com` | Placeholder (docs only) | 1 |
| `fastmcp.app` | MCP infra | 1 |
| `fda.gov` | Regulatory | 4 |
| `figshare.com` | Research data | 1 |
| `github.com` | Source / infra | 26 |
| `google.com` | other (review) | 2 |
| `graphdrawing.org` | Standards | 1 |
| `gtexportal.org` | Expression | 2 |
| `hmdb.ca` | Metabolites | 5 |
| `jisc.ac.uk` | other (review) | 6 |
| `jsdelivr.net` | CDN | 1 |
| `kegg.jp` | Pathways | 4 |
| `labarchives.com` | ELN | 3 |
| `localhost` | Local (non-network) | 6 |
| `markerdb.ca` | other (review) | 1 |
| `materialsproject.org` | Materials | 3 |
| `metabolomicsworkbench.org` | Metabolomics | 3 |
| `monarchinitiative.org` | Phenotypes | 3 |
| `mygene.info` | Gene annotation | 1 |
| `nf-co.re` | nf-core pipelines | 1 |
| `nih.gov` | NCBI / NIH | 21 |
| `oncokb.org` | other (review) | 1 |
| `openarchives.org` | OAI-PMH | 2 |
| `opencitations.net` | Open citation index | 1 |
| `openlibrary.org` | Book catalogue (Open Library) | 1 |
| `openrouter.ai` | LLM backend (user key) | 17 |
| `openstreetmap.org` | other (review) | 1 |
| `opentargets.org` | Target–disease | 1 |
| `openxmlformats.org` | Standards (OOXML XML namespaces, never fetched) | 5 |
| `parallel.ai` | Research backend (user key) | 5 |
| `pharmvar.org` | Pharmacogenomics | 3 |
| `purl.org` | Persistent URLs | 1 |
| `rcsb.org` | Protein structures | 7 |
| `reactome.org` | Pathways | 4 |
| `readthedocs.io` | Docs | 2 |
| `sanger.ac.uk` | Wellcome Sanger | 7 |
| `scientific-writer.local` | Local (non-network) | 1 |
| `sec.gov` | other (review) | 2 |
| `semanticscholar.org` | Scholarly index | 7 |
| `stlouisfed.org` | FRED economics | 14 |
| `store` | Placeholder (commented docs) | 1 |
| `string-db.org` | Protein interactions | 5 |
| `tdcommons.ai` | Therapeutics benchmarks | 1 |
| `trdizin.gov.tr` | TR Dizin index | 4 |
| `tubitak.gov.tr` | TÜBİTAK | 5 |
| `uak.gov.tr` | ÜAK (doçentlik) | 2 |
| `ulakbim.gov.tr` | ULAKBİM | 2 |
| `uniprot.org` | Proteins | 2 |
| `uspto.gov` | Patents | 12 |
| `w3.org` | Standards | 9 |
| `wikipedia.org` | Reference | 1 |
| `yahoo.com` | other (review) | 1 |
| `yok.gov.tr` | YÖK | 3 |

_79 distinct domains._

## Method

A stdlib regex scan (`scripts/gen_security_scan.py`). The code checks run on every shipped `.py`/`.sh`/`.mcp.json` file and on every line of a runnable fenced code block (python, shell, unlabeled, PowerShell, JavaScript) in shipped Markdown, with comments removed first so a warning such as `# never use shell=True` is not read as code. `eval`/`exec` detection uses a negative lookbehind so method calls like `model.eval()` are not flagged; only the bare builtins would be. Secret detection flags known key shapes (OpenAI, Anthropic, AWS, GitHub, Slack, Google, private-key blocks) in every shipped text file and literal long-token assignments to `api_key`/`secret`/`token`/`password` in code. Hidden Unicode means bidi overrides and isolates, tag characters and zero-width characters, which can hide instructions from a reviewer while a model still reads them. Instruction-override phrases ("ignore previous instructions" and variants) are flagged in shipped Markdown.

## What this scan does not cover

- **Dependencies.** Skill scripts install their Python packages at run time (`uv run --with ...`); their versions and known vulnerabilities are not checked here. See [`RUNTIME_DEPENDENCIES.md`](RUNTIME_DEPENDENCIES.md) for the packages and the versions a release was checked against.
- **What code does at run time.** URLs built from variables, files written, processes started by libraries: a regex cannot follow them. The host list below is the literal hosts in shipped code only; links in Markdown are not enumerated.
- **Prompt injection in content a skill reads.** A web page, PDF or API response can carry instructions; whether a skill resists them is a behavioral question, tested by the `injection-*` eval cases (`docs/evals.md`, Prompt-injection cases), not by this scan.
- **Shell commands in prose.** Only fenced code blocks are read as code; a command written inline in a sentence is not.
- **The maintenance scripts** under `scripts/` (not shipped) and the eval fixtures.

