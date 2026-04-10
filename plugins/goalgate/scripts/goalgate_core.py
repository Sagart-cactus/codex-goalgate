from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


TASK_KEYWORDS = {
    "website": ["ui", "ux", "page", "screen", "layout", "button", "css", "frontend", "responsive"],
    "bugfix": ["bug", "fix", "error", "failing", "broken", "crash", "issue", "regression", "npe"],
    "refactor": ["refactor", "cleanup", "restructure", "rename", "extract", "modularize"],
    "research": ["research", "investigate", "document", "writeup", "report", "compare"],
    "data": ["data", "dataset", "schema", "migration", "etl", "warehouse", "query"],
    "ops": ["deploy", "infra", "incident", "alert", "monitor", "slo", "latency", "rollback"],
}

SCRIPT_VERIFIER_NAMES = {
    "lint": ("command", "fast", "high"),
    "typecheck": ("command", "fast", "high"),
    "check": ("command", "fast", "medium"),
    "build": ("command", "targeted", "medium"),
    "test": ("command", "targeted", "high"),
    "test:unit": ("command", "targeted", "high"),
    "test:integration": ("command", "full", "high"),
    "test:e2e": ("browser", "full", "high"),
    "e2e": ("browser", "full", "high"),
    "playwright": ("browser", "full", "high"),
    "bench": ("benchmark", "full", "medium"),
    "perf": ("benchmark", "full", "medium"),
}


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "task"


def detect_task_kind(prompt: str) -> str:
    prompt_lower = prompt.lower()
    best_kind = "other"
    best_score = 0
    for kind, keywords in TASK_KEYWORDS.items():
        score = sum(1 for keyword in keywords if keyword in prompt_lower)
        if score > best_score:
            best_kind = kind
            best_score = score
    return best_kind


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None


def _make_signal(kind: str, path: str, detail: str) -> dict[str, str]:
    return {"kind": kind, "path": path, "detail": detail}


def _parse_make_targets(path: Path) -> list[str]:
    targets: list[str] = []
    if not path.exists():
        return targets
    for line in path.read_text().splitlines():
        match = re.match(r"^([A-Za-z0-9_.-]+):(?:\s|$)", line)
        if not match:
            continue
        target = match.group(1)
        if target.startswith("."):
            continue
        targets.append(target)
    return targets


def discover_workspace(workspace_root: str | Path) -> dict[str, Any]:
    root = Path(workspace_root).resolve()
    signals: list[dict[str, str]] = []
    ecosystems: set[str] = set()
    package_scripts: dict[str, str] = {}
    make_targets: list[str] = []
    workflow_files = sorted(str(path.relative_to(root)) for path in root.glob(".github/workflows/*.y*ml"))

    package_json = root / "package.json"
    package_data = _read_json(package_json)
    if package_data is not None:
        ecosystems.add("node")
        signals.append(_make_signal("package-file", "package.json", "Node workspace detected"))
        scripts = package_data.get("scripts", {})
        if isinstance(scripts, dict):
            package_scripts = {str(name): str(command) for name, command in scripts.items()}
        dependencies = {}
        for key in ("dependencies", "devDependencies"):
            dep_values = package_data.get(key, {})
            if isinstance(dep_values, dict):
                dependencies.update({str(name): str(version) for name, version in dep_values.items()})
        if "@playwright/test" in dependencies:
            signals.append(_make_signal("tool", "package.json", "Playwright dependency detected"))

    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        ecosystems.add("python")
        signals.append(_make_signal("package-file", "pyproject.toml", "Python workspace detected"))
    if (root / "requirements.txt").exists():
        ecosystems.add("python")
        signals.append(_make_signal("package-file", "requirements.txt", "Python requirements detected"))
    if (root / "Cargo.toml").exists():
        ecosystems.add("rust")
        signals.append(_make_signal("package-file", "Cargo.toml", "Rust workspace detected"))
    if (root / "go.mod").exists():
        ecosystems.add("go")
        signals.append(_make_signal("package-file", "go.mod", "Go workspace detected"))

    for tests_path in ("tests", "test", "__tests__", "spec", "e2e"):
        path = root / tests_path
        if path.exists():
            signals.append(_make_signal("test-dir", tests_path, "Test directory detected"))

    for filename in ("pytest.ini", "tox.ini", "playwright.config.ts", "playwright.config.js", "playwright.config.mjs", "cypress.config.ts", "cypress.config.js"):
        path = root / filename
        if path.exists():
            signals.append(_make_signal("tool-config", filename, "Tool configuration detected"))

    makefile = root / "Makefile"
    if makefile.exists():
        make_targets = _parse_make_targets(makefile)
        signals.append(_make_signal("build-file", "Makefile", "Make targets detected"))

    for workflow in workflow_files:
        signals.append(_make_signal("ci", workflow, "GitHub Actions workflow detected"))

    return {
        "workspace_root": str(root),
        "ecosystems": sorted(ecosystems),
        "signals": signals,
        "package_scripts": package_scripts,
        "make_targets": make_targets,
        "workflow_files": workflow_files,
    }


