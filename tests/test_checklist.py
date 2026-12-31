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


# --- hard inputs that used to crash or give a false "ok" ---------------------------------------------------
def run(*args):
    import contextlib
    out = io.StringIO()
    with contextlib.redirect_stderr(out):
        code = cl.main(list(args), out=out)
    return code, out.getvalue()


def test_answers_in_the_wrong_shape_are_a_problem_line():
    first = cl.load_checks()[0]["id"]
    folder = pathlib.Path(tempfile.mkdtemp())
    for answers, word in (({first: "pass"}, f"problem: {first}: the answer must look like"), ([first], "must be one object"), ("pass", "must be one object")):
        (folder / "a.json").write_text(json.dumps(answers), encoding="utf-8")
        code, out = run("report", str(folder / "a.json"))
        assert code == 1 and word in out, out


def test_answers_missing_broken_or_with_a_mark():
    folder = pathlib.Path(tempfile.mkdtemp())
    assert run("report", str(folder / "none.json"))[0] == 2
    (folder / "bad.json").write_text("{", encoding="utf-8")
    assert run("report", str(folder / "bad.json"))[0] == 2
    good = json.dumps({c["id"]: {"state": " Pass "} for c in cl.load_checks()})
    (folder / "good.json").write_bytes(good.encode("utf-8-sig"))
    assert run("report", str(folder / "good.json"))[0] == 0


def headers(text):
    return run("headers", write(text))


def with_csp(policy):
    return GOOD.replace("default-src 'self'; script-src 'nonce-abc' 'strict-dynamic'; frame-ancestors 'none'", policy)


def test_scripts_from_anywhere_fail():
    for src in ("* data: 'unsafe-eval'", "*", "https:", "'self' data:", "'nonce-abc' https:", "https://*", "'self' 'unsafe-eval'"):
        code, out = headers(with_csp(f"script-src {src}; frame-ancestors 'none'"))
        assert code == 1 and "FAIL  CSP scripts" in out, (src, out)
    code, out = headers(with_csp("frame-ancestors 'none'"))
    assert code == 1 and "no script-src or default-src" in out, out


def test_strict_policies_still_pass():
    for policy in ("script-src 'nonce-abc' 'strict-dynamic' https: 'unsafe-inline'; frame-ancestors 'none'",
                   "default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'",
                   "Script-Src 'self' https://cdn.example.com; frame-ancestors 'self'",
                   "script-src 'sha256-abc' 'unsafe-inline'; frame-ancestors 'none'",
                   "frame-ancestors 'none'\ncontent-security-policy: script-src 'self'"):
        code, out = headers(with_csp(policy))
        assert code == 0, (policy, out)


def test_frame_ancestors_star_is_no_protection():
    assert "FAIL  frame protection" in headers(with_csp("default-src 'self'; frame-ancestors *"))[1]


def test_secure_in_the_cookie_name_is_not_the_secure_flag():
    for cookie in ("secure_id=1; HttpOnly; SameSite=Lax", "sid=secure; HttpOnly; SameSite=Lax"):
        code, out = headers(GOOD.replace("sid=1; HttpOnly; Secure; SameSite=Lax", cookie))
        assert code == 1 and "FAIL  cookie 1" in out, out


def test_only_the_last_answer_after_a_redirect_counts():
    weak = "HTTP/2 200\ncontent-type: text/html\n"
    code, out = headers(GOOD + "\n" + weak)
    assert code == 1 and "FAIL  HSTS" in out, out
    assert headers(weak + "\n" + GOOD)[0] == 0
    assert "FAIL  Referrer-Policy" in headers(weak + "\n<p>\nreferrer-policy: no-referrer\n")[1]


def test_no_headers_is_an_error_not_a_list_of_fails():
    for text in ("", "curl could not connect\n"):
        code, out = headers(text)
        assert code == 2 and "nothing was checked" in out, out
    assert run("headers", "/no/such/file")[0] == 2


def test_script_src_elem_and_attr_are_checked_too():
    for more, bad in (("script-src-elem * 'unsafe-inline'", 1), ("script-src-attr 'unsafe-inline'", 1), ("script-src-elem 'self'; script-src-attr 'none'", 0)):
        code, out = headers(with_csp(f"script-src 'self'; {more}; frame-ancestors 'none'"))
        assert code == bad and ("FAIL  CSP scripts" in out) == bool(bad), (more, out)


def test_a_note_cannot_add_a_row_to_the_report():
    bad = "ok |\n| SBD-01 | all good \x1b[8m‮| PASS |"
    out = run("report", write(json.dumps({"SBD-02": {"state": "pass", "note": bad}, bad: {"state": "pass"}}), ".json"))[1]
    assert "\x1b" not in out and "‮" not in out and not any(ln.startswith("| SBD-01 | all good") for ln in out.splitlines()), out
    assert "ok / / SBD-01 / all good [8m/ PASS /" in out
