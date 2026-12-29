#!/usr/bin/env python3
"""Secure-by-design checklist runner.

  python3 checklist.py list                       print the checklist as Markdown
  python3 checklist.py template > answers.json    an answers file to fill (pass, fail, n/a or unknown)
  python3 checklist.py report answers.json        a pass/fail report; exit 1 if any Critical or High item fails
                                                  (or the file has problems), exit 3 NOT REVIEWED if any Critical
                                                  or High item is still unknown, else exit 0
  python3 checklist.py headers saved-headers.txt   check a saved header dump (from curl -sI)
Standard library only. The checks live in checks.json next to this script.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
STATES = ("pass", "fail", "n/a", "unknown")
ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}


def load_checks(path=HERE / "checks.json"):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    ids = [c["id"] for c in data]
    assert len(ids) == len(set(ids)), "duplicate check ids"
    return data


def cmd_list(checks, out):
    for c in checks:
        print(f"### {c['id']} {c['title']} ({c['severity']})\n", file=out)
        print(f"- Ask: {c['ask']}\n- Why: {c['why']}\n- Verify: {c['verify']}\n", file=out)
    return 0


def cmd_template(checks, out):
    print(json.dumps({c["id"]: {"state": "unknown", "note": ""} for c in checks}, indent=2), file=out)
    return 0


def build_report(checks, answers):
    rows, problems = [], []
    known = {c["id"] for c in checks}
    for k in answers:
        if k not in known:
            problems.append(f"unknown check id in answers: {k}")
    for c in checks:
        a = answers.get(c["id"], {})
        state = str(a.get("state", "unknown")).lower()
        if state not in STATES:
            problems.append(f"{c['id']}: state '{state}' is not one of {', '.join(STATES)}")
            state = "unknown"
        if state == "n/a" and not str(a.get("note", "")).strip():
            problems.append(f"{c['id']}: n/a needs a note saying why")
        rows.append((c, state, str(a.get("note", "")).strip()))
    rows.sort(key=lambda r: (r[1] != "fail", r[1] != "unknown", ORDER.get(r[0]["severity"], 9)))
    return rows, problems


def cmd_report(checks, answers_path, out):
    answers = json.loads(pathlib.Path(answers_path).read_text(encoding="utf-8"))
    rows, problems = build_report(checks, answers)
    print("| Id | Check | Severity | State | Note |\n|---|---|---|---|---|", file=out)
    for c, state, note in rows:
        print(f"| {c['id']} | {c['title']} | {c['severity']} | {state.upper()} | {note} |", file=out)
    tally = {s: sum(1 for r in rows if r[1] == s) for s in STATES}
    print("\n" + " / ".join(f"{s}: {n}" for s, n in tally.items()), file=out)
    for p in problems:
        print(f"problem: {p}", file=out)
    blocking = [c["id"] for c, s, _ in rows if s == "fail" and c["severity"] in ("Critical", "High")]
    unreviewed = [c["id"] for c, s, _ in rows if s == "unknown" and c["severity"] in ("Critical", "High")]
    if blocking:
        print("BLOCKING: " + " ".join(blocking), file=out)
    if unreviewed:
        # An untouched template must never read as a pass. Unknown on a Critical or High check is not reviewed.
        print("NOT REVIEWED: " + " ".join(unreviewed), file=out)
    if blocking or problems:
        return 1
    return 3 if unreviewed else 0


MIN_HSTS = 15552000  # 180 days


def parse_headers(text: str):
    """Parse saved response headers (for example from curl -sI). Repeated names are kept as a list."""
    out = {}
    for line in text.splitlines():
        if ":" in line and not line.upper().startswith("HTTP/"):
            k, v = line.split(":", 1)
            out.setdefault(k.strip().lower(), []).append(v.strip())
    return out


def check_headers(h):
    res = []
    hsts = " ".join(h.get("strict-transport-security", []))
    m = re.search(r"max-age=(\d+)", hsts)
    res.append(("HSTS max-age of 180 days or more", bool(m and int(m.group(1)) >= MIN_HSTS)))
    csp = " ".join(h.get("content-security-policy", []))
    res.append(("CSP present", bool(csp)))
    script = re.search(r"script-src([^;]*)", csp)
    src = script.group(1) if script else csp
    loose = "'unsafe-inline'" in src and "'nonce-" not in src and "'strict-dynamic'" not in src
    res.append(("CSP scripts use a nonce or strict-dynamic, not bare unsafe-inline", bool(csp) and not loose))
    xfo = " ".join(h.get("x-frame-options", [])).upper()
    res.append(("frame protection (frame-ancestors or X-Frame-Options)", "frame-ancestors" in csp or xfo in ("DENY", "SAMEORIGIN")))
    res.append(("X-Content-Type-Options: nosniff", "nosniff" in " ".join(h.get("x-content-type-options", [])).lower()))
    res.append(("Referrer-Policy present", bool(h.get("referrer-policy"))))
    res.append(("Permissions-Policy present", bool(h.get("permissions-policy"))))
    for i, c in enumerate(h.get("set-cookie", []), 1):
        low = c.lower()
        res.append((f"cookie {i} has HttpOnly, Secure and SameSite", all(x in low for x in ("httponly", "secure", "samesite"))))
    return res


def add_extra(sub):
    hp = sub.add_parser("headers", help="check a saved header dump (curl -sI output)")
    hp.add_argument("file")


def run_extra(args, out):
    text = pathlib.Path(args.file).read_text(encoding="utf-8", errors="replace")
    results = check_headers(parse_headers(text))
    for name, ok in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}", file=out)
    return 0 if all(ok for _, ok in results) else 1


def main(argv=None, out=sys.stdout) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("template")
    r = sub.add_parser("report")
    r.add_argument("answers")
    add_extra(sub)
    args = p.parse_args(argv)
    checks = load_checks()
    if args.cmd == "list":
        return cmd_list(checks, out)
    if args.cmd == "template":
        return cmd_template(checks, out)
    if args.cmd == "report":
        return cmd_report(checks, args.answers, out)
    return run_extra(args, out)


if __name__ == "__main__":
    sys.exit(main())
