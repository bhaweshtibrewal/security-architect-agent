<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Security Architect Agent: Find out whether a customer can put himself on the paid plan. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Security Architect: build your app so people see only what is theirs

AI agent skill for any AI assistant or agent.

<h3>Find out whether a customer can put himself on the paid plan.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.3" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/security-architect-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="From the invented worked example: a signed-in customer sets his own plan to paid, then two lines of SQL and the same attempt is refused." width="100%"></picture></p>

</div>

**Security Architect Agent** is a free, open-source AI agent skill. It finds what a customer can do in your app that you never meant, with a draft repair for each hole. Then it designs the next feature so that the hole is not built. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

**Can a customer put himself on the paid plan?** With row level security he may change his own row. If `plan` stands in that row, the browser console
is enough. Supabase's advisor has no check for single columns. Paste one read-only query into the SQL editor:

```text
STOP  SETS OWN VALUE   public.profiles (credits, plan)   authenticated can UPDATE these columns in each row that policy "own profile" lets through
STOP  JOINS ANY TEAM   public.memberships (team_id)      policy "join" checks auth.uid() = user_id and never looks at team_id
STOP  NO ROW SECURITY  public.notes                      anon and authenticated can SELECT, INSERT, UPDATE, DELETE every row of everybody
```

Shortened, from the invented app in `scripts/sample-app.sql`. Each line comes with a draft repair in SQL:

```sql
revoke update on public.profiles from anon, authenticated; grant update (display_name) on public.profiles to authenticated;
```

`skills/security-architect-agent/scripts/customer_powers.sql` is one SELECT. It reads the rules of the database and never your rows. It changes nothing.

## What it does

<h3>What stands open to strangers</h3>

<img align="right" src="assets/row-1.svg" alt="What stands open to strangers: quoted from the worked example" width="470">

One read-only query lists the tables, views and functions that a visitor or any customer can use.

<br clear="all">

<h3>Each hole told as a story</h3>

<img align="right" src="assets/row-2.svg" alt="Each hole told as a story: quoted from the worked example" width="470">

You hear who does what and what he then has, with the worst one first.

<br clear="all">

<h3>A new feature gets its rules first</h3>

<img align="right" src="assets/row-3.svg" alt="A new feature gets its rules first: quoted from the worked example" width="470">

It writes down how somebody could abuse the feature, then a requirement that a test can check.

<br clear="all">

<h3>Security headers from one saved answer</h3>

<img align="right" src="assets/row-4.svg" alt="Security headers from one saved answer: a captured run" width="470">

It reads the headers your site sends and names each one that is missing.

<br clear="all">

**What it won't do:** trying every door of a running app (use the [Security Lead Agent](https://github.com/bhaweshtibrewal/security-lead-agent)) or double charges and races (use the [Backend Hardening Engineer Agent](https://github.com/bhaweshtibrewal/backend-hardening-engineer-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. **What a customer can change that he should not.** Plan, credits, role, the team he belongs to.
2. **What stands open.** Tables, views, functions and file buckets that a stranger or any customer can use.
3. **A draft repair in SQL** for each line, and the second run that shows it closed.
4. **The first hour**, step by step, for an app on Supabase.
5. **A threat model for a new feature** that ends in requirements a test can check.
6. **Sign-in design**: reset, passkeys, recovery, sessions and support access.
7. **Ten checks and five layers** as a report. Unknown never counts as passed.
8. **Security headers** from one saved answer.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/security-architect-agent
cd security-architect-agent/examples
python3 ../skills/security-architect-agent/scripts/checklist.py headers headers.txt
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/security-architect-agent
```

Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only security-architect-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run</b></summary>

## First run

You get a first result from what you paste or point at, before any question. Then the skill reads `.crew/profile.md` (shared
by every crew member) and `.crew/security-architect-agent.md` if they exist, asks at most 3 short questions with defaults and offers to
save the answers: whether the browser talks to the database directly, the names of its roles if they are not the usual ones and which columns only you may change. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

</details>

<details>
<summary><b>Example prompts</b></summary>

## Example prompts

```text
My app runs on Supabase and I go live on Monday. Can a customer give himself the paid plan? Give me the query and read the result with me.

Review this branch against the secure-by-design checklist and tell me what blocks the merge.

We are designing a new SaaS with paid AI calls and file uploads. Walk the checklist on our design doc.

Threat-model our new file sharing feature: sketch the data flow, mark trust boundaries and give me testable security requirements.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Security Architect Agent is one folder in the open Agent Skills format (`skills/security-architect-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/security-architect-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install security-architect-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/security-architect-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only security-architect-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/security-architect-agent
mkdir -p ~/.agents/skills && cp -R security-architect-agent/skills/security-architect-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### Does Security Architect Agent work with my AI assistant?

Yes. Security Architect Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Security Architect Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install security-architect-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/security-architect-agent
/plugin install security-architect-agent@security-architect-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/security-architect-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/security-architect-agent
cp -R security-architect-agent/skills/security-architect-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/security-architect-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/security-architect-agent/SKILL.md
    the workflow (Agent Skills format)
skills/security-architect-agent/references/
    tables, templates and the worked example
skills/security-architect-agent/scripts/
    the scripts the skill runs
AGENTS.md                         the same workflow for other agents
tests/                            plain-assert tests (python3 tests/run_all.py)
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic turns off checks that only apply to video-study repos
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/security-architect-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

<details>
<summary><b>More</b></summary>

## What the script does not see

`customer_powers.sql` reads rules, not intentions: a rule with a mistake in its logic passes. It does not see what your server does with the service key
or what happens inside a trigger or a function. It finds plan and role columns by English names, all others come as a list to read.
`checklist.py` is only as true as the answers typed in. `headers` reads one saved answer, the last one after redirects.

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/security-architect-agent/issues/new?template=agent-got-it-wrong.yml&agent=Security%20Architect%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/security-architect-agent/edit/main/skills/security-architect-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`.

Security Architect Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
