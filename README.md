# Goal Gate

Goal Gate is a verifier-first Codex plugin for task intake.

It is designed for the moment before coding starts, when a request is still vague, success criteria are fuzzy, and the agent could otherwise drift into implementation without a shared definition of done.

Goal Gate makes the agent stop and lock the contract first:

1. define the end goal,
2. inspect the repo for measurable verifiers,
3. ask only the missing questions,
4. draft a compact goal packet,
5. require explicit approval before implementation.

The plugin is opt-in. It does not change normal Codex behavior unless you choose to use it.

## What It Solves

Goal Gate is useful when:

- the task is underspecified,
- the repo has tests or browser checks that should drive acceptance,
- you want a tighter feedback loop before implementation,
- you want the agent to ask better questions instead of guessing.

Good fits:

- bug fixes,
- refactors,
- frontend or visual tasks,
- research or documentation tasks,
- any work where verification strength matters.

## How It Works

When you invoke Goal Gate, it:

1. scans the workspace for signals such as tests, scripts, Playwright config, Make targets, and CI files,
2. infers the likely task type such as `bugfix`, `refactor`, or `website`,
3. proposes candidate verifiers and a verification strength,
4. asks only the questions needed to lock the goal,
5. presents a goal packet with:
   - Goal
   - Success Criteria
   - Verification Plan
   - Warnings
6. waits for explicit approval before coding.

If the repo does not contain a reliable automated verifier, Goal Gate does not hard block. It switches into warning mode and asks what weaker evidence is acceptable.

## What Gets Saved

Approved sessions can be written under:

```text
.goal-gate/sessions/<timestamp>-<slug>.json
```

These session files capture:

- the original task prompt,
- inferred task kind,
- approved goal,
- success criteria,
- constraints and non-goals,
- discovered verifiers and warning state,
- approval status.

## Install In A Repo

Goal Gate is packaged as a repo-local Codex plugin.

If you are using this repo directly, the plugin is already wired through:

- `plugins/goalgate/`
- `.agents/plugins/marketplace.json`

To install it in another repo:

1. copy `plugins/goalgate/` into that repo,
2. add a repo marketplace file at `.agents/plugins/marketplace.json`,
3. restart Codex,
4. open `/plugins`,
5. install `Goal Gate` from the local marketplace.

Minimal marketplace example:

```json
{
  "name": "goalgate-local",
  "interface": {
    "displayName": "Goal Gate Local"
  },
  "plugins": [
    {
      "name": "goalgate",
      "source": {
        "source": "local",
        "path": "./plugins/goalgate"
      },
      "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL"
      },
      "category": "Coding"
    }
  ]
}
```

## Install Globally

If you want Goal Gate available across repos on your machine, this repo now includes a personal-install script:

```bash
bash scripts/install-goalgate-global.sh
```

The script:

- copies `plugins/goalgate/` into `~/.codex/plugins/goalgate`,
- creates or updates `~/.agents/plugins/marketplace.json`,
- preserves other plugins already listed in your personal marketplace,
- refreshes the `goalgate` entry idempotently.

After it runs, restart Codex and install or enable `Goal Gate` from the personal marketplace in `/plugins`.

## Use In Codex

Portable invocation:

```text
$goalgate fix the dashboard filter bug
```

Surface-specific note:

- Codex CLI: use `$goalgate` or `/skills`.
- Codex app: enabled skills may also appear in the slash menu as `/goalgate`.

You can also:

1. open `/skills`,
2. choose `Goal Gate`,
3. let Codex insert `$goalgate`,
4. append your task and submit.

Example prompts:

```text
$goalgate fix the dashboard filter bug
$goalgate refactor auth middleware without behavior changes
$goalgate create a highly visual product website that feels premium and polished
```

Goal Gate should then ask targeted follow-up questions, draft a goal packet, and wait for `go ahead`, `revise`, or `cancel`.

## Current Scope

What Goal Gate supports today:

- repo discovery,
- verifier suggestion,
- task-type-specific clarification questions,
- approval gating,
- session drafting.

What it does not currently do:

- record implementation iterations,
- capture GIFs or videos,
- run a full attempt-by-attempt execution harness.

## Distribution

Today, the supported distribution model is local marketplace distribution.

That means:

- repo-scoped distribution through `$REPO_ROOT/.agents/plugins/marketplace.json`,
- personal distribution through `~/.agents/plugins/marketplace.json`,
- plugin files stored locally and loaded by Codex through marketplace entries.

At the time of writing, OpenAI's Codex docs state that official public Plugin Directory publishing is not yet self-serve.

Relevant official docs:

- Plugins overview: https://developers.openai.com/codex/plugins
- Build plugins: https://developers.openai.com/codex/plugins/build

## Local Verification

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```
