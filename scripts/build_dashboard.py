#!/usr/bin/env python3
"""
Build the ARTEX x Tenable Offensive Exposure Dashboard.

Injects a data file (collected from Tenable One) into the bundled HTML template,
producing a single self-contained dashboard. Run with -I so planted modules in the
data/template directory can't be imported.

Usage:
    python -I build_dashboard.py --data data.json \
        --template ../assets/dashboard-template.html \
        --out artex-tenable-dashboard.html

data.json schema
----------------
{
  "assets":   [ {"name": "demo-web-02", "aes": 857, "acr": 9}, ... ],   # ACR >= acrMin, ranked by aes desc
  "critcount":{ "demo-srv-04": 34, "demo-web-04": 20, ... },                  # crit/high density per asset
  "findings": [                                                      # distinct crit/high findings
     {"id": "CVE-2026-109618", "sev": "CRITICAL",
      "type": "PHP web RCE (PHP2Shell)",
      "lane": "web",                     # one of: recon web inject discover binary chain
      "tool": "nuclei + custom HTTP tool",
      "other": "Planner crafts the request via WebFetch/Bash curl; drops webshell...",
      "assets": ["demo-dev-04", "demo-web-04"]},
     ...
  ],
  "meta": { "generated": "2026-12-17", "totalInScope": 1200,
            "acrMin": 8,                    # scope floor (default 8); assets below it are rejected
            "scope": "ACR ≥ 8" }            # optional label override for the dashboard
}
"""
import argparse, json, os, re, sys

BEGIN = "/* ===== BEGIN DASHBOARD DATA (build_dashboard.py replaces this block) ===== */"
END   = "/* ===== END DASHBOARD DATA ===== */"

VALID_LANES = {"recon", "web", "inject", "discover", "binary", "chain"}


def validate(data):
    errs = []
    if not isinstance(data.get("assets"), list) or not data["assets"]:
        errs.append("assets must be a non-empty list")
    if not isinstance(data.get("findings"), list) or not data["findings"]:
        errs.append("findings must be a non-empty list")
    for i, f in enumerate(data.get("findings", [])):
        for k in ("id", "sev", "type", "lane", "tool", "other", "assets"):
            if k not in f:
                errs.append(f"findings[{i}] missing '{k}'")
        if f.get("lane") not in VALID_LANES:
            errs.append(f"findings[{i}].lane '{f.get('lane')}' not in {sorted(VALID_LANES)}")
    data.setdefault("critcount", {})
    meta = data.setdefault("meta", {})
    acr_min = meta.setdefault("acrMin", 8)
    low = [a.get("name", "?") for a in data.get("assets", [])
           if isinstance(a.get("acr"), (int, float)) and a["acr"] < acr_min]
    if low:
        errs.append(f"{len(low)} asset(s) have ACR below {acr_min} (scope is ACR >= {acr_min}); "
                    f"check the search filter: {', '.join(low[:5])}")
    return errs


def main():
    ap = argparse.ArgumentParser(description="Build the ARTEX x Tenable exposure dashboard.")
    ap.add_argument("--data", required=True, help="Path to the collected data JSON")
    ap.add_argument("--template", required=True, help="Path to dashboard-template.html")
    ap.add_argument("--out", required=True, help="Path to write the finished dashboard")
    args = ap.parse_args()

    with open(args.data, encoding="utf-8") as fh:
        data = json.load(fh)
    errs = validate(data)
    if errs:
        print("Data validation failed:\n  - " + "\n  - ".join(errs), file=sys.stderr)
        sys.exit(1)

    with open(args.template, encoding="utf-8") as fh:
        tpl = fh.read()
    if BEGIN not in tpl or END not in tpl:
        print("Template is missing the DASHBOARD DATA markers.", file=sys.stderr)
        sys.exit(1)

    payload = "window.__DASH__ = " + json.dumps(data, ensure_ascii=False) + ";"
    # Replace everything between the markers (inclusive of the old body) with the payload.
    new = re.sub(
        re.escape(BEGIN) + r".*?" + re.escape(END),
        BEGIN + "\n" + payload + "\n" + END,
        tpl, count=1, flags=re.DOTALL,
    )

    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(new)
    print(f"Wrote {args.out}  "
          f"({len(data['assets'])} assets, {len(data['findings'])} findings)")


if __name__ == "__main__":
    main()
