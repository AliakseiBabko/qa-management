# Production Workload Reference

Sources: the author's demo for M-managers (2026-12-21) and a read-only pass
over the live table (2026-12-23), then a real one-cell edit the same day.
Marked *(demo)* = seen only in the demo, not yet exercised by us. Labels are given as English / Russian; the UI
follows the user's language.

## Layout

- One row per employee, expandable into projects; per month: Project, Paid,
  Worked. The bottom `Total` row gives FTE, hours and percentages.
- `Search`; `Filters` / «Фильтры»; `Employee Tracking` / «Трекинг
  сотрудников» adds a tracked-hours column.
- Filters panel: grouping (employee, org structure, project), start and end
  month, `More` (24 fields: job title, budget, project, unit, team, ...),
  `Table columns/Rows` (M1-M5, manager, resource managers, employee ID, hour
  norm, budget, ...), `Apply`, `Reset`, and `New` to save a filter set as a tab.
- Default period is the current calendar year. Next year is available by
  changing the end date: open the picker, switch to year view, pick the year,
  then the month, then `Apply`.
- 50 rows per page. The list includes people who have left; the page count
  changes with the period.

## Editing

- **One cell** (exercised): search the person, expand the row, double-click
  the cell; it becomes a text box. Check the focused box holds the expected
  old value, set the new one, press Enter. It saves at once, with no
  confirm step: a "Success" toast and a `PUT .../project-workload-edit` 200.
  Empty project cells are editable the same way. Paid and Worked are saved
  separately, so totals look odd until both are done.
- The search text and period survive a reload; clear the search afterwards.
- The items below are *(demo)*.
- **A range**: right-click a cell -> «Запланировать». Dialog «Запланировать
  загрузку»: Worked hours as rate («Ставка», e.g. 0.5) or fixed hours; Paid
  hours as rate, fixed hours, or «Как worked» (same as worked); from/to month;
  «Сохранить». Values can still be changed per cell afterwards. Saving
  fails for a person with no budget (non-production staff).
- **A project the person is not on yet**: three dots on the row ->
  «Загрузка» -> pick the project (list comes from the CRM), budget, hours,
  period. When the real assignment appears in the CRM, the planned hours move
  to it automatically.
- **A project that is not in the CRM yet**: same dialog, first option
  «Плановый проект»: enter a working name and the sales manager. This one is
  **not** replaced automatically; delete it (bin icon) once the real project
  appears.
- **An absence not yet requested in the HR system**: three dots ->
  «Отсутствие» -> type and dates. Requested absences arrive by themselves,
  also while still under review (different icon).
- A person working during vacation may be planned above 100%.

There is no import from the Google Sheet. The tool's team offered to try a
script if given exact project names and employee IDs.

## Saving The Table

The API needs the page's own bearer token, so a hand-written `fetch` gets
401. Instead:

1. Set the period and `Apply`; click through every page.
2. In `browser_network_requests`, filter `project-workload-table/search`;
   each page is one POST (`?page=0`, `?page=1`, ...). Use the latest set with
   status 200.
3. Save each `response-body` to `.playwright-mcp/<name>.json` and pass them
   all to the checker. It warns if pages are missing.

## Response Shape

`content[]` = people: `hrmEmployeeId`, `lastNameRu`/`firstNameRu`,
`lifecycleStatus` (`ACTUAL`/`DELETED`), `employeeM1Manager` ...
`employeeM4Manager`, `periods[]`. Each period: `reportPeriod.id` (`YYYYMM`),
`isClosed`, `monthHoursNorm` (differs by country and by holidays),
`allProjects.totalPaidHours` / `totalWorkedHours`, and `projects[]` with
`hoursByBudget[]` -> `paidHours`, `workedHours` (`value`, `source`,
`isEditable`) and `trackedHours`.

Absences are in the period's own `timeOffs[]`, not in `projects[]`:
`timeOffRequests[]` with dates and status (`Pending`, `On confirming`,
`Accepted`). The month total is projects plus paid absences (vacation, sick
day) and compensation; `Leave Without Pay` is listed but not counted.
So a day swap (work a public holiday, take unpaid leave on a working day)
leaves the hours unchanged, and only the leave request is needed in the HR
system. A just-accepted absence can show 0 h until it reaches the timesheet, so
a total below the norm right after an approval is not a planning error;
absence hours are not editable here.

## Absences And Missing Days: Check The HR System

This table is not reliable for requests that are not accepted yet: a pending
one can be shown, then disappear, while it is still open in the HR system.
Before saying a request is missing, or that a day is not covered, check there
(same login, read-only; never approve or decline):

- **Time off -> Subordinate requests** (`/time-off/subordinate-requests`):
  every request with its status. The list response also gives the comment and
  each approver's own status, so it shows whose approval is missing.
- **Timesheet** (`/time-sheet`, set the whole month, `Apply`): hours per
  person per day; expand a person for the split by project and absence. This
  shows exactly which days are empty. `closedDates` in its response lists days
  already locked, which the resource manager must reopen before logging.

A day logged on a project and also requested as an absence is a conflict:
the project hours for that day have to go, in the timesheet and in the plan. A month can report `isClosed: false` and still
have non-editable cells once its hours are in the finance report, so trust
`isEditable`, not `isClosed`.

`/api/project-planning/api/v1/permissions` lists what the account may do
(`canEditProductionPlannedPaidHours`, `canCreateProductionAbsence`, ...).