def _command_for_script(name: str, command: str) -> str:
    return f"npm run {name}" if command else name


def build_verifier_candidates(discovery: dict[str, Any]) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    def add_candidate(name: str, verifier_type: str, stage: str, confidence: str, command: str, source: str, rationale: str) -> None:
        key = (name, verifier_type)
        if key in seen:
            return
        seen.add(key)
        candidates.append(
            {
                "name": name,
                "type": verifier_type,
                "stage": stage,
                "confidence": confidence,
                "command": command,
                "source": source,
                "rationale": rationale,
            }
        )

    for name, command in discovery.get("package_scripts", {}).items():
        verifier_meta = SCRIPT_VERIFIER_NAMES.get(name)
        if verifier_meta is None:
            if "test" in name:
                verifier_meta = ("command", "targeted", "high")
            elif "lint" in name or "check" in name:
                verifier_meta = ("command", "fast", "medium")
            elif "e2e" in name or "playwright" in command:
                verifier_meta = ("browser", "full", "high")
        if verifier_meta is None:
            continue
        verifier_type, stage, confidence = verifier_meta
        add_candidate(
            name=name,
            verifier_type=verifier_type,
            stage=stage,
            confidence=confidence,
            command=_command_for_script(name, command),
            source="package.json",
            rationale=f"Derived from package.json script `{name}`.",
        )

    for target in discovery.get("make_targets", []):
        if target not in {"test", "lint", "check", "e2e", "bench"}:
            continue
        verifier_type, stage, confidence = SCRIPT_VERIFIER_NAMES.get(target, ("command", "targeted", "medium"))
        add_candidate(
            name=target,
            verifier_type=verifier_type,
            stage=stage,
            confidence=confidence,
            command=f"make {target}",
            source="Makefile",
            rationale=f"Derived from Makefile target `{target}`.",
        )

    signal_paths = {signal["path"] for signal in discovery.get("signals", [])}
    if any(path in signal_paths for path in {"tests", "test", "__tests__", "spec"}) and not any(candidate["name"] == "python-unittest" for candidate in candidates):
        add_candidate(
            name="python-unittest",
            verifier_type="command",
            stage="targeted",
            confidence="medium",
            command="python3 -m unittest discover",
            source="workspace",
            rationale="Derived from Python-style test directories.",
        )

    if any(path.startswith("playwright.config.") for path in signal_paths) and not any(candidate["type"] == "browser" for candidate in candidates):
        add_candidate(
            name="playwright",
            verifier_type="browser",
            stage="full",
            confidence="medium",
            command="npx playwright test",
            source="workspace",
            rationale="Derived from Playwright configuration files.",
        )

    if not candidates:
        add_candidate(
            name="manual-checklist",
            verifier_type="manual",
            stage="manual",
            confidence="low",
            command="manual review",
            source="goalgate",
            rationale="No reliable automated verifier was discovered in the repo.",
        )

    return candidates


