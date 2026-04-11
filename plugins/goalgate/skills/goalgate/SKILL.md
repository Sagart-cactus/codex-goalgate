---
name: goalgate
description: Use when the user wants an explicit verifier-first intake before implementation. This skill discovers measurable checks in the repo, asks only the missing questions, drafts a goal packet, warns when verification is weak, and waits for explicit approval before work begins.
disable-model-invocation: false
---

# Goal Gate

Goal Gate is opt-in. Use it only when the user explicitly invokes `$goalgate`, invokes `/goalgate` in a Codex surface that exposes enabled skills in the slash menu, or asks for a verifier-first intake.

## Core Rules

1. Discover before asking. Inspect the repo for measurable signals first.
2. Prefer external feedback over model judgment. Tests, repro scripts, browser checks, lint, typecheck, benchmarks, and CI signals are stronger than subjective review.
3. Ask only the missing questions. Do not force a questionnaire when the repo already gives a clear verification path.
4. Approval is mandatory. Do not start implementation before a clear user go-ahead.
5. Warning-only execution is allowed. If no reliable automated verifier exists and the user still wants to proceed, continue only after restating the warning.
6. Restate the contract before coding. Once approved, summarize the final goal, success criteria, verification plan, and warning state.

## Workflow

### 1. Discover repo signals

Run:

```bash
python3 plugins/goalgate/scripts/goalgate.py discover --workspace . --prompt "<task>"
```

Use the result to identify:

- task kind,
- ecosystem and toolchain,
- likely verifiers,
- missing pieces that require user input.

### 2. Ask targeted questions

Keep the intake focused on four areas:

- end goal,
- measurable success criteria,
- constraints and non-goals,
- fallback evidence if automated verification is weak.

Tailor the follow-up to task type:

- `bugfix`: ask for repro, failure mode, and regression signal.
- `refactor`: ask what must not change and whether perf or API stability matters.
- `website`: ask for viewport, interaction, and visual acceptance criteria.
- `research`: ask for evidence bar, source quality, and review standard.
- `data`: ask for invariants, row-level checks, and rollback expectations.
- `ops`: ask for metrics, alerts, and blast-radius constraints.

### 3. Draft the goal packet

Present four sections:

1. `Goal`
2. `Success Criteria`
3. `Verification Plan`
4. `Warnings`

Make the verification plan ordered and concrete.

- `fast`: cheapest signal that tests the main hypothesis
- `targeted`: focused checks for the changed behavior
- `full`: broader regression coverage
- `manual`: checklist or judgment fallback

### 4. Wait for explicit approval

Ask for:

- `go ahead`
- `revise`
- `cancel`

Do not code before approval.

### 5. Save the approved session

After approval, save a session file:

```bash
python3 plugins/goalgate/scripts/goalgate.py draft \
  --workspace . \
  --prompt "<task>" \
  --goal "<approved goal>" \
  --criterion "<criterion 1>" \
  --constraint "<constraint 1>" \
  --approved \
  --output ".goal-gate/sessions/<timestamp>-<slug>.json"
```

### 6. Execute against the approved criteria

Once work begins:

- report progress against the saved criteria,
- run the smallest viable verifier first,
- keep the user aware of warning-only situations,
- do not quietly drift beyond the approved goal.

## Verification Strength Ladder

- `strong`: repo-native tests, browser automation, repro scripts, or benchmarks are available.
- `moderate`: only partial checks exist, such as lint, typecheck, or build.
- `warning_only`: no reliable automated verifier was found; Goal Gate must warn and ask whether the user still wants to proceed.

## Required Warning Text

When no reliable automated verifier exists, use this exact warning:

```text
Warning: no reliable automated verifier was found in this repo for this task. Goal Gate can proceed only with the agreed checklist or manual review.
```
