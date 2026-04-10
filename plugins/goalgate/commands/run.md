---
description: Start an opt-in Goal Gate intake. Turn a task into explicit goals, success criteria, and a verification plan before any implementation work begins.
argument-hint: [task]
allowed-tools: [Read, Glob, Grep, Bash, Write, Edit]
---

# Goal Gate Run

## Arguments

The user invoked this command with: `$ARGUMENTS`

If `$ARGUMENTS` is empty, stop and ask the user for the task they want to gate.

## Preflight

Before asking questions:

1. Read `plugins/goalgate/skills/goalgate/SKILL.md`.
2. Run:

```bash
python3 plugins/goalgate/scripts/goalgate.py discover --workspace . --prompt "$ARGUMENTS"
```

3. Summarize:
   - inferred task kind,
   - discovered repo signals,
   - candidate verifiers,
   - verification strength.

Do not start implementation during preflight.

## Goal Discovery

Ask only the missing questions required to lock the task:

1. What exact end state should be true when this task is done?
2. Which observable checks decide success?
3. What constraints or non-goals should Goal Gate protect?
4. If reliable automation is missing, what evidence is acceptable before proceeding?

Keep the questions concise and grounded in the discovered repo signals.

## Goal Packet

After discovery, present a compact goal packet with these exact sections:

### Goal

State the approved end goal in one or two sentences.

### Success Criteria

List the concrete acceptance checks.

### Verification Plan

List the planned verifiers in the order they should run.

- Prefer repo-native checks first: tests, repro scripts, lint, typecheck, browser checks, benchmarks.
- Mark each verifier as `fast`, `targeted`, `full`, or `manual`.

### Warnings

- If no reliable automated verifier was found, say exactly:

```text
Warning: no reliable automated verifier was found in this repo for this task. Goal Gate can proceed only with the agreed checklist or manual review.
```

### Approval

Ask the user to reply with one of:

- `go ahead`
- `revise`
- `cancel`

## Approval Gate

Do not edit files, start implementation, or present code changes before the user gives explicit approval.

If the user chooses to proceed with warning-only verification, restate the warning and confirm that Goal Gate is continuing with weaker evidence.

## After Approval

Once the user approves:

1. Restate the final goal packet.
2. Save a session file under `.goal-gate/sessions/`.
3. Begin implementation and report progress against the saved criteria.

Use this command to save a structured session file:

```bash
python3 plugins/goalgate/scripts/goalgate.py draft \
  --workspace . \
  --prompt "$ARGUMENTS" \
  --goal "<approved goal>" \
  --criterion "<criterion 1>" \
  --constraint "<constraint 1>" \
  --approved \
  --output ".goal-gate/sessions/<timestamp>-<slug>.json"
```

Repeat `--criterion`, `--constraint`, and `--non-goal` as needed.

## Example Usage

```text
/goalgate:run fix the dashboard filters
/goalgate:run refactor auth middleware without behavior changes
/goalgate:run add a signup CTA on the mobile login page
```
