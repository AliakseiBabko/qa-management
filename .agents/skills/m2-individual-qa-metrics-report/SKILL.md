---
name: m2-individual-qa-metrics-report
description: Create or update an individual QA metrics report as a Google Sheet, with CSV fallback, for M2 project management. Use when preparing a metrics document for one QA engineer within a project or project-set context.
---

# M2 Individual QA Metrics Report

Use this skill for one output family only:

- individual QA metrics Google Sheet inside a project scope, with CSV fallback

The Sheet is M2's private view of one person: five standard metrics as rows, sprints as columns, a trend. It is not shared with the engineer and it is not a log of 1:1 points.

## Required Start

1. Read `references/individual-metrics-schema.md` (it owns the rule that
   `Перформанс` and `Git-активность за спринт (AQA)` are trend metrics
   scoped to one person's own history, never cross-person or
   cross-project comparisons). Read
   `references/internal-variant.md` too if also writing or updating the
   private `individual_risk` Sheet.
2. Read `../qa-management-roles/references/google-workspace/workspace-basics.md`, `../qa-management-roles/references/google-workspace/m2-layout.md`, `../qa-management-roles/references/google-workspace/artifact-conventions.md`, and `../qa-management-roles/references/google-workspace/api-sharing-editing.md`.
3. Read `../qa-management-roles/references/m2-role/m2-metrics-calibration.md`
   and `../qa-management-roles/references/m2-role/m2-metrics-attribution.md`
   (which cascade layer an automation or leakage fact belongs to).
4. Identify the target person and project scope.
5. Read individual metrics first, then source workbook rows, project context, and transcript-derived findings.

## Workflow

1. Keep one row per metric and one column per sprint. The 5 Core rows
   from `Templates\метрики_qa_по_проекту.md` always exist, including the
   per-sprint baseline pair (`Перформанс`, `Git-активность за спринт
   (AQA)`) — blank with a reason, or `Не применимо` for git on a manual
   stream.
2. Fill the cell of the period the evidence belongs to: a number, or a level
   word plus at most ten words of fact. Then recompute `Тренд`.
3. Add at most 2-3 role metrics from the catalog, only when the project has
   data for them every sprint.
4. Send 1:1 talking points to the 1to1 record and next steps to the
   development plan; neither becomes a row here.
5. Mark a self-reported or proposed level as `(предварительно)`.

## Guardrails

- Do not output project-level aggregate metrics here.
- Do not mix metrics with development-plan content.
- Keep this skill scoped to one expected document format.
- Do not convert manager opinions into numeric scores unless the source already provides a score or clear scale.
- Do not use abstract goals as metrics. Convert them into observable indicators or leave the data gap explicit.
- External git-metrics collector figures are not an input here by
  default. They enter only when `_metrics_collector_registry` marks that
  person's `Metrics validity` as `Reliable` (the collector grades against
  whatever branch is checked out when it finds no `main`/`master` trunk,
  and its direct-to-main anomaly misfires on squash-merge repos) - see
  `m2-git-metrics-onboarding`, which owns that tool and its registry, not
  this skill.
