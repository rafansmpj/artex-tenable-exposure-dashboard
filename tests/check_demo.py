#!/usr/bin/env python3
"""Checks a dashboard rendered from the demo data.

Usage: python3 -I tests/check_demo.py <sample_data.json> <rendered.html>
"""
import json
import re
import sys

data_path, html_path = sys.argv[1], sys.argv[2]
data = json.load(open(data_path, encoding="utf-8"))
html = open(html_path, encoding="utf-8").read()
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


m = re.search(r"window\.__DASH__ = (\{.*?\});\n/\* ===== END DASHBOARD DATA", html, re.S)
check(m is not None, "data block injected between the markers")
if m:
    injected = json.loads(m.group(1))
    check(injected == dict(data, meta=dict({"acrMin": 8}, **data.get("meta", {}))), "injected data equals the input data")

lanes = {"recon", "web", "inject", "discover", "binary", "chain"}
check(all(f["lane"] in lanes for f in data["findings"]), "every finding uses one of the six lanes")
aes = [a["aes"] for a in data["assets"]]
check(aes == sorted(aes, reverse=True), "assets sorted by AES descending")
check(all(a["acr"] >= 8 for a in data["assets"]), "every asset has ACR >= 8")
names = {a["name"] for a in data["assets"]}
check(all(set(f["assets"]) <= names for f in data["findings"]), "every finding asset is in the asset list")
privesc = [f for f in data["findings"] if re.search(r"EoP|privesc|local root", f["type"], re.I)]
check(privesc and all(f["lane"] == "chain" for f in privesc), "local privilege escalation stays in the chain lane")
check("Artex was not run" in html, "honesty footer present")
check(html.count("BEGIN DASHBOARD DATA") == 1, "single data block")

# The broken-data path must be refused
import subprocess, tempfile, os
bad = dict(data, findings=[dict(data["findings"][0], lane="exploit")])
with tempfile.TemporaryDirectory() as d:
    bp = os.path.join(d, "bad.json")
    json.dump(bad, open(bp, "w"))
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = subprocess.run([sys.executable, "-I", os.path.join(root, "scripts/build_dashboard.py"),
                        "--data", bp, "--template", os.path.join(root, "assets/dashboard-template.html"),
                        "--out", os.path.join(d, "x.html")], capture_output=True, text=True)
    check(r.returncode != 0 and "not in" in r.stderr, "invalid lane is rejected by the builder")
    low = dict(data, assets=[dict(data["assets"][0], acr=3)] + data["assets"][1:])
    lp = os.path.join(d, "low.json")
    json.dump(low, open(lp, "w"))
    r = subprocess.run([sys.executable, "-I", os.path.join(root, "scripts/build_dashboard.py"),
                        "--data", lp, "--template", os.path.join(root, "assets/dashboard-template.html"),
                        "--out", os.path.join(d, "y.html")], capture_output=True, text=True)
    check(r.returncode != 0 and "ACR below" in r.stderr, "asset below the ACR floor is rejected by the builder")

print(f"\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
