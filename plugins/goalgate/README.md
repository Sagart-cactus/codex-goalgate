# Goal Gate Plugin

Goal Gate is an opt-in Codex plugin that turns a loose task request into an explicit goal packet before implementation.

## Entry Point

```text
/goalgate:run <task>
```

## Flow

1. inspect the current repo for tests, scripts, browser checks, CI, and other measurable signals,
2. infer the task kind and draft likely verifiers,
3. ask only the missing questions needed to lock the goal,
4. present a goal packet with:
   - goal
   - success criteria
   - verification plan
   - warnings
5. wait for explicit approval,
6. proceed only after approval, with progress reported against the agreed criteria.

## Warning Mode

If no reliable automated verifier is discovered, Goal Gate does not hard block. It warns clearly and asks whether to continue with a manual checklist or weaker evidence.

## Session Files

Approved sessions can be saved under:

```text
.goal-gate/sessions/<timestamp>-<slug>.json
```

These files are ignored by git so they can hold local run state without polluting the repo.
