---
name: m2-production-workload
description: Work with the company's production-workload planner ("Production Workload" / «Пром. загрузка», the web table that replaced the planned-load Google Sheet) as QA M2 - check each engineer's planned paid/worked hours per project and month, find mismatches against the old Sheet or against tracked time, see who has not logged their hours before a timesheet closing, and enter planned load, planned projects or planned absences after approval. Use when the user asks to fill, transfer, verify or update «промка» / «пром. загрузка» / planned hours, to prepare for a time-collection deadline, or to do it for a colleague. Not for weekly statuses, risks or project setup (m2-project-tool) and not for QA metrics documents.
---

# M2 Production Workload

A web table of every engineer's planned and actual hours per project and
month. It replaced the hand-filled planned-load Google Sheet. Assignments
come from the CRM, tracked hours from time tracking, and absences from the
HR system, so most rows are already right: **the job is mainly to compare
and correct, not to retype.**

It is a different app from the one `m2-project-tool` covers, although both
get called "project tool". The URL identifies the employer, so it is never
written here: take it from the user, agent memory, or the `Tools` section of
`50_QA_Department_Standards/qa_department_standards` (Drive).

## Facts That Shape Every Run

- **An edit is outward-facing.** Resource managers and Sales see the same
  numbers at once in their own planning views. The user approves the exact
  cells (person, project, month, old -> new) before anything is saved.
- **Visibility follows the HR system.** A manager sees the people for whom
  they are recorded as M1/M2/M3 there, plus themselves. Someone missing from
  the table is fixed by correcting that field in the HR system, not here.
- **One M2 per person.** An engineer shared by several M2s shows only under
  the recorded one; the others ask that M2 to edit.
- **Paid** = project hours the client pays for. **Worked** = paid plus idle,
  overtime, sick days, vacation and vacation compensation; hours charged to
  an investment fund and unpaid leave are excluded (the old Sheet's legend).
- **An absence does not reduce project hours by itself.** The tool cannot
  know which project to take them from. After any new vacation, lower the
  project hours by hand.
- **Closed months are read-only** (grey) and show tracked hours. Only
  blue numbers can be edited.
- **Red** = under 50% paid in that month.

## Required Start

1. Read `references/tool-reference.md` (controls, dialogs, data shape, how
   to save the table for the checker).
2. Open the tool in the Playwright MCP browser. On a sign-in page, stop and
   ask the user to log in there; never type or read credentials.
3. Settle whose people, which months, and the deadline. A deadline usually
   comes from the resource manager's chat; read it from the link.

## Workflow A - Check (read-only)

1. Set the period in Filters, apply, and save every page of the table
   response (reference, "Saving The Table").
2. Run `.agents/scripts/check_production_workload.py` with `--m2` and the
   months, and `--sheet-id` while the old Sheet is still the comparison
   source. Add the user themself with `--include`: their own row sits under
   their own M2.
3. Read each flag:
   - `DIFF` where tool worked/paid equals tracked hours: the Sheet is
     probably stale. Say so, but let the user decide.
   - `DIFF` where tracked hours support the Sheet, or are split across
     projects differently from the plan: the tool needs an edit.
   - `UNTRACKED`: the person has not logged those hours yet. Before a
     collection deadline this comes first, because only they can fix it.
   - No row or not visible: report it; never assume zero.
   - Absences and empty days: confirm in the HR system (reference,
     "Absences And Missing Days") before reporting them.
4. Report only the exceptions plus one line saying what matched. Also name
   people in the tool under this M2 who are missing from their Sheet
   section, and the reverse.

## Workflow B - Edit

1. List every change as person / project / month / paid old -> new /
   worked old -> new / why, and get the user's go on that list.
2. Apply through the UI only (reference, "Editing"), never through the API.
   One cell for a one-month fix; `Запланировать` for a range; the row's
   three-dot menu for a new project or an absence.
3. Keep the month total sensible: moving hours from a project to idle
   lowers paid but not worked.
4. Uncertain load (an extension under discussion, a "???" in the source) is
   a question to the user, not a number to enter.
5. Reload, save the table again and rerun the checker. Report what it shows,
   not what was typed.

## Workflow C - For A Colleague

Their people are normally invisible from the user's account. Check that
first with `--include "<Surname> <Name>"` for one of them. If not visible:

- the colleague runs Workflow A/B in their own login, or logs in themself in
  a browser on a shared screen; or
- the HR-system manager field is corrected, if it is actually wrong.

Never ask for or use the colleague's credentials. Prepare what can be
prepared: their Sheet section, the unclear rows, and a short message saying
what is needed from them and by when. Numbers for their people are approved
by them, not by the user.

## Guardrails

- No save, delete or status change without approval of that exact item, and
  no "test" entries: this is the live planning system.
- Do not extract the session token to call the API; let the page make its
  own requests and read the responses.
- Table exports contain names and hours: keep them in `.playwright-mcp/`
  (gitignored) or a temp folder, never in a tracked path or `.local/`.
- Do not match people by surname alone.
