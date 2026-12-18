# Mapping Tenable findings to Artex lanes

This is the classification heuristic for turning each distinct Tenable finding into one
`findings[]` entry. The goal is a *defensible, honest* inference about which Artex
capability would most plausibly engage the finding — not a claim that Artex has a
module for that CVE. When unsure, prefer the lane that reflects how Artex would first
*reach* the vulnerability over the lane of its ultimate impact.

For each distinct finding produce:
`{id, sev, type, lane, tool, other, assets}` where
- `id` — CVE id, or a short finding-name group (e.g. "Windows KB rollups (Server 2019/2022)").
- `sev` — "CRITICAL" or "HIGH".
- `type` — one short human phrase for the vulnerability class (e.g. "IIS / .NET web RCE").
- `lane` — one of recon/web/inject/discover/binary/chain (see below).
- `tool` — the concrete Artex tool(s), "+"-separated (e.g. "nuclei + httpx").
- `other` — one sentence on *how Artex performs it* / other ways it could drive it
  (its Bash / HTTP / MCP custom-tool surface). This is the attack explanation shown on click.
- `assets` — the in-scope asset names carrying this finding.

## Decision guide (first match wins)

1. **Remotely-exploitable web / app / service RCE** → `web`.
   Web servers, IIS/.NET, PHP, HTTP services, WebDAV, OLE/MMC web-delivered, browser/image
   RCE (libwebp), SmartScreen/MSHTML web-delivery bypasses.
   tool: `nuclei + httpx` or `nuclei + custom HTTP tool` or `WebFetch + browser`.
   Examples: PHP2Shell (CVE-2026-109618/109619), NemesIIS (CVE-2026-142748),
   WebDAV RCE (CVE-2025-33053), MMC RCE (CVE-2024-43572), libwebp (CVE-2023-4863),
   Office/HTML RCE (CVE-2023-36884), MSHTML (CVE-2024-38112), SmartScreen (CVE-2023-36025).

2. **SQL injection / XSS / command injection on a web app** → `inject`.
   tool: `sqlmap`, `dalfox`, or `sqlmap + dalfox`. (WAS findings often land here.)

3. **Malicious-archive / malicious-file RCE delivered through an upload or file endpoint**
   → `discover` (Artex finds the endpoint with ffuf, then delivers).
   tool: `ffuf + WebFetch`. Examples: WinRAR ACE (CVE-2018-20250), WinRAR traversal
   (CVE-2025-8088).

4. **Exposed binary / firmware / thick-client / appliance artifact** → `binary`.
   tool: `ghidra_* + WebFetch`.

5. **Local privilege escalation / kernel EoP / sudo / polkit — anything needing an existing
   shell** → `chain` (post-foothold). Never a direct lane.
   tool: `Bash worker` (add `+ browser` if the foothold is browser-triggered).
   Examples: PwnKit (CVE-2021-4034), Baron Samedit (CVE-2021-3156), netfilter
   (CVE-2021-22555), Linux kernel dumpable (CVE-2021-3864), Windows CLFS/Task-Scheduler/
   AFD/kernel EoP (CVE-2023-28252, CVE-2024-49039, CVE-2024-35250, CVE-2024-38193, ...).

6. **Missing OS patch rollups with no single remote vector** (Windows KB bundles, .NET
   framework updates) → `recon` (version/patch fingerprinting flags the host; the specific
   EoP CVEs inside feed the `chain` lane). Group many KBs into one entry per host-family.
   tool: `nmap + nuclei`.

7. **Open ports / exposed services / discovery findings with no exploit yet** → `recon`.
   tool: `nmap + httpx`.

## Notes

- One finding can touch many assets — list them all in `assets`; the dashboard de-dupes.
- Keep `type` and `other` crisp; they drive the click-to-expand panels.
- `critcount` is the per-asset count of crit/high findings you observed (relative density,
  for the asset table badge) — not a full environment total.
- When a CVE is primarily EoP but was delivered by a web vector in the wild, map by *how
  Artex would reach it here*: if the host is a web/IIS tier, the realistic path is
  web foothold → `chain` escalation, so the EoP entry stays `chain`.
