from pathlib import Path
import re
import tempfile
import unittest

from scripts.check_development_docs import (
    ENTRY_POINTS,
    FENCE,
    MAX_ROOT_AGENTS_LINES,
    MAX_SKILL_LINES,
    PROJECT_SKILL,
    ROOT,
    STANDARD_SKILL,
    check_package,
    check_root_agents,
    check_skill_entry,
)

ATX_HEADING = re.compile(r"^\s*#{1,6}\s+(.+?)\s*#*\s*$")
HTML_ANCHOR = re.compile(r"""<a\s+[^>]*\bid=["']([^"']+)["'][^>]*>""", re.IGNORECASE)


def extract_anchors(document: Path) -> set[str]:
    anchors: set[str] = set()
    active_fence = ""
    for line in document.read_text(encoding="utf-8").splitlines():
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
        heading = ATX_HEADING.match(line)
        if heading:
            raw = heading.group(1).strip()
            anchors.add(raw)
        for match in HTML_ANCHOR.finditer(line):
            anchors.add(match.group(1))
    return anchors


class DevelopmentDocsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.package = self.root / "engineering-standard"
        self.package.mkdir()

    def test_current_documentation_entrypoints_cannot_be_silently_dropped(self):
        required = {"README.md", "AGENTS.md", "docs/index.md", "docs/repository-layout.md",
                    "docs/designs/current-architecture-baseline.md",
                    "docs/designs/architecture-final/contracts.md",
                    "docs/designs/architecture-final/gates-and-risks.md",
                    "docs/requirements/current-engineering-requirements.md",
                    "docs/adr/0003-deerflow-architecture-transition.md",
                    "docs/archive/README.md",
                    "docs/archive/mastra-20261126/README.md",
                    "docs/archive/route-b/designs/whole-product-decision.md"}
        self.assertTrue(required.issubset(set(ENTRY_POINTS)))

    def test_package_can_be_checked_without_project_docs(self):
        (self.package / "README.md").write_text(
            "[template](task.md)\n[upstream](https://example.com/source)\n",
            encoding="utf-8",
        )
        (self.package / "task.md").write_text("# Task\n", encoding="utf-8")
        self.assertEqual(check_package(self.package), (2, []))

    def test_package_detects_missing_and_outside_links(self):
        (self.root / "project.md").write_text("# Project\n", encoding="utf-8")
        (self.package / "README.md").write_text(
            "[missing](missing.md)\n[project](../project.md)\n",
            encoding="utf-8",
        )
        count, errors = check_package(self.package)
        self.assertEqual(count, 1)
        self.assertEqual(len(errors), 2)
        self.assertIn("missing local target: missing.md", errors[0])
        self.assertIn("link leaves checked directory: ../project.md", errors[1])

    def test_package_detects_a_link_through_a_symlink_to_project_data(self):
        (self.root / "project.txt").write_text("Project\n", encoding="utf-8")
        (self.package / "linked.txt").symlink_to("../project.txt")
        (self.package / "README.md").write_text(
            "[project](linked.txt)\n", encoding="utf-8",
        )
        _, errors = check_package(self.package)
        self.assertEqual(len(errors), 1)
        self.assertIn("link leaves checked directory: linked.txt", errors[0])

    def test_skill_entry_must_resolve_to_the_canonical_skill(self):
        canonical = self.package / STANDARD_SKILL
        canonical.parent.mkdir(parents=True)
        canonical.touch()
        entry = self.root / PROJECT_SKILL
        entry.parent.parent.mkdir(parents=True)
        self.assertTrue(check_skill_entry(self.root, self.package))
        entry.parent.symlink_to(canonical.parent, target_is_directory=True)
        self.assertEqual(check_skill_entry(self.root, self.package), [])

        entry.parent.unlink()
        entry.parent.mkdir()
        entry.touch()
        self.assertTrue(check_skill_entry(self.root, self.package))

    def test_repository_canonical_skills_and_root_budget_pass(self):
        package = ROOT / "engineering-standard"
        skill_names = {
            item.name for item in (package / "skills").iterdir() if item.name != ".DS_Store"
        }
        self.assertEqual(
            skill_names,
            {"engineering-handoff", "independent-review", "tech-selection-and-triage"},
        )
        _, package_errors = check_package(package)
        self.assertEqual(package_errors, [])
        self.assertEqual(check_skill_entry(ROOT, package), [])
        self.assertEqual(check_root_agents(ROOT), [])
        root_lines = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        self.assertLessEqual(len(root_lines), 100)

    def test_protected_cross_document_anchors_exist_in_repository(self):
        protected = {
            "README.md": {"当前项目状态"},
            "docs/engineering-standard.md": {
                "最终效果优先与成熟工程能力复用原则",
                "问题解决优先与上游修复复用",
            },
            "docs/development.md": {"现有环境怎么使用", "采用依据与核验版本"},
            "docs/designs/current-architecture-baseline.md": {
                "stage-gate-crosswalk",
                "capability-onboarding",
            },
            "docs/requirements/current-engineering-requirements.md": {"知识库岗位需求如何沿用"},
        }
        for rel_path, expected in protected.items():
            anchors = extract_anchors(ROOT / rel_path)
            for target in expected:
                with self.subTest(path=rel_path, anchor=target):
                    self.assertIn(target, anchors)

    def test_package_validates_skill_frontmatter_case_and_line_budget(self):
        (self.package / "README.md").write_text("# Package\n", encoding="utf-8")
        (self.package / "templates").mkdir()
        (self.package / "templates/review.md").write_text("# Review\n", encoding="utf-8")
        peer_dir = self.package / "skills/peer-skill"
        peer_dir.mkdir(parents=True)
        (peer_dir / "SKILL.md").write_text(
            "---\nname: peer-skill\ndescription: Peer skill.\n---\n# Peer\n",
            encoding="utf-8",
        )
        skill_dir = self.package / "skills/sample-skill"
        skill_dir.mkdir(parents=True)
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(
            '---\nname: "sample-skill"\ndescription: "Concise valid skill."\n---\n'
            "See [peer](../peer-skill/SKILL.md).\n",
            encoding="utf-8",
        )
        self.assertEqual(check_package(self.package)[1], [])

        invalid_payloads = (
            ("# No frontmatter\n", "missing opening YAML frontmatter"),
            ("---\nname: sample-skill\n# unclosed\n", "missing closing YAML frontmatter"),
            ("---\nname: sample-skill\ndescription: ok\n---\n   \n", "body after YAML frontmatter"),
            ('---\nname: ""\ndescription: ok\n---\n# Body\n', "non-empty 'name'"),
            ('---\nname: "sample-skill\ndescription: ok\n---\n# Body\n', "unclosed quote"),
            ("---\nname: sample-skill\ndescription: >-\n---\n# Body\n", "block scalar not allowed"),
            ("---\nname: wrong-name\ndescription: ok\n---\n# Body\n", "does not match directory"),
            (
                "---\nname: sample-skill\ndescription: ok\n---\n"
                "Escaping [review](../../templates/review.md).\n",
                "skill link leaves skills/ directory",
            ),
            (
                "---\nname: sample-skill\ndescription: ok\n---\n"
                + "# line\n" * MAX_SKILL_LINES,
                f"exceeds {MAX_SKILL_LINES} line budget",
            ),
        )
        for content, expected_error in invalid_payloads:
            with self.subTest(expected=expected_error):
                skill_file.write_text(content, encoding="utf-8")
                _, errors = check_package(self.package)
                self.assertTrue(
                    any(expected_error in err for err in errors),
                    msg=f"Expected '{expected_error}' in {errors}",
                )

        skill_file.unlink()
        (skill_dir / "skill.md").write_text(
            "---\nname: sample-skill\ndescription: wrong case\n---\n# Body\n",
            encoding="utf-8",
        )
        _, case_errors = check_package(self.package)
        self.assertTrue(any("missing exact case-sensitive SKILL.md" in e for e in case_errors))

    def test_skill_entry_checks_multiple_skills_and_rejects_extra_or_broken_links(self):
        project_skills = self.root / ".agents/skills"
        project_skills.mkdir(parents=True)
        for name in ("engineering-handoff", "independent-review"):
            canonical = self.package / "skills" / name / "SKILL.md"
            canonical.parent.mkdir(parents=True)
            canonical.write_text(f"---\nname: {name}\ndescription: ok\n---\n# Body\n", encoding="utf-8")
            (project_skills / name).symlink_to(canonical.parent, target_is_directory=True)
        (project_skills / ".DS_Store").write_text("ignored", encoding="utf-8")
        self.assertEqual(check_skill_entry(self.root, self.package), [])

        (project_skills / "dangling-skill").symlink_to(self.package / "skills/missing")
        errors = check_skill_entry(self.root, self.package)
        self.assertEqual(len(errors), 1)
        self.assertIn("unexpected or unlinked project skill entry", errors[0])

    def test_root_agents_enforces_line_budget_and_blocks_archive_references(self):
        (self.root / "docs/archive/engineering-v1").mkdir(parents=True)
        (self.root / "docs/archive/engineering-v1/AGENTS.md").write_text("# Old\n", encoding="utf-8")
        (self.root / "docs/designs").mkdir(parents=True)
        agents = self.root / "AGENTS.md"
        agents.write_text("# Clean Root AGENTS\n- Run `make check`.\n", encoding="utf-8")
        self.assertEqual(check_root_agents(self.root), [])

        bad_cases = (
            (
                "# Over budget\n" + "- Rule\n" * MAX_ROOT_AGENTS_LINES,
                f"exceeds {MAX_ROOT_AGENTS_LINES} line budget",
            ),
            (
                "Read [old](docs/archive/engineering-v1/AGENTS.md) first.\n",
                "must not link to archived docs",
            ),
            (
                "Read [old](docs/designs/../archive/engineering-v1/AGENTS.md).\n",
                "must not link to archived docs",
            ),
            (
                "[old]: docs/archive/engineering-v1/AGENTS.md\n",
                "must not link to archived docs",
            ),
            (
                "Pre-read `docs/archive/engineering-v1/AGENTS.md` before coding.\n",
                "must not depend on docs/archive paths",
            ),
        )
        for content, expected_error in bad_cases:
            with self.subTest(expected=expected_error):
                agents.write_text(content, encoding="utf-8")
                errors = check_root_agents(self.root)
                self.assertTrue(
                    any(expected_error in err for err in errors),
                    msg=f"Expected '{expected_error}' in {errors}",
                )

        agents.unlink()
        agents.symlink_to(self.root / "docs/archive/engineering-v1/AGENTS.md")
        self.assertTrue(
            any("not a symlink" in err for err in check_root_agents(self.root))
        )


if __name__ == "__main__":
    unittest.main()
