"""Build an internal-assessment feedback Google Doc by copying the department's
Doc template and inserting content, so fonts, sizes, the logo block and the
per-row rating dropdown all come from the template itself.

Input is a UTF-8 JSON file (kept outside the repo, it holds real names):

    {
      "person": "<Person>", "date": "YYYY-MM-DD",
      "fields": {"candidate": "...", "current_grade": "...", "target_grade": "...",
                 "date": "DD.MM.YYYY", "assessors": "...", "final_grade": "...",
                 "summary": "...", "strengths": "...", "growth": "..."},
      "rows": [{"competency": "...", "rating": "exceeds|meets|below", "comment": "..."}],
      "recommendations": ["...", "..."]
    }

Dry-run by default (validates the JSON, prints what would be done); `--apply`
copies the template into the person's folder under
60_Assessments_And_Interviews/internal_assessments and fills the copy. Refuses
to create a second document for the same session name. The rating dropdown has
exactly three values, so a topic that was not probed is described in `growth`,
not given a fourth rating.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from assessment_workspace_layout import (
    ensure_person_folder,
    find_session_document,
    session_document_name,
)
from pipeline_common import get_services

# The department's feedback template (a Google Doc) and its rating dropdown,
# ids are specific to that template and change only if it is rebuilt.
TEMPLATE_DOC_ID = "1vdsg6NeDmaX6wJOFpwZ91Rbrzi8jxgpcJhuHwfbWPFI"
DROPDOWN_DEFINITION_ID = "kix.740u0ku8jj39"
RATING_OPTIONS = {
    "exceeds": "dropdownItem.4y0fnfedgphg",
    "meets": "dropdownItem.umj4o6ffnmqx",
    "below": "dropdownItem.yrbpfn86a26u",
}
# Comment column gets the room: widths in pt, template total is kept.
COLUMN_WIDTHS_PT = (116.25, 135.0, 262.5)

# JSON field -> placeholder text the template ships with.
PLACEHOLDERS = {
    "candidate": "[Имя Фамилия]",
    "current_grade": "[Например: Middle QA Engineer]",
    "target_grade": "[Intern, Junior / Middle / Senior QA]",
    "date": "[ДД.ММ.ГГГГ]",
    "assessors": "[ФИО экспертов]",
    "final_grade": "[Указать точный грейд, например: Middle+]",
    "summary": "[Краткое резюме по результатам ассессмента, ключевые выводы комиссии]",
    "strengths": "[Опишите области, в которых сотрудник проявил себя лучше всего]",
    "growth": "[Топики, где фактический уровень оказался ниже целевого]",
}


def validate(content: dict) -> None:
    missing = [k for k in PLACEHOLDERS if not content.get("fields", {}).get(k)]
    if missing:
        raise ValueError(f"fields missing: {missing}")
    for key in ("person", "date"):
        if not content.get(key):
            raise ValueError(f"{key} is required")
    if not content.get("rows"):
        raise ValueError("rows is empty")
    for row in content["rows"]:
        if row.get("rating") not in RATING_OPTIONS:
            raise ValueError(f"rating must be one of {sorted(RATING_OPTIONS)}: {row}")
        if not row.get("competency") or not row.get("comment"):
            raise ValueError(f"row needs competency and comment: {row}")
    if not content.get("recommendations"):
        raise ValueError("recommendations is empty")


def build(content: dict) -> str:
    services = get_services()
    docs, drive = services["docs"], services["drive"]
    person, date = content["person"], content["date"]
    if find_session_document(drive, "internal_assessment", person, "assessment_feedback", date):
        raise RuntimeError("A feedback document for this session already exists; edit or trash it first")
    folder = ensure_person_folder(drive, "internal_assessment", person)
    doc_id = drive.files().copy(
        fileId=TEMPLATE_DOC_ID,
        body={"name": session_document_name("assessment_feedback", date, person),
              "parents": [folder["id"]]},
        supportsAllDrives=True, fields="id",
    ).execute()["id"]

    def get() -> dict:
        return docs.documents().get(documentId=doc_id).execute()

    def table_el(doc: dict) -> dict:
        return next(e for e in doc["body"]["content"] if "table" in e)

    def run(requests: list) -> None:
        docs.documents().batchUpdate(documentId=doc_id, body={"requests": requests}).execute()

    run([{"replaceAllText": {"containsText": {"text": PLACEHOLDERS[k], "matchCase": True},
                             "replaceText": content["fields"][k]}} for k in PLACEHOLDERS])

    rows = content["rows"]
    table = table_el(get())
    body_rows = len(table["table"]["tableRows"]) - 1
    last = body_rows
    if len(rows) > body_rows:
        run([{"insertTableRow": {"tableCellLocation": {
            "tableStartLocation": {"index": table["startIndex"]},
            "rowIndex": last, "columnIndex": 0}, "insertBelow": True}}
            for _ in range(len(rows) - body_rows)])
    elif len(rows) < body_rows:
        run([{"deleteTableRow": {"tableCellLocation": {
            "tableStartLocation": {"index": table["startIndex"]},
            "rowIndex": r, "columnIndex": 0}}} for r in range(body_rows, len(rows), -1)])

    table = table_el(get())
    table_rows = table["table"]["tableRows"]
    edits, dropdowns = [], []
    for i, row in enumerate(rows, start=1):
        c0, c1, c2 = table_rows[i]["tableCells"]
        p0, p1, p2 = c0["content"][0], c1["content"][0], c2["content"][0]
        edits.append((p2["startIndex"], [{"insertText": {
            "location": {"index": p2["startIndex"]}, "text": row["comment"]}}]))
        dropdown = next((e["dropdown"] for e in p1["paragraph"]["elements"] if "dropdown" in e), None)
        option = RATING_OPTIONS[row["rating"]]
        if dropdown:
            dropdowns.append({"updateDropdownProperties": {
                "dropdownId": dropdown["dropdownId"],
                "dropdownProperties": {"selectedOptionId": option},
                "fields": "selectedOptionId"}})
        else:
            edits.append((p1["startIndex"], [{"insertDropdown": {
                "location": {"index": p1["startIndex"]},
                "dropdownDefinitionId": DROPDOWN_DEFINITION_ID,
                "selectedOptionId": option}}]))
        reqs = []
        old_end = p0["endIndex"] - 1
        if old_end > p0["startIndex"]:
            reqs.append({"deleteContentRange": {"range": {
                "startIndex": p0["startIndex"], "endIndex": old_end}}})
        reqs.append({"insertText": {"location": {"index": p0["startIndex"]},
                                    "text": row["competency"]}})
        edits.append((p0["startIndex"], reqs))
    # Descending index so earlier edits never shift a later one's position.
    run([r for _, reqs in sorted(edits, key=lambda e: e[0], reverse=True) for r in reqs])
    if dropdowns:
        run(dropdowns)

    table = table_el(get())
    for col, width in enumerate(COLUMN_WIDTHS_PT):
        run([{"updateTableColumnProperties": {
            "tableStartLocation": {"index": table["startIndex"]}, "columnIndices": [col],
            "tableColumnProperties": {"widthType": "FIXED_WIDTH",
                                      "width": {"magnitude": width, "unit": "PT"}},
            "fields": "widthType,width"}}])

    # Recommendations: numbered list in the empty paragraph after its heading.
    body = get()["body"]["content"]
    heading = next(i for i, e in enumerate(body) if "paragraph" in e and "Рекомендации" in "".join(
        x.get("textRun", {}).get("content", "") for x in e["paragraph"]["elements"]))
    start = body[heading + 1]["startIndex"]
    text = "\n".join(content["recommendations"])
    run([{"insertText": {"location": {"index": start}, "text": text}},
         {"updateParagraphStyle": {"range": {"startIndex": start, "endIndex": start + len(text)},
                                   "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                                   "fields": "namedStyleType"}},
         {"createParagraphBullets": {"range": {"startIndex": start, "endIndex": start + len(text)},
                                     "bulletPreset": "NUMBERED_DECIMAL_ALPHA_ROMAN"}}])
    return f"https://docs.google.com/document/d/{doc_id}/edit"


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("content_json", help="Native Windows path to the content JSON")
    parser.add_argument("--apply", action="store_true", help="Create the document (default: dry-run)")
    args = parser.parse_args()
    content = json.loads(Path(args.content_json).read_text(encoding="utf-8"))
    validate(content)
    name = session_document_name("assessment_feedback", content["date"], content["person"])
    if not args.apply:
        print(f"Dry-run OK: would create {name!r} with {len(content['rows'])} rows, "
              f"{len(content['recommendations'])} recommendations")
        return 0
    print(build(content))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
