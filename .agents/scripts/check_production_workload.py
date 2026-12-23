"""Compare an M2's people in the production-workload tool with the old
planned-load Google Sheet, and flag missing time tracking.

Input is the tool's own table response(s), saved from the browser by the
`m2-production-workload` skill (one JSON file per page). The script never
calls the tool and never writes anywhere; the Sheet is read only.

For each person whose M2 in the tool matches `--m2` (plus anyone named with
`--include`), and each requested month, it prints paid/worked in the tool,
paid/worked in the Sheet when `--sheet-id` is given, and tracked hours:
- DIFF       tool and Sheet disagree (a question, not a verdict: tracked hours
             usually show which side is stale);
- UNTRACKED  the month's planned project hours exceed tracked hours (only for
             the current or a past month).

Names are matched on the exact set of name parts. A surname-only match is
never used: it once paired two different people with the same surname.

Usage:
  check_production_workload.py --tool-json p1.json p2.json --m2 <Surname> --months 202612
  check_production_workload.py --tool-json p1.json p2.json --m2 <Surname> \
      --months 202612 202701 --sheet-id <id> --include "<Surname> <Name>"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def name_key(name: str) -> frozenset[str]:
    return frozenset(name.lower().replace("ё", "е").split())


def number(cell) -> float:
    text = str(cell).replace(",", ".").strip()
    try:
        return float(text)
    except ValueError:
        return 0.0


def load_people(paths: list[str]) -> dict[int, dict]:
    people: dict[int, dict] = {}
    for path in paths:
        page = json.loads(Path(path).read_text(encoding="utf-8"))
        people.update({p["id"]: p for p in page["content"]})
        if page.get("totalPages", 1) > len(paths):
            print(f"WARNING: response has {page['totalPages']} pages, {len(paths)} file(s) given")
    return people


def month_hours(person: dict, month: int) -> dict | None:
    for period in person["periods"]:
        if period["reportPeriod"]["id"] == month:
            total = period["allProjects"]
            budgets = [(p["project"]["name"], b) for p in period["projects"] for b in p.get("hoursByBudget") or []]
            planned = sum((b.get("workedHours") or {}).get("value") or 0 for _, b in budgets)
            return {
                "paid": total["totalPaidHours"] or 0, "worked": total["totalWorkedHours"] or 0,
                "planned": planned, "tracked": sum(b.get("trackedHours") or 0 for _, b in budgets),
                "norm": period["monthHoursNorm"],
            }
    return None


def sheet_rows(sheets, sheet_id: str, year: int) -> tuple[list[str], dict[frozenset[str], list[list]]]:
    values = sheets.spreadsheets().values().get(
        spreadsheetId=sheet_id, range=f"'Workload {year}'!A1:BA2000").execute().get("values", [])
    header = next(row for row in values if "PaidJan" in row)
    rows: dict[frozenset[str], list[list]] = {}
    for row in values:
        if len(row) > 1 and row[0].strip() and row is not header:
            rows.setdefault(name_key(row[0]), []).append(row)
    return header, rows


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tool-json", nargs="+", required=True)
    parser.add_argument("--m2", required=True, help="M2 surname as the tool shows it (Russian).")
    parser.add_argument("--include", nargs="*", default=[], help="Extra people by full name.")
    parser.add_argument("--months", nargs="+", type=int, required=True, help="YYYYMM ...")
    parser.add_argument("--sheet-id")
    args = parser.parse_args()

    extra = {name_key(n) for n in args.include}
    people = []
    for person in load_people(args.tool_json).values():
        full = f"{person['lastNameRu']} {person['firstNameRu']}"
        manager = (person.get("employeeM2Manager") or {}).get("lastNameRu") or ""
        if name_key(manager) == name_key(args.m2) or name_key(full) in extra:
            people.append((full, person))
    for wanted in extra - {name_key(full) for full, _ in people}:
        print(f"NOT VISIBLE in the tool response: {' '.join(sorted(wanted))}")
    if not people:
        print("No matching people")
        return 1

    tabs = {}
    if args.sheet_id:
        from pipeline_common import get_services
        services = get_services()
        for year in {m // 100 for m in args.months}:
            tabs[year] = sheet_rows(services["sheets"], args.sheet_id, year)

    this_month = int(dt.date.today().strftime("%Y%m"))
    for full, person in sorted(people, key=lambda item: item[0]):
        for month in args.months:
            hours = month_hours(person, month)
            if hours is None:
                print(f"{full} | {month} | no such month in the response")
                continue
            flags, sheet_text = [], ""
            if tabs:
                header, rows = tabs[month // 100]
                col = header.index(f"Paid{MONTHS[month % 100 - 1]}")
                matches = rows.get(name_key(full), [])
                if not matches:
                    sheet_text = " | sheet: no row"
                for row in matches:
                    padded = row + [""] * (col + 2 - len(row))
                    sheet_text += f" | sheet {padded[col] or '-'}/{padded[col + 1] or '-'}"
                    if (number(padded[col]), number(padded[col + 1])) != (hours["paid"], hours["worked"]):
                        flags.append("DIFF")
            if month <= this_month and hours["tracked"] < hours["planned"]:
                flags.append(f"UNTRACKED {hours['planned'] - hours['tracked']:g}h")
            print(f"{full} | {month} | tool {hours['paid']:g}/{hours['worked']:g}{sheet_text}"
                  f" | tracked {hours['tracked']:g} | norm {hours['norm']:g} | {', '.join(flags) or 'ok'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
