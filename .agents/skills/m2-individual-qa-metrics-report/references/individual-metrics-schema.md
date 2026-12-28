# M2 Individual Metrics Schema

Scope: `individual_metrics` Sheet purpose, catalog-driven metric selection, the automation-metric boundary, expected output, versioning, scope, and row schema.

Primary final output is a Google Sheet in
`20_M2_Project_Management\<Project>\private\people\<Person>`, with local CSV fallback.
Preserve the CSV template columns as the Sheet schema.

**This Sheet is private to M2** (M2 decision, 2026-12-28; before that it was
defined as employee-visible). Never share it with the engineer and never
link it from a document the engineer reads. What the engineer should know
goes into `individual_development_plan`, in wording meant for them.

This table answers one question: how is this person doing sprint by sprint,
and which way is it moving. It is not a log of 1:1 talking points. It is
short and self-explanatory: every row should be readable on its own. Anything that needs explaining — why a metric matters, what
"attention" means for this person, what to do about a bad number, additional
context — belongs in the individual development plan, not in this table.

## Purpose

Use this reference for the individual QA metrics document family.

## Template

`<repo-root>\Templates\метрики_qa_по_проекту.csv` — Sheet column schema.

`<repo-root>\Templates\метрики_qa_по_проекту.md` — catalog of standard
individual metrics and how to measure each one (quantitative formula or
qualitative 3-level definition).

`qa-management-roles\references\qa-metrics-catalog.md` — cross-cutting map
of all four metric tiers (Baseline project QA-process, Core project
QA-process, optional project/release quality, optional individual
contribution) and the signals-not-verdicts principle they share; points back here for the
individual-tier definitions rather than duplicating them.

## Choosing metrics from the catalog

