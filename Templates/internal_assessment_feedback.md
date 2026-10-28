# Template: Internal Assessment Feedback

Output format - Google Doc, one document per session, at
`60_Assessments_And_Interviews\internal_assessments\<Person>\<YYYY-MM-DD>_assessment_feedback - <Person>`.
Internal-only, so real names and real verdicts are fine in the Doc; this repo
copy of the template stays abstract.

**The Doc is a copy of the department's Google Doc template, not built from
Markdown.** The template owns every formatting decision: logo block, fonts and
sizes, headings, table styling and the rating dropdown in the second column.
`build_assessment_feedback_doc.py` copies it and inserts content, so none of
that is reproduced here. This file defines what goes into each slot.

The document is deliberately short. Process notes, a calibration section and
per-block working tables do not belong in it; if a session produced
observations about the process itself, route them through
`qa-department-standards-intake` instead.

**Language** - the language the session was conducted in. Grade labels and the
rating vocabulary stay in their original form.

## Slots

**Header** - candidate, current grade, target grade, assessment date, assessors
(R1/R2 as the format defines them). If the matrix does not state the current
grade, say where it came from (for example "as stated in the session") rather
than leaving it blank.

**Final grade (committee decision)** - the verdict, free of conditions. When
the decision is still a draft before calibration, say so in this one field.

**Summary** - one paragraph: what cleared the bar, the one or two gaps that
decided the outcome, stated as what the candidate could not do unaided, and
where the self-assessment differed from what the session showed. A led answer
is not demonstrated competency; say who supplied the frame.

**Competency table** - one row per in-scope matrix topic, topic names verbatim:

| Column | Content |
|---|---|
| Competency | the matrix topic |
| Rating | the dropdown: `exceeds` / `meets` / `below` (the template's three values) |
| Comment | what the candidate actually said, and what was led |

The dropdown has no "not assessed" value. A topic the session did not probe
gets no row; it is named under growth areas as not checked and not a gap.

**Strengths** - each backed by something the candidate actually said.

**Growth areas** - three kinds, kept visibly separate: re-sit conditions
(these block the grade), development-plan items (these go to the manager),
and topics not probed (neither). Conflating the first two is the most
consequential error this document can make.

**Recommendations** - a numbered list, each an action the candidate or their
manager can start: what to study, what to prepare for the re-sit, what to
correct in the matrix. State the earliest re-sit date the process allows.

## Coexistence

Documents built from the earlier long form (header block, numbered summary,
per-topic tables, ratings table, process notes) keep that shape; only new
sessions use this one.
