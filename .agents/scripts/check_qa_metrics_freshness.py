"""Read-only freshness check of every active M2 project's qa_process_metrics Sheet.

QA engineers agreed to update the sprint-per-column metrics table every
2 weeks (each project follows its own sprint schedule). This script answers
"which projects have a stale table?" without opening each Sheet:

- last edit time and editor from Drive (a cheap signal, but formatting or
  migration scripts can also bump it),
- the newest sprint column that actually holds a measured value (the more
  honest signal: a column header added with no numbers does not count),
- a STALE flag when the last edit is older than --max-age-days (default 14).

Projects whose project_metrics 'Статус проекта' is 'Не активен' are skipped.
Never writes to Drive.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path
from typing import Any

from google_api_smoke_test import build_services, ensure_utf8_stdout, load_credentials
from m2_workspace_layout import PRIVATE_FOLDER, SHEET_MIME, find_child_folder, find_document
from refresh_project_registry import INACTIVE_STATUS_VALUE, dashboard_value
from sync_m2_source_docs_to_sheets import ROOT_FOLDER_ID, find_or_create_folder, read_sheet_values

FIXED_COLUMNS = 3  # Метрика, Пояснение, Owner; sprint columns follow


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--credentials", default=".local/google/credentials.json")
    parser.add_argument("--token", default=".local/google/token.json")
    parser.add_argument("--max-age-days", type=int, default=14)
    return parser.parse_args()


def latest_filled_sprint(rows: list[list[str]]) -> tuple[str, int]:
    """Return (header of newest sprint column with a value, count of filled sprint columns)."""
    if not rows:
        return "", 0
    header = rows[0]
    filled = [
        i
        for i in range(FIXED_COLUMNS, len(header))
        if any(len(r) > i and r[i].strip() for r in rows[1:])
    ]
    if not filled:
        return "", 0
    return header[filled[-1]].strip(), len(filled)


def main() -> int:
    ensure_utf8_stdout()
    args = parse_args()
    services = build_services(load_credentials(Path(args.credentials), Path(args.token)))
    drive = services["drive"]
    now = dt.datetime.now(dt.timezone.utc)

    m2_root = find_or_create_folder(drive, ROOT_FOLDER_ID, "20_M2_Project_Management")
    folders = [
        f
        for f in drive.files()
        .list(
            q=f"'{m2_root['id']}' in parents and mimeType = 'application/vnd.google-apps.folder' and trashed = false",
            fields="files(id,name)",
        )
        .execute()
        .get("files", [])
        if not f["name"].startswith("_")
    ]

    results: list[tuple[int, str, str]] = []
    for folder in sorted(folders, key=lambda f: f["name"]):
        project = folder["name"]
        priv = find_child_folder(drive, folder["id"], PRIVATE_FOLDER)
        pm = find_document(drive, (priv or folder)["id"], "project_metrics", "project_metrics", SHEET_MIME)
        if pm and dashboard_value(read_sheet_values(services, pm["id"]), "Статус проекта") == INACTIVE_STATUS_VALUE:
            continue
        sheet = find_document(drive, folder["id"], "qa_process_metrics", "qa_process_metrics", SHEET_MIME)
        if not sheet:
            results.append((10**6, project, "NO TABLE: qa_process_metrics not found"))
            continue
        meta: dict[str, Any] = (
            drive.files()
            .get(fileId=sheet["id"], fields="modifiedTime,lastModifyingUser(displayName)", supportsAllDrives=True)
            .execute()
        )
        modified = dt.datetime.fromisoformat(meta["modifiedTime"].replace("Z", "+00:00"))
        age = (now - modified).days
        editor = meta.get("lastModifyingUser", {}).get("displayName", "?")
        sprint, count = latest_filled_sprint(read_sheet_values(services, sheet["id"]))
        flag = "STALE" if age > args.max_age_days else "ok"
        results.append(
            (
                age,
                project,
                f"{flag:5} edited {age:3}d ago ({modified:%Y-%m-%d}) by {editor}; "
                f"newest filled sprint: {sprint or 'none'} ({count} filled)",
            )
        )

    for _, project, line in sorted(results, key=lambda r: -r[0]):
        print(f"{project:30} {line}")
    stale = sum(1 for age, _, line in results if age > args.max_age_days)
    print(f"\n{stale} of {len(results)} active projects older than {args.max_age_days} days.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
