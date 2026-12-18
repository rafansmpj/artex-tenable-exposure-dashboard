---
name: artex-tenable-exposure-dashboard
metadata:
  version: "1.0.0"
description: Builds the ARTEX x Tenable Offensive Exposure Dashboard — a standalone, Tenable-branded HTML dashboard that pulls Tenable One (Exposure Management) assets with ACR of 8 or lower ranked by AES exposure risk, pulls their critical/high findings, and maps each finding to the Artex AI agentic offensive framework (github.com/BaaRai/ARTEX) so the viewer can see how the environment could be exploited by Artex's capabilities and other Artex techniques. ALWAYS use this skill when the user mentions Artex together with Tenable, an "offensive exposure" or "red team exposure" dashboard, mapping Tenable vulnerabilities to Artex, "how can my environment be exploited" from Tenable data, Artex attack-surface or capability-lane views, or ranking exploitable assets (ACR filter, AES/exposure ranking) for an Artex engagement — even if they don't name the dashboard explicitly. This is analysis only; it never runs Artex. Also triggers in Portuguese (dashboard de exposição ofensiva Artex, mapear vulnerabilidades Tenable para Artex).
---

# ARTEX x Tenable Offensive Exposure Dashboard

Version: see `VERSION` (changes in `CHANGELOG.md`).

## What this builds and why

A single self-contained HTML dashboard (dark, Tenable-branded) that answers one question:
**given our real Tenable exposure, how could the Artex autonomous offensive framework attack
this environment, and which assets are the softest targets?** It is a planning aid for
*authorized* testing — it maps findings to Artex capabilities but **never runs Artex**.

The dashboard has four tabs: Artex Attack Surface (six capability lanes, each finding
click-to-expand with the attack Artex performs + affected assets), Target Assets (ACR <= 8
ranked by AES, each row click-to-expand to its vulnerabilities grouped by lane), Finding ->
Technique Map, and an Exploitation Narrative.

**Read `references/artex-framework.md` first.** Artex has no fixed CVE list and no named
modules, so every mapping is an *informed inference*. The dashboard must stay honest about
that (the template's banner already does). Do not imply Artex has a module named after a CVE.

## Workflow

### Step 1 — Collect in-scope assets (ACR <= 8, ranked by AES)

Use the Tenable **Exposure Management** tools (prefix `tenable_one_`), not VM/workbenches —
AES and ACR live on the Tenable One inventory. ACR = Asset Criticality Rating; AES = Asset
Exposure Score (0–1000), Tenable's blended exposure-risk measure = the ranking key.

```
tenable_one_search_assets(
  filters = '[{"property":"acr","operator":"<=","value":[8]},
              {"property":"aes","operator":"exists","value":[]}]',
  sort = "aes:desc",
  limit = 60)
```

Record the **total** (the "Found N assets (total: X...)" count → `meta.totalInScope`) and,
for each returned asset, its `name`, `aes`, `acr`, and `asset_id` (needed for Step 2). If the
user names a different ACR threshold or a tag, adjust the filter accordingly and reflect it
in the scope pill.

### Step 2 — Collect their critical/high findings

Query findings for the top assets' `asset_id`s (the highest-AES ones — pass up to ~25 ids),
active and crit/high, ranked by VPR:

```
tenable_one_search_findings(
  filters = '[{"property":"asset_id","operator":"=","value":[<ids>]},
              {"property":"state","operator":"=","value":["ACTIVE"]},
              {"property":"finding_severity","operator":"=","value":["CRITICAL","HIGH"]}]',
  sort = "finding_vpr_score:desc",
  limit = 150)
```

This gives finding name (usually the CVE), severity, and the asset_id it sits on. Build a
name->assets map and a per-asset crit/high count (`critcount`). For ambiguous finding names,
you may fetch detail with `workbenches_get_vulnerability_details` or
`plugins_search_plugins`, but it is usually unnecessary — the CVE id is enough to classify.

### Step 3 — Map each distinct finding to an Artex lane

For every distinct finding, create one `findings[]` entry following
**`references/finding-mapping.md`** (the decision guide picks the lane; you author the `tool`
and the one-sentence `other` attack explanation). The six lanes are fixed: recon, web,
inject, discover, binary, chain. Local privilege-escalation CVEs are **post-foothold** →
`chain`, never a direct lane. Group bulk OS-patch rollups into one entry per host-family.

### Step 4 — Assemble the data file

Write `data.json`:

```json
{
  "assets":    [ {"name":"demo-web-02","aes":857,"acr":3}, ... ],
  "critcount": { "demo-web-04":20, "demo-srv-04":34, ... },
  "findings":  [ {"id":"CVE-2026-109618","sev":"CRITICAL","type":"PHP web RCE (PHP2Shell)",
                  "lane":"web","tool":"nuclei + custom HTTP tool",
                  "other":"Planner crafts the request via WebFetch/Bash curl; drops webshell...",
                  "assets":["demo-dev-04","demo-web-04"]}, ... ],
  "meta":      { "generated":"<today>", "totalInScope": <total from Step 1> }
}
```

`assets` must stay sorted by AES descending (the table and the Top-AES KPI rely on it).

### Step 5 — Render the dashboard

```
python -I scripts/build_dashboard.py \
  --data data.json \
  --template assets/dashboard-template.html \
  --out artex-tenable-dashboard.html
```

The script validates the data, injects it into the template's `window.__DASH__` block, and
writes one self-contained HTML file (all CSS/JS/data embedded — opens offline in any browser).
Deliver that file to the user. The template already carries the Tenable brand palette
(charcoal `#1e2426` + volt-lime `#e7ff00`), the six lanes, the click-to-expand interactions,
and the honesty banner — do not re-implement them.

## Guardrails

- Analysis only. Never execute Artex, exploits, or scans; this skill reads Tenable data and
  renders a page. If the user asks to *run* Artex, that is out of scope — say so.
- Keep the mapping honest: inferences, not claimed modules; `chain` items are post-foothold.
- If `tenable_one_*` tools are unavailable, tell the user the skill needs the Tenable MCP
  (Exposure Management) connected rather than fabricating data.
- The sample data baked into the template is just a fallback so the template renders on its
  own; a real run always replaces it via `data.json`.
