# The Artex framework — what it is, and the honest basis for mapping

Source: **github.com/BaaRai/ARTEX** (AGPL-3.0; a community continuation of Autumn-27/ARTEX).
Read this before writing any mapping, so the dashboard stays truthful.

## What Artex actually is

Artex is an **LLM-driven autonomous penetration-testing platform** — a self-hosted,
multi-agent system (Go backend, Next.js UI, PostgreSQL) for *authorized* testing. Its
planner agent generates intents; worker agents execute them; a retester re-checks
findings; a human-in-the-loop approval gate guards out-of-scope or destructive steps.

**The single most important fact for this skill:** Artex ships **no fixed CVE list, no
named exploit modules, and no MITRE ATT&CK mapping.** Its LLM planner decides coverage
at runtime. Therefore every mapping this dashboard produces is an **informed inference** —
it shows which Artex *capability* would most plausibly engage a finding, not a documented
exploit. The dashboard must say this plainly (the template already does, in the "How to
read this" banner). Never imply Artex has a module named after a CVE.

## The tools Artex actually drives

Baked into its worker image (verbatim from the README):
`nmap, nuclei, httpx, katana, ffuf, dalfox, sqlmap, ripgrep, curl, npm`, plus bundled
nuclei templates and ffuf wordlists (`common.txt, api.txt, subdomains.txt, params.txt`).
Also: `ghidra_*` tools (decompile, strings, attack-surface ranking — binaries are analysed,
not executed), an opt-in shared Chromium browser (Playwright) for authenticated flows, a
recording MITM proxy, and agent tools `Bash, WebFetch, ExecuteExtraTool`, plus HTTP /
command / MCP (`mcp__<server>__<tool>`) custom tools.

## The six capability lanes (fixed — the template defines their colours/blurbs)

These are the lanes findings get mapped to. The first five are **direct** (Artex's own
reach); `chain` is **post-foothold** (reachable only after a web/service compromise gives
the worker a shell).

| lane       | name                        | kind         | Artex tools                         |
|------------|-----------------------------|--------------|-------------------------------------|
| `recon`    | Network & service recon     | direct       | nmap, httpx, katana                 |
| `web`      | Web & API exploitation      | direct       | nuclei, httpx, WebFetch, custom HTTP|
| `inject`   | Injection testing           | direct       | sqlmap, dalfox, Bash                |
| `discover` | Content & param discovery   | direct       | ffuf, katana                        |
| `binary`   | Binary & artifact analysis  | direct       | ghidra_*, WebFetch                  |
| `chain`    | Post-foothold chaining      | postfoothold | Bash, ExecuteExtraTool, mcp__*      |

## Honest gaps (keep these in the output)

- **No native Active Directory / Kerberos modules** — AD abuse would be operator-scripted
  via the Bash tool.
- **No baked-in SMB/RDP/credential-dumping toolset** — lateral movement relies on the LLM
  worker running supplied tooling.
- **Local privilege-escalation CVEs are post-foothold** — Artex reaches them only *after*
  a web/service compromise, so they belong in the `chain` lane, never in a direct lane.
- The mapping is a likelihood, not a certainty; Artex chooses coverage at runtime.

Because this environment is typically web/dev-heavy (hotsites, APIs, IIS/PHP apps,
dev/staging/PoC hosts), it sits squarely in Artex's web-first wheelhouse — that framing is
accurate and worth stating. The deep stack of Windows/Linux local-privesc CVEs is the
`chain` payoff once a foothold exists.
