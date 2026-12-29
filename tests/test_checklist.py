import io
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/security-architect-agent/scripts"))
import checklist as cl  # noqa: E402

GOOD = """HTTP/2 200
strict-transport-security: max-age=63072000; includeSubDomains; preload
content-security-policy: default-src 'self'; script-src 'nonce-abc' 'strict-dynamic'; frame-ancestors 'none'
x-content-type-options: nosniff
referrer-policy: strict-origin-when-cross-origin
permissions-policy: camera=()
set-cookie: sid=1; HttpOnly; Secure; SameSite=Lax
"""


def write(text, suffix=".txt"):
    f = pathlib.Path(tempfile.mkdtemp()) / ("f" + suffix)
    f.write_text(text, encoding="utf-8")
    return str(f)


def test_checks_load_and_cover_ten_plus_layers():
    checks = cl.load_checks()
    ids = [c["id"] for c in checks]
    assert sum(i.startswith("SBD-") for i in ids) == 10 and sum(i.startswith("LAYER-") for i in ids) == 5
    for c in checks:
        assert c["severity"] in cl.ORDER and c["ask"] and c["verify"]


def test_template_round_trip_is_all_unknown():
    buf = io.StringIO()
    cl.main(["template"], out=buf)
    data = json.loads(buf.getvalue())
    assert all(v["state"] == "unknown" for v in data.values())


def test_report_blocks_on_critical_fail():
    answers = {"SBD-01": {"state": "fail", "note": "orders route skips owner check"}}
    buf = io.StringIO()
    code = cl.main(["report", write(json.dumps(answers), ".json")], out=buf)
    assert code == 1 and "BLOCKING: SBD-01" in buf.getvalue()


def test_report_na_needs_note_and_bad_state_flagged():
    answers = {"SBD-07": {"state": "n/a"}, "SBD-08": {"state": "maybe"}, "NOPE": {"state": "pass"}}
    rows, problems = cl.build_report(cl.load_checks(), answers)
    joined = " ".join(problems)
    assert "n/a needs a note" in joined and "'maybe'" in joined and "unknown check id" in joined


def test_report_all_pass_is_clean():
    answers = {c["id"]: {"state": "pass", "note": ""} for c in cl.load_checks()}
    assert cl.main(["report", write(json.dumps(answers), ".json")], out=io.StringIO()) == 0


def test_headers_good_dump_passes():
    buf = io.StringIO()
    assert cl.main(["headers", write(GOOD)], out=buf) == 0 and "FAIL" not in buf.getvalue()


def test_headers_weak_dump_fails():
    weak = "HTTP/1.1 200 OK\ncontent-security-policy: script-src 'self' 'unsafe-inline'\nset-cookie: sid=1\n"
    buf = io.StringIO()
    code = cl.main(["headers", write(weak)], out=buf)
    out = buf.getvalue()
    assert code == 1 and "FAIL  HSTS" in out and "FAIL  CSP scripts" in out and "FAIL  cookie 1" in out


def test_untouched_template_is_not_reviewed_and_exits_nonzero():
    import contextlib, io, json, tempfile, os
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cl.main(["template"], out=buf)
    d = tempfile.mkdtemp()
    p = os.path.join(d, "answers.json")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(buf.getvalue())
    rep = io.StringIO()
    code = cl.main(["report", p], out=rep)
    assert code != 0 and code == 3
    assert "NOT REVIEWED:" in rep.getvalue() and "SBD-01" in rep.getvalue()


def test_unknown_medium_only_is_clean():
    import io, json, tempfile, os
    checks = cl.load_checks()
    answers = {c["id"]: {"state": "pass", "note": ""} for c in checks}
    answers["SBD-10"] = {"state": "unknown", "note": ""}
    d = tempfile.mkdtemp()
    p = os.path.join(d, "a.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(answers, fh)
    rep = io.StringIO()
    assert cl.main(["report", p], out=rep) == 0
