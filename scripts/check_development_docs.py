#!/usr/bin/env python3
"""Check local links, root rule budgets, and engineering standard skills; optionally show Git state.

This is a read-only navigation and metadata check, not a Markdown renderer or semantic review.
It does not validate remote URLs, anchors, task completion, authority, or the accuracy of
recorded evidence.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
STANDARD_PACKAGE = "engineering-standard"
STANDARD_SKILL = Path("skills/engineering-handoff/SKILL.md")
PROJECT_SKILL = Path(".agents/skills/engineering-handoff/SKILL.md")
MAX_ROOT_AGENTS_LINES = 120
MAX_SKILL_LINES = 120
ENTRY_POINTS = (
    "AGENTS.md",
    "README.md",
    "docs/index.md",
    "docs/repository-layout.md",
    "docs/designs/current-architecture-baseline.md",
    "docs/designs/architecture-final/contracts.md",
    "docs/designs/architecture-final/gates-and-risks.md",
    "docs/requirements/current-engineering-requirements.md",
    "docs/adr/0003-deerflow-architecture-transition.md",
    "docs/archive/README.md",
    "docs/archive/mastra-20261126/README.md",
    "docs/archive/route-b/designs/whole-product-decision.md",
    "docs/development.md",
    "docs/PLANS.md",
    "docs/configuration.md",
    "docs/engineering-standard.md",
    "docs/engineering-standard-execution.md",
    "docs/requirements/engineering-standard.md",
    "docs/adr/0001-versioned-engineering-standard.md",
    "docs/archive/legacy-runtime/README.md",
    "docs/archive/legacy-runtime/core/README.md",
    "docs/archive/legacy-runtime/p1-walking-skeleton/README.md",
)
LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
REF_LINK = re.compile(r"^\s*\[[^\]\n]+\]:\s*(?:<([^>\n]+)>|([^\s]+))")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
SKILL_NAME = re.compile(r"^[a-z0-9-]+$")


def local_path(root: Path, value: str) -> Path:
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"Path must stay inside the repository: {value}")
    return path


def _visible_entries(directory: Path) -> list[Path]:
    return sorted(
        (item for item in directory.iterdir() if item.name != ".DS_Store"),
        key=lambda item: item.name,
    )


def _has_exact_child(directory: Path, filename: str) -> bool:
    try:
        return any(item.name == filename for item in directory.iterdir())
    except OSError:
        return False


def check_file(root: Path, source: Path) -> list[str]:
    label = source.relative_to(root).as_posix()
    try:
        if not source.resolve().is_relative_to(root):
            return [f"{label}: document leaves checked directory"]
        if not source.is_file():
            return [f"{label}: missing development document"]
        lines = source.read_text(encoding="utf-8").splitlines()
    except (OSError, RuntimeError, UnicodeError) as error:
        return [f"{label}: cannot read document: {error}"]
    errors = []
    active_fence = ""
    for number, line in enumerate(lines, 1):
        fence = FENCE.match(line)
        if fence:
            marker = fence.group(1)
            if not active_fence:
                active_fence = marker
            elif marker[0] == active_fence[0] and len(marker) >= len(active_fence):
                active_fence = ""
            continue
        if active_fence:
            continue
        for match in LINK.finditer(line):
            target = match.group(1) or match.group(2)
            try:
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                path = (source.parent / unquote(parsed.path)).resolve()
                if not path.is_relative_to(root):
                    errors.append(f"{label}:{number}: link leaves checked directory: {target}")
                elif not path.exists():
                    errors.append(f"{label}:{number}: missing local target: {target}")
            except (OSError, RuntimeError, ValueError) as error:
                errors.append(f"{label}:{number}: invalid link {target}: {error}")
    return errors


def _validate_skill_frontmatter(label: str, folder_name: str, lines: list[str]) -> list[str]:
    errors = []
    if len(lines) > MAX_SKILL_LINES:
        errors.append(f"{label}: exceeds {MAX_SKILL_LINES} line budget ({len(lines)} lines)")
    if not lines or lines[0].strip() != "---":
        return [*errors, f"{label}: missing opening YAML frontmatter delimiter '---'"]
    closing_index = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            closing_index = index
            break
    if closing_index is None:
        return [*errors, f"{label}: missing closing YAML frontmatter delimiter '---'"]
    if not any(line.strip() for line in lines[closing_index + 1:]):
        errors.append(f"{label}: skill body after YAML frontmatter must not be empty")

    fields: dict[str, str] = {}
    for offset, raw_line in enumerate(lines[1:closing_index], 2):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw_line[0].isspace() or ":" not in raw_line:
            errors.append(f"{label}:{offset}: expected top-level 'key: value' frontmatter entry")
            continue
        key, _, raw_value = raw_line.partition(":")
        key = key.strip()
        value = raw_value.strip()
        if not key:
            errors.append(f"{label}:{offset}: empty frontmatter key")
            continue
        if key in fields:
            errors.append(f"{label}:{offset}: duplicate frontmatter key '{key}'")
            continue
        if value.startswith(('"', "'")):
            if len(value) < 2 or value[-1] != value[0]:
                errors.append(f"{label}:{offset}: unclosed quote in frontmatter key '{key}'")
                continue
            value = value[1:-1].strip()
        elif value.startswith((">", "|")):
            errors.append(f"{label}:{offset}: block scalar not allowed for frontmatter key '{key}'")
            continue
        fields[key] = value

    name = fields.get("name", "")
    description = fields.get("description", "")
    if not name:
        errors.append(f"{label}: frontmatter requires a non-empty 'name'")
    elif not SKILL_NAME.match(name):
        errors.append(f"{label}: skill name '{name}' must match ^[a-z0-9-]+$")
    elif name != folder_name:
        errors.append(f"{label}: frontmatter name '{name}' does not match directory '{folder_name}'")
    if not description:
        errors.append(f"{label}: frontmatter requires a non-empty 'description'")
    return errors


def _check_skill_links_stay_within_skills_dir(
    skills_root: Path, skill_file: Path, label: str, lines: list[str],
) -> list[str]:
    errors = []
    active_fence = ""
    for number, line in enumerate(lines, 1):
        fence = FENCE.match(line)
        if fence:
            marker = fence.group(1)
            if not active_fence:
                active_fence = marker
            elif marker[0] == active_fence[0] and len(marker) >= len(active_fence):
                active_fence = ""
            continue
        if active_fence:
            continue
        targets = [match.group(1) or match.group(2) for match in LINK.finditer(line)]
        ref_match = REF_LINK.match(line)
        if ref_match:
            targets.append(ref_match.group(1) or ref_match.group(2))
        for target in targets:
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            try:
                resolved = (skill_file.parent / unquote(parsed.path)).resolve()
            except (OSError, RuntimeError, ValueError):
                continue
            if not resolved.is_relative_to(skills_root):
                errors.append(
                    f"{label}:{number}: skill link leaves skills/ directory "
                    f"(breaks .agents/skills resolution): {target}"
                )
    return errors


def check_package_skills(package: Path, skills_root: Path) -> list[str]:
    resolved_package = package.resolve()
    try:
        resolved_skills = skills_root.resolve()
        if not skills_root.is_dir() or not resolved_skills.is_relative_to(resolved_package):
            return ["skills: must be a directory inside the standard package"]
        entries = _visible_entries(skills_root)
    except OSError as error:
        return [f"skills: cannot inspect skills directory: {error}"]
    if not entries:
        return ["skills: expected at least one skill directory"]

    errors = []
    for entry in entries:
        rel_dir = f"skills/{entry.name}"
        if not entry.is_dir() or not entry.resolve().is_relative_to(resolved_package):
            errors.append(f"{rel_dir}: skill entry must be a directory inside the package")
            continue
        skill_file = entry / "SKILL.md"
        label = f"{rel_dir}/SKILL.md"
        if not _has_exact_child(entry, "SKILL.md") or not skill_file.is_file():
            errors.append(f"{label}: missing exact case-sensitive SKILL.md")
            continue
        if not skill_file.resolve().is_relative_to(resolved_package):
            errors.append(f"{label}: document leaves checked directory")
            continue
        try:
            lines = skill_file.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as error:
            errors.append(f"{label}: cannot read skill file: {error}")
            continue
        errors.extend(_validate_skill_frontmatter(label, entry.name, lines))
        errors.extend(_check_skill_links_stay_within_skills_dir(resolved_skills, skill_file, label, lines))
    return errors


def check_package(package: Path) -> tuple[int, list[str]]:
    resolved_package = package.resolve()
    sources = sorted(set(resolved_package.rglob("*.md")) | {resolved_package / "README.md"})
    errors = [error for source in sources for error in check_file(resolved_package, source)]
    skills_root = resolved_package / "skills"
    if skills_root.is_symlink() or skills_root.exists():
        errors.extend(check_package_skills(resolved_package, skills_root))
    return len(sources), errors


def check_skill_entry(root: Path, package: Path) -> list[str]:
    resolved_root = root.resolve()
    resolved_package = package.resolve()
    skills_root = resolved_package / "skills"
    canonical_names: list[str] = []
    if skills_root.is_dir():
        canonical_names = [
            item.name for item in _visible_entries(skills_root)
            if item.is_dir() or item.is_symlink()
        ]
    if not canonical_names:
        canonical_names = [STANDARD_SKILL.parent.name]

    project_skills = resolved_root / ".agents/skills"
    errors = []
    for name in canonical_names:
        canonical = resolved_package / "skills" / name / "SKILL.md"
        project_dir = project_skills / name
        entry = project_dir / "SKILL.md"
        target_label = (
            canonical.relative_to(resolved_root).as_posix()
            if canonical.is_relative_to(resolved_root)
            else str(canonical)
        )
        entry_label = f".agents/skills/{name}/SKILL.md"
        if (
            not canonical.is_file()
            or not project_dir.is_dir()
            or not _has_exact_child(project_dir, "SKILL.md")
            or not entry.is_file()
            or entry.resolve() != canonical.resolve()
        ):
            errors.append(f"{entry_label}: expected the canonical skill at {target_label}")

    if project_skills.is_dir():
        expected = set(canonical_names)
        for item in _visible_entries(project_skills):
            if item.name not in expected:
                errors.append(
                    f".agents/skills/{item.name}: unexpected or unlinked project skill entry"
                )
    return errors


def check_root_agents(root: Path) -> list[str]:
    resolved_root = root.resolve()
    agents_file = resolved_root / "AGENTS.md"
    if agents_file.is_symlink():
        return ["AGENTS.md: root AGENTS.md must be a regular file, not a symlink"]
    if not agents_file.is_file():
        return ["AGENTS.md: missing root AGENTS.md"]
    try:
        lines = agents_file.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as error:
        return [f"AGENTS.md: cannot read document: {error}"]

    errors = []
    if len(lines) > MAX_ROOT_AGENTS_LINES:
        errors.append(
            f"AGENTS.md: exceeds {MAX_ROOT_AGENTS_LINES} line budget ({len(lines)} lines)"
        )
    archive_dir = (resolved_root / "docs/archive").resolve()
    for number, line in enumerate(lines, 1):
        targets = [match.group(1) or match.group(2) for match in LINK.finditer(line)]
        ref_match = REF_LINK.match(line)
        if ref_match:
            targets.append(ref_match.group(1) or ref_match.group(2))
        flagged_line = False
        for target in targets:
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            try:
                resolved = (agents_file.parent / unquote(parsed.path)).resolve()
            except (OSError, RuntimeError, ValueError):
                continue
            if resolved == archive_dir or resolved.is_relative_to(archive_dir):
                errors.append(
                    f"AGENTS.md:{number}: root AGENTS.md must not link to archived docs: {target}"
                )
                flagged_line = True
        normalized = unquote(line).replace("\\", "/").lower()
        if not flagged_line and "docs/archive" in normalized:
            errors.append(
                f"AGENTS.md:{number}: root AGENTS.md must not depend on docs/archive paths"
            )
    return errors


def show_status(root: Path, task: Path | None) -> bool:
    print(f"Repository: {root}")
    for label, args in (
        ("Branch", ["branch", "--show-current"]),
        ("HEAD", ["rev-parse", "HEAD"]),
        ("Worktree", ["status", "--short", "--branch"]),
    ):
        result = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True, check=False,
        )
        if result.returncode:
            print(f"Cannot read Git {label}: {result.stderr.strip()}", file=sys.stderr)
            return False
        value = result.stdout.strip() or ("detached HEAD" if label == "Branch" else "empty")
        print(f"{label}: {value}")
    if task is not None:
        print(f"Task record: {task.relative_to(root).as_posix()}")
        print("Read that record and verify its baseline against this Git state before continuing.")
    print("This command does not fetch remotes, inspect credentials, start services, or mark work complete.")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", action="store_true", help="also print current read-only Git state")
    parser.add_argument("--task", help="repository-relative Markdown task record to locate and check")
    parser.add_argument("--package", type=Path, help="check only a standalone engineering standard directory")
    args = parser.parse_args()
    if args.package is not None:
        if args.status or args.task:
            parser.error("--package cannot be combined with --status or --task")
        count, errors = check_package(args.package.resolve())
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        print(f"Standard package local links and skills passed: {count} documents.")
        return 0

    try:
        package = local_path(ROOT, STANDARD_PACKAGE)
        task = local_path(ROOT, args.task) if args.task else None
        if task is not None and task.suffix.lower() != ".md":
            raise ValueError("--task must name a Markdown record")
        sources = {local_path(ROOT, path) for path in ENTRY_POINTS}
        for folder in ("docs/tasks", "docs/archive/route-b"):
            sources.update(path.resolve() for path in (ROOT / folder).rglob("*.md"))
        if task is not None:
            sources.add(task)
        for source in sources:
            if not source.is_relative_to(ROOT):
                raise ValueError("Task record resolves outside the repository")
    except ValueError as error:
        parser.error(str(error))
    errors = [error for source in sorted(sources) for error in check_file(ROOT, source)]
    package_count, package_errors = check_package(package)
    errors.extend(f"{STANDARD_PACKAGE}/{error}" for error in package_errors)
    errors.extend(check_skill_entry(ROOT, package))
    errors.extend(check_root_agents(ROOT))
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"Development local links and root AGENTS budget passed: {len(sources)} documents. Anchors, remote links and content are not verified.")
    print(f"Standard package local links and skill entries passed: {package_count} documents.")
    if args.status and not show_status(ROOT, task):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
