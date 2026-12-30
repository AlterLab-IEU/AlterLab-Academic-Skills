---
name: alterlab-health-vietnam
description: Queries 60 peer-reviewed clinical calculators, 52 health quiz methodologies, and 134,700+ Vietnam medical facilities through Health Vietnam's zero-auth Streamable HTTP MCP server. Use when users need deterministic clinical scores (eGFR CKD-EPI 2021, FIB-4, HbA1c, Sampson-NIH lipid panel), SI/US lab conversions, or Vietnam facility lookups. For cohort survival curves or GRADE reports prefer alterlab-clinical-decision; for PyHealth MIMIC EHR modeling prefer alterlab-pyhealth. Part of the AlterLab Academic Skills suite.
license: CC-BY-4.0
allowed-tools: Read Bash(curl:*) Bash(python3:*)
compatibility: "No API key required; calls the zero-auth Health Vietnam Streamable HTTP MCP endpoint (https://healthvietnam.com/mcp) using curl or Python stdlib."
metadata:
    skill-author: AlterLab
    version: "1.0.0"
    skill-source: https://github.com/healthvietnam/healthvietnam.com
    skill-contributors: Health Vietnam (@healthvietnam)
---

# Health Vietnam Clinical Calculators & Medical Directory

Connects directly to the zero-auth Streamable HTTP MCP server at `https://healthvietnam.com/mcp` (`12` read-only tools across `60` browser-private clinical calculators, `52` evidence-based health quizzes across `28` specialties, localized Methodology Centers in `8` core MCP languages, and `134,700+` Vietnam medical & BHYT facilities). Strictly for educational reference (**Zero-PHI** — never submit patient identifiers).

## Core Workflow

1. Discover or match calculators for a lab panel or clinical topic using `recommend_clinical_tools` or `get_clinical_methodology`.
2. Run deterministic calculations via `calculate_health_metric` using the exact `inputs` object schema rather than mental math.
3. Cite exact canonical HTML URLs and localized `/tools/methodology/<slug>` dossiers returned by the MCP response.

## Quick Verification Calls

```bash
# Recommend calculators from lab analyte keys
curl -s -X POST "https://healthvietnam.com/mcp" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "User-Agent: alterlab-health-vietnam/1.0" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"recommend_clinical_tools","arguments":{"lab_keys":["creatinine","ast","alt","platelets"],"lang":"en"}}}'

# Compute HbA1c / average blood glucose (eAG) via ADAG equation
curl -s -X POST "https://healthvietnam.com/mcp" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "User-Agent: alterlab-health-vietnam/1.0" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"calculate_health_metric","arguments":{"tool":"hba1c","inputs":{"a1cPct":6.5},"lang":"en"}}}'
```

Part of the AlterLab Academic Skills suite.
