from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock


AGENTS_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = AGENTS_ROOT / "scripts"
M2_1TO1_CONTRACT = (
    AGENTS_ROOT / "skills" / "m2-people-1to1-file" / "references" / "file-contract.md"
)
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import m2_workspace_layout as layout
import migrate_m2_visibility_layout as migration


class TestM2WorkspaceLayout(unittest.TestCase):
    def test_project_private_paths(self) -> None:
        for role in (
            "project_metrics",
            "project_risk",
            "process_checklist",
            "evidence_log",
            "action_items",
        ):
            self.assertEqual(("private",), layout.canonical_folder_parts(role))

    def test_team_shared_path(self) -> None:
        for role in ("qa_process_metrics", "project_development_plan"):
            self.assertEqual(("team_shared",), layout.canonical_folder_parts(role))

    def test_person_visibility_paths(self) -> None:
        self.assertEqual(
            ("people", "Person A", "shared"),
            layout.canonical_folder_parts("individual_development_plan", "Person A"),
        )
        self.assertEqual(
            ("private", "people", "Person A"),
            layout.canonical_folder_parts("individual_metrics", "Person A"),
        )
        self.assertEqual(
            ("private", "people", "Person A"),
            layout.canonical_folder_parts("individual_risk", "Person A"),
        )
        self.assertEqual(
            ("private", "people", "Person A"),
            layout.canonical_folder_parts("m2_people_1to1_file", "Person A"),
        )

    def test_person_role_requires_scope(self) -> None:
        with self.assertRaises(ValueError):
            layout.canonical_folder_parts("individual_metrics")

    def test_document_candidates_prefer_canonical_and_deduplicate(self) -> None:
        canonical = {"id": "canonical"}
        legacy = {"id": "legacy"}
        with mock.patch.object(
            layout, "find_folder_path", side_effect=[canonical, legacy]
        ):
            result = layout.document_folder_candidates(
                object(), "project", "individual_development_plan", "Person A"
            )
        self.assertEqual([canonical, legacy], result)

    def test_individual_metrics_falls_back_to_old_shared_folder(self) -> None:
        private = {"id": "private-person"}
        shared = {"id": "old-shared"}
        with mock.patch.object(
            layout, "find_folder_path", side_effect=[private, None, shared]
        ):
            result = layout.document_folder_candidates(
                object(), "project", "individual_metrics", "Person A"
            )
        self.assertEqual([private, shared], result)

    def test_development_plan_candidates_prefer_team_shared_then_private(self) -> None:
        team_shared = {"id": "team_shared"}
        private = {"id": "private"}
        root = {"id": "project", "name": ""}
        with mock.patch.object(
            layout, "find_folder_path", side_effect=[team_shared, private]
        ):
            result = layout.document_folder_candidates(
                object(), "project", "project_development_plan"
            )
        self.assertEqual([team_shared, root, private], result)
        with mock.patch.object(layout, "find_folder_path", side_effect=[private]):
            other = layout.document_folder_candidates(
                object(), "project", "project_risk"
            )
        self.assertEqual([private, root], other)

    def test_project_people_union_public_and_private(self) -> None:
        public = {"id": "public"}
        private = {"id": "private"}
        children = {
            "public": [
                {"name": "Person A", "mimeType": layout.FOLDER_MIME},
            ],
            "private": [
                {"name": "person a", "mimeType": layout.FOLDER_MIME},
                {"name": "Person B", "mimeType": layout.FOLDER_MIME},
            ],
        }
        with mock.patch.object(
            layout, "find_folder_path", side_effect=[public, private]
        ), mock.patch.object(
            layout, "list_children", side_effect=lambda _drive, folder_id: children[folder_id]
        ):
            people = layout.list_project_people(object(), "project")
        self.assertEqual(["Person A", "Person B"], people)

    def test_person_artifact_classification(self) -> None:
        self.assertEqual(
            "individual_metrics",
            migration.person_item_role(
                {"name": "individual_metrics", "mimeType": layout.SHEET_MIME},
                "Person A",
            ),
        )
        self.assertEqual(
            "m2_people_1to1_file",
            migration.person_item_role(
                {"name": "Person A 1to1", "mimeType": layout.SHEET_MIME},
                "Person A",
            ),
        )

    def test_unknown_person_artifact_is_not_moved(self) -> None:
        self.assertIsNone(
            migration.person_item_role(
                {"name": "unclassified", "mimeType": layout.DOC_MIME},
                "Person A",
            )
        )

    def test_folder_roles_move_under_private_parent(self) -> None:
        project = {"id": "project-id", "name": "Project A"}
        item = {
            "id": "folder-id",
            "name": "m2_input",
            "mimeType": layout.FOLDER_MIME,
        }
        with mock.patch.object(migration, "list_children", return_value=[item]):
            moves, ambiguous = migration.plan_project(object(), project)
        self.assertFalse(ambiguous)
        self.assertEqual(("private",), moves[0].target_parts)

    def test_predecessor_artifacts_are_archived(self) -> None:
        project = {"id": "project-id", "name": "Project A"}
        items = [
            {
                "id": "old-project",
                "name": "project_metrics_predecessor_2026-01-02",
                "mimeType": layout.SHEET_MIME,
            },
        ]
        with mock.patch.object(migration, "list_children", return_value=items):
            moves, ambiguous = migration.plan_project(object(), project)
        self.assertFalse(ambiguous)
        self.assertEqual("archive", moves[0].destination)
        self.assertEqual(("private",), moves[0].target_parts)

    def test_project_context_is_private(self) -> None:
        project = {"id": "project-id", "name": "Project A"}
        items = [
            {
                "id": "context",
                "name": "_PROJECT_CONTEXT.md",
                "mimeType": "text/markdown",
            },
        ]
        with mock.patch.object(migration, "list_children", return_value=items):
            moves, ambiguous = migration.plan_project(object(), project)
        self.assertFalse(ambiguous)
        self.assertEqual("live", moves[0].destination)
        self.assertEqual(("private",), moves[0].target_parts)


class TestM2People1to1Contract(unittest.TestCase):
    """The written contract must name the same private path the layout module builds.

    Deliberately literal substring checks, not a Markdown-to-path parser: the point
    is to catch the contract drifting back to the pre-migration non-private folder.
    """

    CANONICAL = r"20_M2_Project_Management\<Project>\private\people\<Person Name>"
    OBSOLETE = r"20_M2_Project_Management\<Project>\people\<Person Name>"

    def setUp(self) -> None:
        self.contract = M2_1TO1_CONTRACT.read_text(encoding="utf-8")

    def test_canonical_private_target_is_documented(self) -> None:
        self.assertIn(rf"{self.CANONICAL}\<Person Name> 1to1", self.contract)

    def test_csv_fallback_uses_canonical_private_folder(self) -> None:
        self.assertIn(rf"{self.CANONICAL}\<Person Name> 1to1.csv", self.contract)

    def test_obsolete_non_private_target_is_absent(self) -> None:
        self.assertNotIn(self.OBSOLETE, self.contract)


if __name__ == "__main__":
    unittest.main()
