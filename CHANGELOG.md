# ARTEX x Tenable Offensive Exposure Dashboard — Changelog & Release Tracker

All notable changes to the `artex-tenable-exposure-dashboard` skill. Format: [Keep a Changelog](https://keepachangelog.com),
versioning: [SemVer](https://semver.org).

- **MAJOR** — the `data.json` contract changes (fields, lane keys) so older data files no longer render
- **MINOR** — new views, lanes, data sources or collection logic; old data files still render
- **PATCH** — wording, layout/CSS fixes, bug fixes, mapping or description tuning

The version is tracked in `VERSION`, `SKILL.md` frontmatter `metadata.version` and `listing.yaml` `version`.

Use `python3 scripts/bump_version.py <major|minor|patch> "summary"` to bump all three files and open a new entry.

## Release history

| Version | Date | Status | Summary |
|---------|------|--------|---------|
| 2.0.0 | 2026-12-18 | Released | Scope changed to business-critical assets (ACR ≥ 8); builder enforces the ACR floor |
| 1.0.0 | 2026-12-18 | Released | Initial release: Tenable One ACR ≤ 8 / AES-ranked exposure mapped to Artex capability lanes |

---

## [Unreleased]

### Added
### Changed
### Fixed

---

## [2.0.0] — 2026-12-18

### Added
- `meta.acrMin` (default 8) and optional `meta.scope` in `data.json`; the dashboard's scope labels (header pill, tab, KPI, view text) now render from them instead of being hard-coded.
- Builder check: `build_dashboard.py` rejects any asset whose ACR is below `meta.acrMin`, so a wrong-direction search filter can't reach the dashboard. Covered by a new test in `tests/check_demo.py`.
### Changed
- **Scope flipped to the high-criticality tier: assets with ACR ≥ 8 (8, 9 and 10)** instead of ACR ≤ 8. The `tenable_one_search_assets` filter now uses `">="`. Data files built for the old ACR ≤ 8 scope are rejected by the builder.
- Demo dataset and template fallback data moved to ACR 8 (a few at 10); README, listing and SKILL.md wording updated ("most exposed business-critical targets" instead of "softest targets").


## [1.0.0] — 2026-12-18

### Added
- Collection from Tenable One: assets with ACR ≤ 8 ranked by AES (`tenable_one_search_assets`), and their active critical/high findings ranked by VPR (`tenable_one_search_findings`).
- Mapping of every distinct finding to one of six Artex lanes (recon, web, inject, discover, binary, chain) following `references/finding-mapping.md`; local privilege escalation is always post-foothold (`chain`).
- `references/artex-framework.md`: what Artex is, the tools it actually drives, and the honest gaps the dashboard must state.
- Standalone Tenable-branded HTML dashboard with four tabs: Artex Attack Surface (click-to-expand lanes), Target Assets (click-to-expand per asset), Finding → Technique Map, Exploitation Narrative.
- `scripts/build_dashboard.py`: validates `data.json` and injects it into the template.
- Fictional demo dataset (`assets/demo/sample_data.json`) and `tests/run_demo.sh` regression test.
