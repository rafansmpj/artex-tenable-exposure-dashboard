# ARTEX x Tenable Offensive Exposure Dashboard - Claude Skill for Claude Desktop and Claude Code

A Claude skill for Claude Desktop / claude.ai and Claude Code that works with the Tenable Hexa AI MCP to answer one question for a security team — **given our real Tenable exposure, how could an autonomous AI pentest framework like Artex attack this environment, and which of our most business-critical assets are the most exposed targets?**

**Version 2.0.0** · see [CHANGELOG](CHANGELOG.md)

## What it does

[Artex](https://github.com/BaaRai/ARTEX) is an LLM-driven, multi-agent autonomous penetration-testing platform: a planner agent decides what to try, worker agents run real tools (nmap, nuclei, httpx, katana, ffuf, sqlmap, dalfox, Ghidra, a browser, Bash/HTTP/MCP custom tools), and a human-in-the-loop gate approves risky steps. This skill takes live Tenable One data and shows where such a platform would reach your environment.

The skill builds an interactive dashboard from Tenable data only:

- **Target assets.** Tenable One assets with an Asset Criticality Rating (ACR) of 8 or higher (the high-criticality tier: 8, 9 and 10), ranked by Asset Exposure Score (AES, 0–1000). Each asset gets a profile (web/API, dev/staging/PoC, database, infra) and its primary Artex lane. Click a row to see its vulnerabilities grouped by lane.
- **Critical/high findings.** Active critical and high findings on the top-exposed assets, ranked by VPR.
- **Six Artex capability lanes.** Every distinct finding is mapped to one lane: network & service recon, web & API exploitation, injection testing, content & parameter discovery, binary & artifact analysis, and post-foothold chaining. Each finding shows the Artex tooling and a one-line explanation of how an Artex run would drive it.
- **Post-foothold stays post-foothold.** Local privilege-escalation CVEs (PwnKit, Baron Samedit, Windows CLFS / Task Scheduler / kernel EoP…) are never shown as directly reachable. They sit in the `chain` lane, reachable only after a web or service foothold.
- **Exploitation narrative.** A plausible kill chain for this attack surface, from recon to foothold, approval gate, escalation and pivot.
- **Honest by design.** Artex ships no fixed CVE list, no named exploit modules and no ATT&CK mapping, so every mapping is labelled an informed inference. The dashboard carries a "How to read this" banner and a "What Artex can't do here" panel (no native AD/Kerberos modules, no built-in SMB/RDP/credential-dumping toolset).
- **Analysis only.** The skill never runs Artex, exploits or scans, and never changes anything in Tenable.

![Attack surface view (fictional demo data)](docs/dashboard_overview.png)

![Target assets view (fictional demo data)](docs/dashboard_targets.png)

Audience: Red Teams and Purple Teams, CISO and Security Managers, Exposure Management and Vulnerability Management teams, MSSP partners and Channel SEs preparing an authorized AI-driven pentest engagement.

## Quick Start (5 minutes)

### 1. Prerequisites

- Claude Desktop (or Claude Code, or another Claude environment with skills support).
- A Tenable MCP server (Tenable Hexa AI MCP) connected and authenticated, with read access to Tenable One (Exposure Management) assets and findings — the `tenable_one_search_assets` and `tenable_one_search_findings` tools. AES and ACR come from the Tenable One inventory, not VM workbenches.
- Python 3 in the environment where Claude runs the builder (standard library only).

### 2. Installation

Pick one:

- **Claude Desktop:** download [`artex-tenable-exposure-dashboard.skill`](artex-tenable-exposure-dashboard.skill), then upload it in Claude Desktop's Skills settings.
- **Claude Code:** clone this repository into your skills directory. The skill is available in every project:

```
git clone https://github.com/rafansmpj/artex-tenable-exposure-dashboard.git ~/.claude/skills/artex-tenable-exposure-dashboard
```

  For a single project, clone it into `.claude/skills/artex-tenable-exposure-dashboard` inside that project instead. Invoke it with `/artex-tenable-exposure-dashboard` or by asking about Artex and Tenable.

The repository root is the skill: `SKILL.md`, `references/` (Artex framework notes, finding-to-lane mapping guide), `scripts/` (dashboard builder, version bump), `assets/` (dashboard template, demo data) and `tests/`.

### 3. Configure

- Make sure the Tenable MCP connector is active in the same Claude environment.
- Optional: a different ACR threshold (default ≥ 8, set as `meta.acrMin`) or a tag to narrow the scope. The dashboard's scope labels follow it, and the builder rejects any asset below the threshold.

### 4. Where files go

| | Claude Desktop / claude.ai | Claude Code |
|---|---|---|
| Collected data | `data.json` in the session's working folder | `data.json` in the working folder |
| Dashboard | delivered as a download (and written to a connected folder when one is linked) | `artex-tenable-dashboard.html` in the working folder |

## Usage

```
"Build the ARTEX x Tenable offensive exposure dashboard"
"How could Artex exploit our environment, based on Tenable?"
"Map our Tenable critical findings to Artex capabilities"
"Rank our critical assets (ACR 8 or higher) by AES for an Artex engagement"
"Monte o dashboard de exposição ofensiva Artex com os dados do Tenable"
```

**How a run works**

1. **Collect assets** — Tenable One assets with ACR greater than or equal to 8, sorted by AES, plus the total in scope.
2. **Collect findings** — active critical/high findings on the top-AES assets, sorted by VPR.
3. **Map** — each distinct finding goes to one Artex lane following [`references/finding-mapping.md`](references/finding-mapping.md).
4. **Assemble** `data.json` (`assets`, `critcount`, `findings`, `meta`).
5. **Render** — `python -I scripts/build_dashboard.py --data data.json --template assets/dashboard-template.html --out artex-tenable-dashboard.html`.

## Outputs

- `artex-tenable-dashboard.html` — standalone interactive dashboard (dark, Tenable-branded; all CSS/JS/data embedded, opens offline). Four tabs: Artex Attack Surface, Target Assets (ACR ≥ 8), Finding → Technique Map, Exploitation Narrative.
- `data.json` — the collected and mapped data the dashboard was built from.

## Data flows

All environment data is read through the Tenable MCP connected to your Claude environment. The skill makes no other network calls and uses no web sources for environment data. No API keys are stored in the skill or requested in chat. The Artex framework description in `references/artex-framework.md` is static reference text.

## Known limitations

- **Mappings are inferences.** Artex chooses its coverage at runtime; a lane shows the capability most likely to engage a finding, not a documented exploit.
- **Finding sample.** Findings are pulled for the top ~25 assets by AES (up to ~150 findings), so the per-asset critical counts show relative density, not a full per-asset total.
- **Exploitation narrative.** The kill-chain steps in the template are a generic, web-first path. Review them against your own findings before presenting.
- **No AD path.** Artex has no native Active Directory or Kerberos modules, so identity attack paths are out of scope here — pair it with Tenable Identity Exposure for those.

## Testing

```
bash tests/run_demo.sh
```

This builds the dashboard from the fictional demo dataset and checks the data injection, lane rules (local privilege escalation stays in `chain`), AES ordering, ACR scope (every asset ACR ≥ 8), the honesty footer, and that an invalid lane or an asset below the ACR floor is rejected.

## Repository layout

```
artex-tenable-exposure-dashboard/
├── README.md                                this file
├── LICENSE                                  MIT
├── SKILL.md                                 skill instructions
├── CHANGELOG.md
├── VERSION
├── listing.yaml
├── references/                              artex-framework.md, finding-mapping.md
├── scripts/                                 build_dashboard.py, bump_version.py
├── assets/                                  dashboard-template.html, demo/ (fictional sample data)
├── tests/                                   run_demo.sh, check_demo.py
├── docs/                                    screenshots (demo data)
└── artex-tenable-exposure-dashboard.skill   packaged skill for Claude Desktop
```

## Disclaimer

For authorized security testing only. This skill does not run Artex or any offensive tooling; it only reads Tenable data and renders a page. Artex is a third-party project ([BaaRai/ARTEX](https://github.com/BaaRai/ARTEX), AGPL-3.0) and is not affiliated with this skill. All host names in the demo data and screenshots are fictional.

## License

MIT — see [LICENSE](LICENSE).
