# Goal Gate Plugin

Goal Gate is an opt-in Codex plugin that turns a loose task request into an explicit goal packet before implementation.

## What It Does

Goal Gate helps Codex:

1. inspect the repo for measurable signals,
2. infer the task kind,
3. ask only the missing questions,
4. draft a verification-first goal packet,
5. wait for explicit approval before coding.

## Invocation

Portable invocation:

```text
$goalgate <task>
```

Surface-specific note:

- Codex CLI: use `$goalgate` or `/skills`.
- Codex app: enabled skills may also appear in the slash menu as `/goalgate`.

You can also open `/skills`, choose `Goal Gate`, and let Codex insert `$goalgate` into the prompt.

## Goal Packet

Goal Gate drafts four sections:

- Goal
- Success Criteria
- Verification Plan
- Warnings

## Warning Mode

If no reliable automated verifier is discovered, Goal Gate does not hard block. It warns clearly and asks whether to continue with a manual checklist or weaker evidence.

## Session Files

Approved sessions can be saved under:

```text
.goal-gate/sessions/<timestamp>-<slug>.json
```
