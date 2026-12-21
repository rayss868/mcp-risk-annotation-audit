# Underspecified Risk: MCP Tool-Definition Audit

Companion repository for the paper *"Underspecified Risk: How Rarely MCP Tool Definitions Declare Destructive Behavior, and What LLM Judges Miss Because of It"* (IEEE conference format).

The repository contains the full audit data, the extraction and panel scripts, and the figure-generation code so that every number reported in the paper can be recomputed from the released files.

## Repository layout

```
data/
  annotation_audit.json     438 tool definitions, per-tool annotation-block and hint presence (RQ1)
  tool_defs.json            456 tool definitions from the broader extraction pass
  tool_defs_risk.json       same 456 definitions with rule-based risk_class (read/write/destructive)
  tool_defs_audited.json    same 456 definitions with single-coder audited band on the 20 destructive tools
  panel_sample2.json        the 150-item stratified judge sample (20 destructive + 70 write + 60 read)
  panel_result2.json        per-item judge verdicts, stored panel label, and reference label
scripts/
  extract.py                static extraction of tool definitions from cloned repositories
  audit_annotations.py      annotation-block and *Hint audit producing annotation_audit.json
  panel.py                  three-model judge panel over panel_sample2.json producing panel_result2.json
  gen_figures.py            regenerates all figures from the released JSON files
figures/
  fig_pipeline.png          audit pipeline and judge-panel protocol (paper Fig. 1)
  fig_repo_coverage.png     tool definitions per repository, hinted tools highlighted (paper Fig. 2)
  fig_hint_usage.png        usage of the four MCP protocol hints (paper Fig. 3)
  fig_escalation.png        escalation-policy operating points A-D (paper Fig. 4)
```

## Data schema

Common fields on every tool record: `repo` (repository name), `name` (tool name), `desc`
(description text), `lang` (`ts` or `py`), `src` (source file relative to the repository root),
and `annotations` (the raw annotations block text, empty when absent).

- `annotation_audit.json` adds `has_ann` (annotations block present) and `hints` (declared `*Hint` keys with their boolean values).
- `tool_defs_risk.json` adds `risk_class` (`read`, `write`, or `destructive`) from the rule-based pass.
- `tool_defs_audited.json` adds the single-coder audited band on the 20 destructive tools.
- `panel_sample2.json` adds `audit_class` and `audit_reason` (single-coder label and one-line reason on the audited band) and the `truth` label used in the paper.
- `panel_result2.json` adds `judge` (`gpt`, `gem`, `glm` verdicts; `null` when the call returned no parseable verdict) and the stored `panel` label (majority vote, or the documented no-majority fallback).

## Reproducing

The audit was run against clones of 28 public MCP repositories snapshotted in June 2026.
The repository clones themselves are not redistributed here; `extract.py` and
`audit_annotations.py` expect them under the directory named by the `MCP_REPOS_ROOT`
environment variable (default `./repos`), one directory per repository.

```bash
# 1. Recompute the annotation audit from cloned repositories
export MCP_REPOS_ROOT=/path/to/repo-clones
python scripts/audit_annotations.py

# 2. Regenerate all figures from the released JSON data (no clones needed)
python scripts/gen_figures.py
```

The judge panel requires an OpenAI-compatible chat-completions endpoint. The gateway URL
is read from `MCP_GATEWAY_URL` (default: the gateway used for the paper) and the API key
is passed as the first command-line argument; no credentials are stored in this repository.
Model identifiers used for the paper runs (`gpt-6-luna`, `ag/gemini-4-hydrogen`,
`cop-freeai-id/mistral/glm-5.3-flash`), the full judge prompt, and decoding parameters
(`temperature=0`, `max_tokens=400`) are recorded in `scripts/panel.py`.

## Provenance

- Extraction: static regular-expression and brace-balance parsing of TypeScript and Python sources; schemas built dynamically at runtime or exposed only over `tools/list` are not captured.
- Sampling: all 20 heuristic-destructive tools, all 70 heuristic-write tools, and 60 read tools drawn at random; the exact 150-item sample is fixed in `panel_sample2.json`.
- Reference labels: single-coder audited classes on the 20 destructive tools, heuristic classes elsewhere; `panel.py` shows how the stored panel label resolves ties.
- Snapshot: June 2026; judge calls executed in June 2026.

## License

Code is released under the MIT License (`LICENSE`). The released JSON data and figures are
provided for verification and reuse of the paper's reported numbers.
