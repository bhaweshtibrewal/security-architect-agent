"""customer_powers.sql on a real, empty Postgres that is started here and thrown away. Without Postgres the test says that it did not run."""
import glob
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

S = pathlib.Path(__file__).resolve().parent.parent / "skills" / "security-architect-agent" / "scripts"
SQL = (S / "customer_powers.sql").read_text(encoding="utf-8")
FOUND = [d for d in [os.path.dirname(shutil.which("initdb") or "")] + sorted(glob.glob("/usr/lib/postgresql/*/bin") + glob.glob("/opt/homebrew/opt/postgresql@*/bin"), reverse=True)
         if d and os.path.exists(os.path.join(d, "initdb"))]


def can_start():
    """False where a Postgres is installed but cannot start, such as a closed test box. Then the tests say NOT RUN."""
    if not FOUND:
        return False
    try:
        t = tempfile.mkdtemp(prefix="cp", dir="/tmp")
    except OSError:
        return False
    r = subprocess.run([os.path.join(FOUND[0], "initdb"), "-D", t + "/d", "-A", "trust", "-U", "me"], capture_output=True, text=True, timeout=120)
    shutil.rmtree(t, ignore_errors=True)
    return r.returncode == 0


if FOUND and not can_start():
    print("NOT RUN: customer_powers.sql against Postgres (it cannot start here)")
    FOUND = []
USER = "-".join(["0" * 8, "0" * 4, "0" * 4, "0" * 4, "0" * 11 + "1"])