- Every Core metric from the catalog is always a row for every person, on
  every project, whether or not there's data for it yet — this is what
  makes people and projects comparable, and what makes a blank cell mean
  something rather than looking like an oversight (see `m2-role/m2-metrics-calibration.md`,
  Template Consistency). Don't substitute a similar-but-different local
  metric for a Core one without a real reason. If a Core metric genuinely
  can't be collected right now, the row still exists: leave the period
  cell blank or write the specific reason in it (e.g. "сбор не
  настроен") — never omit the row itself because
  data is missing.
- Additional (non-Core) metrics: pick from the catalog whatever the project
  actually has data for. Unlike Core metrics, these are not a fixed set
  that must always appear — do not invent a unique metric per person, and
  do not add a blank-with-reason row for a non-Core metric the project
  simply doesn't use.
- Prefer what's already in the tracker/CI without extra manual bookkeeping —
  a metric that needs manual counting every time will not get maintained.
- For quantitative metrics, state the formula once in `Что показывает` —
  a number with no explanation of where it came from is not usable.
- Fix definitions up front and do not revise them after the fact (do not
  drop flaky tests from the denominator, do not change the critical-flow
  list retroactively) — otherwise the metric can be gamed.
- Do not use metrics the catalog explicitly excludes: goals mislabeled as
  metrics ("Готовность к следующему scope"), or things nobody could define
  how to measure ("Технический рост", "Проактивность"/"Коммуникация" as a
  bare number, raw test count with no coverage link, unanchored reaction
  time). If one of these matters for the person, it belongs in
  `Фокус развития` in the individual development plan, not as an
  `individual_metrics` row.
- Every row in this table is implicitly worth attention by virtue of being
  here — there is no separate "importance" or "attention level" field, and
  no "not important" metrics belong in this table in the first place. If a
  metric needs a note about why it currently matters more or less, put that
  in the individual development plan.
- Do not put next steps, action items, or free-form commentary in this
  table. Those go in the individual development plan's `План действий` /
  `Фокус развития` sections instead — this table only records what the
  metric is and what it currently shows.

## Automation Metric Layering

See `m2-role/m2-metrics-attribution.md`, Automation Metric Layering, for
the cascade-layer rule and why these facts are never an `individual_metrics`
row. If a source contains automation coverage/code-quality facts, update
`qa_process_metrics` first, then `project_metrics`, then `_project_registry`
— use `individual_metrics` only for the person-specific
contribution/ownership angle.

`individual_metrics` may mention automation only as this person's
contribution, ownership, or behavior. Examples of allowed individual
framing: owns the automation framework, contributes tests, improves
visibility/reporting, needs support to present automation progress, lacks
autonomy maintaining the framework. Do not store the automation coverage
percentage, a framework/code-quality assessment, pass rate, flaky-test
status, or CI/CD state as an `individual_metrics` row, even when this person
is the framework's sole owner.

## Expected Output

One individual metrics-oriented report format.

Suggested target folder:

`G:\My Drive\QA_Management\20_M2_Project_Management\<Project>\private\people\<Person>`

Suggested naming pattern:

`метрики_qa_<Project>_<Person>_YYYY-MM-DD.csv`

## Versioning

- One row per metric, one column per sprint or period, newest on the right.
  History is the row read left to right, the same shape as
  `qa_process_metrics`. New evidence fills or corrects the cell of its own
  period and then `Тренд`; it never adds a second row for a metric.
- Never overwrite an older period with a newer fact, and never append a
  dated "Обновлено" note inside a cell.
- A talking point from a 1:1 (an initiative, a gap, an onboarding story) is
  not a row. It goes to the 1to1 record, and into the development plan when
  it changes the plan.
- Append source traceability to the project `evidence_log`.
- If a predecessor's differently-structured metrics data already exists for
  a person when this schema is first applied, preserve it as a same-folder
  copy (e.g. `individual_metrics_predecessor_<date>`) rather than deleting
  it or moving it to the archive — it stays as in-place historical
  reference until there's a reason to archive it properly.
- `generate_m2_outputs.py` (see README, "legacy first-pass tools") is not
  template-aware: it mechanically copies whatever "Scorecard" metric labels
  happen to exist in a person's own source docx/xlsx — which is exactly
  where excluded metrics like `Delivery ownership`, `Технический рост`,
  `Проактивность` come from when a predecessor's homework used them. Its
  `individual_metrics` output is a raw source dump, not a compliant sheet —
  never treat it as already following this schema. Re-derive each row from
  the Core catalog and real evidence when applying this schema to a person
  for the first time; do not rename its columns and call it done.

## Scope

- one QA engineer
- inside one project or project-set context

## Schema

Three fixed columns from `Templates\метрики_qa_по_проекту.csv`, then one
column per period:

1. `Метрика` — name from the catalog; the 5 Core rows always come first, in
   catalog order. Add at most 2-3 role metrics below them.
2. `Что показывает` — a short definition of the metric and its scale. The
   same text for every person; no findings, numbers, or causes.
3. `Тренд` — one word or a short phrase: `Растёт`, `Стабильный`,
   `Снижается`, `Улучшается`, `Ухудшается`, or `Недостаточно данных`. For
   `Перформанс` and `Git-активность за спринт (AQA)`, compare the last
   sprint with the rolling average of the previous three sprints (±20% is
   `Стабильный`) and write `Недостаточно данных` until that history exists,
   otherwise a holiday week reads as a performance drop. For level metrics,
   compare the levels themselves: the same level twice is `Стабильный`.
4. Period columns — the project's own sprints, named as in
   `qa_process_metrics` (`Спринт 5 (12.10-23.10)`). Where a project has no
   sprints or no numbers, use months. Do not record an interval nobody
   measured as zero.

Period cell: the number, or the level word plus at most ten words of fact
(`Повышенная: много ручной проверки`). `нет новых данных` means nobody
collected it that period; an empty cell means the period is not filled yet.
Mark a self-reported or proposed level as `(предварительно)`.

Per metric:

- `Соответствие ожиданиям клиента (грейд)`: do not justify it with the
  `Перформанс` number, which shows volume, not seniority fit; use feedback
  and task complexity/autonomy evidence.
- `Обратная связь клиента и команды`: say who the feedback is from. The
  engineer's own retelling is `Нейтральная` until someone else confirms it.
- `Git-активность`: `Не применимо: ручное тестирование` on a manual stream.
- `Вклад в проект` is not a row here. It lives in `project_metrics`.

Sheets created before 2026-12-28 used 8 long-format columns (`Проект`,
`Сотрудник`, `Дата`, ...). When one is next touched, copy it to
`individual_metrics_до_<date>` in the same private folder and rebuild it in
this shape.

## Source Priority

1. Existing individual metrics workbook or extracted individual metrics Markdown.
2. Project goals and expected role/value for the person.
3. Person sheet from the project workbook.
4. Individual development plan when it contains progress or capability evidence.
5. Project-level context only for interpreting the person's role and constraints.

## Normalization

- Validate that the metric reflects the person's real project role and constraints.
- Closed tasks, story points, and git activity are **trend** metrics, not
  **level** metrics (revised 2026-09-07 — the earlier blanket "do not use
  them as primary person-level metrics" was read as a ban and left people
  with no measurable baseline at all). They are Core rows precisely
  because they are the only thing collectable on every project. Their
  absolute values are never compared between people or between projects:
  a ticket is a different unit on each project, story points are not
  calibrated across teams, and lines of code track the stack more than
  the person. The only question they answer is whether this person's own
  dynamics changed under the same parameters and approach. Where scope,
  task size, estimates, or cadence are unstable, say so next to
  the trend and read it more loosely — do not drop the row.
- If the person is constrained by project context, such as vague requirements, missing process, overload, access limits, unclear QA ownership, or senior-level expectations for a junior QA, note that in the individual development plan (not in this table) and choose metrics that separate personal contribution from project constraints.
- Core metrics feed the project-level `project_metrics` rollup automatically (see that skill's contract) precisely because they use a shared name and calculation method — this is the mechanism that connects individual and project metrics, so do not rename or redefine a Core metric locally even if a project-specific variant would read more naturally.
- Keep person-level conclusions scoped to contribution and constraints. Do not imply project-level health from one person unless that person's role or stream materially affects the overall project picture.

## Rule

Use row-level evidence. If a person's work is constrained by project context, that context belongs in the individual development plan, not as a justification for lowering a metric value without support.
