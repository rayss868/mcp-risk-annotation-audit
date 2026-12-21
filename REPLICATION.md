# Annotation audit, extraction, and judge panel — replication notes

Run order and environment requirements for each script in `scripts/`.

## 1. `extract.py` — corpus extraction

Reads cloned MCP server repositories from `MCP_REPOS_ROOT` (default `./repos`) and
writes `data/tool_defs.json` (456 definitions across 36 repositories on the paper's
snapshot). Only `.ts` and `.py` files outside test, benchmark, and build directories
are scanned. Exclusion of `node_modules` and dynamic-schema sources is documented in
the paper's Limitations.

## 2. `audit_annotations.py` — RQ1 annotation audit

Scans the same clones and writes `data/annotation_audit.json` (438 definitions across
28 repositories, the annotation-aware base). Also emits the per-repository coverage
table used in the paper's Table I.

## 3. Risk classes and the audited band

`tool_defs_risk.json` and `tool_defs_audited.json` are derived from `tool_defs.json` by
the rule-based classifier (destructive verbs against sensitive objects) and the
single-coder audit of the 20 destructive tools. The audited labels and one-line reasons
for those 20 tools are embedded in `panel_sample2.json` (`audit_class`, `audit_reason`).

## 4. `panel.py` — RQ2b judge panel

Reads `data/panel_sample2.json`, sends each item to three judges, and writes
`data/panel_result2.json` with per-judge verdicts and the stored panel label.

```bash
export MCP_GATEWAY_URL="https://your-openai-compatible-gateway/v1/chat/completions"
python scripts/panel.py "$GATEWAY_API_KEY"
```

The API key is accepted as `sys.argv[1]` only; it is never written to disk or logged.
Tie handling matches the paper: ties are broken by judge order (GPT, then Gemini, then
GLM), so three-way ties resolve to the first-listed verdict and `get_orders`
(GPT HIGH, Gemini LOW, GLM missing) resolves to HIGH.

## 5. `gen_figures.py` — figure regeneration

Reads only the released JSON files in `data/` and writes PNG figures (420 dpi) into
`figures/`. No repository clones or network access are needed for this step.