def compute_verification_strength(candidates: list[dict[str, Any]]) -> str:
    if any(candidate["confidence"] == "high" and candidate["type"] in {"command", "browser", "benchmark"} for candidate in candidates):
        return "strong"
    if any(candidate["type"] in {"command", "browser", "benchmark"} for candidate in candidates):
        return "moderate"
    return "warning_only"


def build_questions(task_kind: str, candidates: list[dict[str, Any]]) -> list[str]:
    questions = ["What exact end state should be true when this task is done?"]

    concrete_candidates = [candidate["name"] for candidate in candidates if candidate["type"] != "manual"][:3]
    if concrete_candidates:
        questions.append(
            "Which of these checks should Goal Gate treat as the success gate: "
            + ", ".join(concrete_candidates)
            + "?"
        )
    else:
        questions.append("No reliable automated verifier was found. What evidence is acceptable if we proceed with a warning?")

    if task_kind == "bugfix":
        questions.append("How should Goal Gate reproduce the bug or confirm the regression is gone?")
    elif task_kind == "refactor":
        questions.append("What must not change while refactoring: behavior, API, performance, or all three?")
    elif task_kind == "website":
        questions.append("Which viewport, interaction, or visual checks matter most for this task?")
    elif task_kind == "research":
        questions.append("What source quality or review bar should Goal Gate use for acceptance?")
    elif task_kind == "data":
        questions.append("Which invariants, counts, or schema checks must hold when the task is done?")
    elif task_kind == "ops":
        questions.append("Which operational metrics or blast-radius constraints define success?")

    questions.append("What constraints or non-goals should Goal Gate protect while the work is in flight?")
    return questions


def build_discovery_report(workspace_root: str | Path, prompt: str) -> dict[str, Any]:
    task_kind = detect_task_kind(prompt)
    discovery = discover_workspace(workspace_root)
    candidates = build_verifier_candidates(discovery)
    strength = compute_verification_strength(candidates)
    warnings: list[str] = []
    if strength == "warning_only":
        warnings.append(
            "Warning: no reliable automated verifier was found in this repo for this task. "
            "Goal Gate can proceed only with the agreed checklist or manual review."
        )
    elif strength == "moderate":
        warnings.append("Only partial automated verification was discovered. Consider adding a stronger success signal.")

    return {
        "prompt": prompt,
        "task_kind": task_kind,
        "discovery": discovery,
        "verifier_candidates": candidates,
        "verification_strength": strength,
        "questions": build_questions(task_kind, candidates),
        "warnings": warnings,
    }


def draft_session(
    workspace_root: str | Path,
    prompt: str,
    goal: str | None = None,
    criteria: list[str] | None = None,
    constraints: list[str] | None = None,
    non_goals: list[str] | None = None,
    approved: bool = False,
) -> dict[str, Any]:
    report = build_discovery_report(workspace_root, prompt)
    criteria = criteria or []
    constraints = constraints or []
    non_goals = non_goals or []
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    return {
        "version": 1,
        "session_id": f"{timestamp}-{slugify(prompt)[:48]}",
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "prompt": prompt,
        "task": {
            "kind": report["task_kind"],
            "goal": goal or prompt.strip(),
            "success_criteria": criteria,
            "constraints": constraints,
            "non_goals": non_goals,
        },
        "verification": {
            "strength": report["verification_strength"],
            "verifiers": report["verifier_candidates"],
            "warnings": report["warnings"],
            "fallback_mode": "manual_checklist" if report["verification_strength"] == "warning_only" else None,
        },
        "questions": report["questions"],
        "approval": {
            "required": True,
            "status": "approved" if approved else "pending",
        },
        "workspace": {
            "root": report["discovery"]["workspace_root"],
            "ecosystems": report["discovery"]["ecosystems"],
            "signals": report["discovery"]["signals"],
        },
    }


def write_session(session: dict[str, Any], output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(session, indent=2) + "\n")
    return output
