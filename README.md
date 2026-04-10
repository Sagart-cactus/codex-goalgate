# Goal Gate

Goal Gate is a repo-local Codex plugin for verifier-first task intake.

It gives the agent an explicit pre-work flow:

1. define the end goal,
2. discover how success can be measured in the repo,
3. ask for missing criteria,
4. draft a verification plan,
5. wait for approval before implementation.

The plugin is opt-in. It does not block normal Codex usage.

## Use

Install the repo-local plugin, then invoke:

```text
/goalgate:run fix the dashboard filter bug
```

Goal Gate will inspect the repo, propose measurable checks, ask targeted follow-up questions, warn when no reliable verifier exists, and wait for a clear go-ahead before work starts.

## Local Verification

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```
