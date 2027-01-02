# Changelog

All notable changes to Security Architect Agent are listed here. Versions follow semantic versioning.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Security Architect: build your app so people see only what is theirs". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

Run `customer_powers.sql` again on a database you checked before: three kinds of open doors gave no STOP.

- Fixed: `sample-app.sql` run by mistake on a database in use, for example a Supabase project, gave strangers the right to read and signed-in users the right to change every table in `public`. It now stops before it changes anything and names its own five tables only. **If you ran v0.5.0 of it on a real database, look at your grants.**
- Fixed: an update rule with `with check (true)` lets a user give a row to anybody. It was not reported.
- Fixed: a table without row security whose rights were given by column was not reported. The same for a view.
- Fixed: a rule that reads `raw_user_meta_data` was not reported as one that believes the user.
- Changed: a rule for everybody that a restrictive rule also covers is LOOK with the name of that rule, not STOP.
- Fixed: the headers check of `checklist.py` did not look at `script-src-elem` and `script-src-attr`. **A page that passed before can fail now.**
- Fixed: a note in the answers file could add rows to the report.

## v0.5.0

- New: `scripts/customer_powers.sql`, one read-only query for Supabase and other Postgres databases with row level security. It shows what a signed-in customer or a stranger can do: set his own plan, credits or role, join any team, call functions and read tables, views and buckets past the rules. Each line has a draft repair. Tested on a real Postgres with an invented app.
- New: `references/first-hour.md` for one person with an app on Supabase, with links and dates.
- New: `scripts/sample-app.sql`, an invented app with planted mistakes to try it on.
- Changed: `SKILL.md` starts with that query and is shorter. The set-up asks 3 questions.

## v0.4.1

- Fixed: a content security policy with `script-src *`, `https:`, `data:` or `'unsafe-eval'` passed. It fails now and the line says why. A policy with no `script-src` and no `default-src` fails too. **A page that passed before can fail now.**
- Fixed: `frame-ancestors *` counted as frame protection.
- Fixed: a cookie with "secure" in its name or value passed as having the Secure flag.
- Fixed: after a redirect (`curl -sIL`) the headers of every answer were mixed, so a last page with no HSTS passed. Only the last answer counts now, and a saved page body is not read as headers.
- Fixed: `style-src 'unsafe-inline'` was reported as a script problem when there was no `script-src`.
- Fixed: an answers file in the wrong shape crashed the report. It is a problem line now, and an empty, missing or broken file is one error line and exit 2.
- `SKILL.md` and the README now say what the script does not see.

## v0.4.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `security-architect-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
