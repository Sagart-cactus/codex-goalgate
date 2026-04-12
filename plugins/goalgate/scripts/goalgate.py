from __future__ import annotations

import argparse
import json
from pathlib import Path

from goalgate_core import build_discovery_report, draft_session, write_session


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Goal Gate helper utilities")
    subparsers = parser.add_subparsers(dest="command", required=True)

    discover = subparsers.add_parser("discover", help="Inspect a repo and draft verifier candidates")
    discover.add_argument("--workspace", default=".", help="Workspace root to inspect")
    discover.add_argument("--prompt", required=True, help="Task prompt to analyze")

    draft = subparsers.add_parser("draft", help="Draft or save a Goal Gate session file")
    draft.add_argument("--workspace", default=".", help="Workspace root to inspect")
    draft.add_argument("--prompt", required=True, help="Task prompt to analyze")
    draft.add_argument("--goal", help="Approved goal text")
    draft.add_argument("--criterion", action="append", default=[], help="Repeatable success criterion")
    draft.add_argument("--constraint", action="append", default=[], help="Repeatable constraint")
    draft.add_argument("--non-goal", action="append", default=[], dest="non_goals", help="Repeatable non-goal")
    draft.add_argument("--approved", action="store_true", help="Mark the saved session as approved")
    draft.add_argument("--output", help="Optional output file path for the session JSON")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "discover":
        report = build_discovery_report(args.workspace, args.prompt)
        print(json.dumps(report, indent=2))
        return 0

    if args.command == "draft":
        session = draft_session(
            workspace_root=args.workspace,
            prompt=args.prompt,
            goal=args.goal,
            criteria=args.criterion,
            constraints=args.constraint,
            non_goals=args.non_goals,
            approved=args.approved,
        )
        if args.output:
            written = write_session(session, Path(args.output))
            payload = {"output": str(written), "session": session}
            print(json.dumps(payload, indent=2))
            return 0
        print(json.dumps(session, indent=2))
        return 0

    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
