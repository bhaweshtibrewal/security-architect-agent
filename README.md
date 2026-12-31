<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Security Architect Agent: Find out whether a customer can put himself on the paid plan. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Security Architect: build your app so people see only what is theirs

AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>Find out whether a customer can put himself on the paid plan.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.2" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/security-architect-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="From the invented worked example: a signed-in customer sets his own plan to paid, then two lines of SQL and the same attempt is refused." width="100%"></picture></p>

</div>

**Security Architect Agent** is a free, open-source AI agent skill. It finds what a customer can do in your app that you never meant, with a draft repair for each hole. Then it designs the next feature so that the hole is not built. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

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

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add security-architect -- npx -y bhaweshtibrewal-crew --only security-architect-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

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
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Security Architect Agent is one folder in the open Agent Skills format (`skills/security-architect-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install security-architect-agent@bhaweshtibrewal` or copy `skills/security-architect-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/security-architect-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/security-architect-agent
mkdir -p ~/.agents/skills && cp -R security-architect-agent/skills/security-architect-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### Is Security Architect Agent a Claude skill?

Yes. Security Architect Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Security Architect Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Security Architect Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/security-architect-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Security Architect Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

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
cp -R security-architect-agent/skills/security-architect-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/security-architect-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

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