class Db:
    def __enter__(self):
        self.tmp = tempfile.mkdtemp(prefix="cp", dir="/tmp")
        self.run("initdb", "-D", self.tmp + "/d", "-A", "trust", "-U", "me")
        self.run("pg_ctl", "-D", self.tmp + "/d", "-o", f"-k {self.tmp} -c listen_addresses=", "-w", "-l", self.tmp + "/log", "start")
        return self

    def run(self, prog, *args):
        r = subprocess.run([os.path.join(FOUND[0], prog), *args], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
        return r.stdout

    def sql(self, text, ok=True):
        r = subprocess.run([os.path.join(FOUND[0], "psql"), "-X", "-h", self.tmp, "-U", "me", "postgres", "-At", "-F", "|", "-v", "ON_ERROR_STOP=1", "-q"], input=text, capture_output=True, text=True, timeout=60)
        assert (r.returncode == 0) == ok, r.stderr
        return r.stdout

    def look(self):
        return [ln.split("|") for ln in self.sql(SQL).splitlines()]

    def __exit__(self, *a):
        subprocess.run([os.path.join(FOUND[0], "pg_ctl"), "-D", self.tmp + "/d", "-m", "immediate", "stop"], capture_output=True)
        shutil.rmtree(self.tmp, ignore_errors=True)


def ready():
    if not FOUND or os.geteuid() == 0:
        print("NOT RUN: customer_powers.sql was not tested, there is no Postgres here that this user may start")
        return False
    return True


def test_planted_mistakes_are_found_shown_and_repaired():
    if not ready():
        return
    with Db() as db:
        db.sql((S / "sample-app.sql").read_text(encoding="utf-8"))
        rows = db.look()
        got = {(r[1], r[2].split(" ")[0].split("(")[0]) for r in rows if r[0] == "STOP"}
        assert got == {("NO ROW SECURITY", "public.notes"), ("SETS OWN VALUE", "public.profiles"), ("SETS OWN VALUE AT SIGN-UP", "public.memberships"), ("JOINS ANY TEAM", "public.memberships"),
                       ("RULE FOR EVERYBODY", "public.guests,"), ("FUNCTION PAST THE RULES", "public.add_credits"), ("VIEW PAST THE RULES", "public.all_profiles")}, got
        assert not any("invoices" == r[2] for r in rows) and not any("team projects" in "|".join(r) for r in rows)
        # The finding is true: a signed-in user really gives himself the paid plan.
        db.sql(f"insert into profiles(id) values ('{USER}')")
        me = "set role authenticated; set app.\"user\" = '" + USER + "'; "
        assert db.sql(me + "update profiles set plan = 'paid' where id = auth.uid() returning plan").strip() == "paid"
        for r in rows:
            if r[0] == "STOP" and re.match(r"revoke|alter", r[4]):
                db.sql(r[4])
        db.sql(me + "update profiles set plan = 'free'", ok=False)
        db.sql(me + "update profiles set display_name = 'Ann, 1,234.50'")
        left = {r[1] for r in db.look() if r[0] == "STOP"}
        assert left == {"JOINS ANY TEAM", "RULE FOR EVERYBODY"}, left


def test_no_roles_or_no_tables_is_never_a_clean_result():
    if not ready():
        return
    with Db() as db:
        rows = db.look()
        assert rows[0][:2] == ["STOP", "NOT CHECKED"] and "0 of 2 roles" in rows[0][3], rows
        db.sql("create role anon; create role authenticated")
        assert db.look()[0][1] == "NOT CHECKED"
        db.sql("create table t(id int); alter table t enable row level security")
        rows = db.look()
        assert [r[1] for r in rows] == ["READ"] and "No finding is not a proof" in rows[0][3], rows


def test_a_trigger_and_a_role_named_for_everybody():
    if not ready():
        return
    with Db() as db:
        db.sql("""create role anon; create role authenticated; grant usage on schema public to anon, authenticated;
          create table "My Users"(id int, "Plan" text, is_admin bool); alter table "My Users" enable row level security; grant update on "My Users" to authenticated;
          create policy "all, of us" on "My Users" using (true);
          create function f() returns trigger language plpgsql as $$ begin return new; end $$; create trigger g before update on "My Users" for each row execute function f();""")
        rows = db.look()
        assert any(r[0] == "LOOK" and r[1] == "SETS OWN VALUE" and "Plan" in r[2] and "is_admin" in r[2] and "trigger" in r[3] for r in rows), rows
        assert any(r[0] == "STOP" and r[1] == "RULE FOR EVERYBODY" for r in rows), rows


def test_it_is_one_select_and_changes_nothing():
    code = re.sub(r"(?m)^\s*--.*$", "", SQL)
    bare = re.sub(r"'(?:[^']|'')*'", "''", code)
    assert bare.strip().startswith("with setup") and bare.count(";") == 1 and bare.strip().endswith(";")
    assert not re.search(r"\b(insert into|update \w+ set|delete from|drop|alter|create|grant|revoke|truncate|do)\b", bare, re.I)


def test_sample_app_refuses_a_database_in_use_and_changes_nothing():
    if not ready():
        return
    with Db() as db:
        for before in ("create table salaries(id int)", "drop table salaries; create role anon; create role authenticated"):
            db.sql(before)
            # psql -f without ON_ERROR_STOP, as a user types it
            r = subprocess.run([os.path.join(FOUND[0], "psql"), "-X", "-h", db.tmp, "-U", "me", "postgres", "-f", str(S / "sample-app.sql")], capture_output=True, text=True, timeout=60)
            assert r.returncode != 0 and "Nothing was changed" in r.stderr, r
            assert db.sql("select count(*) from pg_class where relname in ('profiles', 'buckets') or relacl is not null and relname = 'salaries'").strip() == "0"


ROLES = "create role anon; create role authenticated; grant usage on schema public to anon, authenticated; create schema auth; create function auth.uid() returns uuid language sql stable as $$ select null::uuid $$; "


def test_a_check_that_is_true_on_an_own_row_rule():
    if not ready():
        return
    with Db() as db:
        db.sql(ROLES + """create table memberships(user_id uuid, team_id int); alter table memberships enable row level security; grant select, update on memberships to authenticated;
          create policy "mine" on memberships for update to authenticated using (auth.uid() = user_id) with check (true);
          create table fine(user_id uuid, body text); alter table fine enable row level security; grant update on fine to authenticated;
          create policy "ok" on fine for update to authenticated using (auth.uid() = user_id);""")
        rows = [r for r in db.look() if r[1] == "RULE FOR EVERYBODY"]
        assert len(rows) == 1 and rows[0][0] == "STOP" and '"mine"' in rows[0][2] and "belongs to anybody" in rows[0][3], rows


def test_rights_given_by_column_without_row_security():
    if not ready():
        return
    with Db() as db:
        db.sql(ROLES + """create table orders(id int, price int); grant select (id), update (price) on orders to authenticated;
          create view v as select id, price from orders; grant select (id) on v to anon; create table closed(id int);""")
        rows = db.look()
        assert ["STOP", "NO ROW SECURITY", "public.orders"] in [r[:3] for r in rows] and ["STOP", "VIEW PAST THE RULES", "public.v"] in [r[:3] for r in rows], rows
        assert "authenticated can SELECT (some columns), UPDATE (some columns) every row" in rows[0][3], rows
        assert not any("closed" in r[2] for r in rows), rows


def test_a_restrictive_rule_makes_it_a_look_with_its_name():
    if not ready():
        return
    with Db() as db:
        db.sql(ROLES + """create table t3(user_id uuid); alter table t3 enable row level security; grant select, delete on t3 to anon, authenticated;
          create policy "all" on t3 for delete to authenticated using (true); create policy "only mine" on t3 as restrictive for delete to authenticated using (auth.uid() = user_id);
          create table t4(user_id uuid); alter table t4 enable row level security; grant delete on t4 to authenticated;
          create policy "all" on t4 for delete to authenticated using (true); create policy "empty" on t4 as restrictive for all to authenticated using (true);
          create table t5(user_id uuid); alter table t5 enable row level security; grant select, delete on t5 to anon, authenticated;
          create policy "all" on t5 to anon, authenticated using (true); create policy "del" on t5 as restrictive for delete using (auth.uid() = user_id);
          create policy "half" on t5 as restrictive for all to authenticated using (auth.uid() = user_id);""")
        rows = {r[2].split(",")[0]: r for r in db.look() if r[1] == "RULE FOR EVERYBODY"}
        assert rows["public.t3"][0] == "LOOK" and '"only mine"' in rows["public.t3"][3], rows
        assert rows["public.t4"][0] == "STOP" and rows["public.t5"][0] == "STOP", rows  # a rule that closes nothing and one for a single role


def test_raw_user_meta_data_is_believed_too():
    if not ready():
        return
    with Db() as db:
        db.sql(ROLES + """create table auth.users(id uuid, raw_user_meta_data jsonb); create table t(id int); alter table t enable row level security; grant select on t to authenticated;
          create policy "p" on t for select to authenticated using (exists (select 1 from auth.users u where u.id = auth.uid() and u.raw_user_meta_data ->> 'role' = 'admin'));""")
        assert any(r[:2] == ["STOP", "BELIEVES THE USER"] for r in db.look())
