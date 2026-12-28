---
name: m2-1to1-prep
description: Prepare a scoped question list for an upcoming M2 1to1 with a specific QA engineer. Use when the user asks what to ask/cover in their next 1to1 with a named person, or wants prep questions before a sync with someone on their project.
---

# M2 1to1 Prep

Use this skill for one output family only:

- a short, chat-ready list of questions for M2's next 1to1 with one named person

This is the opposite direction from `qa-1to1-analysis` (which processes a
1to1 that already happened). This skill prepares for one that hasn't
happened yet.

## Required Start

1. Identify the person and confirm which project(s) their 1to1 prep should
   draw from (a person can be on more than one project).
2. Read `../1to1-prep-core/references/prep-core-rules.md` (shared 1:1 question-prep framework) and `references/document-contract.md`.
3. Read `../qa-management-roles/references/m2-role/m2-metrics-attribution.md`
   (Вклад в проект calibration, for turning a caveat into a question) and
   `../qa-management-roles/references/m2-role/m2-project-rollups.md`
   (the `m2_input` preliminary-analysis questions this skill draws from).
4. Read `../qa-management-roles/references/newcomer-support-rules.md`.
5. Read `../qa-management-roles/references/chat-message-style-rules.md` if drafting the optional first-contact invite message (see below).

## Scope

Questions here are about **this person specifically** — their performance,
their read of the project, filling gaps in their own metrics, what they
need from M2. Not project-wide staffing strategy, hiring, timelines, or
client-relationship questions; those belong in the project's own
development-plan conversation, not a person's 1to1. If the person's project
has open project-level questions that only they can answer (e.g. they're
the only one with visibility into a specific blocker), include those, but
frame them as "what do you know about X," not "what should we do about the
project."

## Source Order

1. That person's `individual_metrics` — every row whose newest
   period cell is blank, or whose `Тренд` is `Недостаточно данных`, is a
   candidate question; use `Что показывает` to phrase what's actually
   missing (e.g. a blank newest cell in the Нагрузка row becomes "how does your workload actually feel
   right now — sustainable, or are you stretched?").
2. That person's `individual_development_plan` — open items in `Ближайшие
   шаги`/`Направления развития` that are due, close to due, or owned by
   them; anything a section marked "Неизвестно" is waiting on from them.
3. That project's `project_metrics` — this person's `Вклад в проект: <Имя>`
   row. If its `Пояснение` states a caveat or something not yet confirmed
   ("нужно ещё 1-2 цикла подтверждения," "провизорный статус," feedback not
   yet collected), turn the caveat into a question that would resolve it.
4. That project's `m2_input` — the latest round's still-unanswered
   preliminary-analysis questions, filtered to ones this person can
   actually answer (skip questions aimed at other stakeholders, PM/client
   coordination, or M2's own judgment calls).
5. That person's `individual_risk`, if it exists — use it to
   decide *what to probe*, never to decide *what to say*. A private doubt
   ("improvement might be situational, not durable") becomes a neutral,
   open question ("walk me through how the last few weeks have gone") —
   never a question that references or implies the private note exists.
   This file is M2-only; nothing that would reveal its existence or content
   belongs in a question asked directly to the person.
6. That project's `qa_process_metrics` — rows where this person is Owner
   and `Показатель` is still blank.
7. If `Первый коммерческий проект` is unconfirmed for this person and
   they're newly staffed, ask it directly this round rather than deferring
   — see `../qa-management-roles/references/newcomer-support-rules.md`. If it's confirmed `Да` and they're
   within their first month, proactively ask how the environment, process,
   and buddy/mentor relationship are actually working, rather than waiting
   for them to raise a problem.

## Workflow

1. Pull candidate questions from each source above, in order.
2. Drop anything already answered by a more recent source (don't ask about
   a metric row that already has a value, even if an older plan item
   implied it was still open).
3. Group into 2-4 short sections (suggested: Метрики/факты, Развитие,
   Проект — only include a section if it has real content).
4. Cap at what actually fits in a 1to1 — 5-8 questions total is normal; do
   not pad with restated small talk to hit a target count.
5. Present as plain chat text, ready to bring into the meeting. Do not
   create a Google Doc/Sheet by default — this is a working list for one
   conversation, not a tracked artifact. Only save it if the user explicitly
   asks to keep a copy (see Versioning in the document-contract for where).

## Optional: First-Contact Invite Message

When this is M2's first 1to1 with this person (new project assignment, new
M2 relationship), the user may want a short chat message to actually
propose and schedule the call - not the in-meeting question list itself.
Produce this as separate, shorter text when asked. Style matters more than
completeness here - a real example that worked:

```text
Привет, <Имя>!

Я теперь M2 по <Проект>, и хотел бы с тобой созвониться по проекту.
Полной картины по проекту у меня пока нет - по бизнесу клиента, по
текущим приоритетам, по тому, как всё ощущается изнутри. Наш хэд просит
от M2 больше видимости и планирования по проектам, и тут мне нужно твое
мнение, поскольку ты лучше всех знаешь, что реально происходит на месте.

Предлагаю созвониться на 15-20 минут, желательно сегодня-завтра. Из тем,
которые хотел бы затронуть:

как вообще идут дела на проекте с твоей стороны - задачи, темп, ощущения;
что знаешь про бизнес клиента и как он использует продукт;
как прошёл недавний релиз и что дальше планирует клиент;
какая поддержка от меня была бы полезна;
нужны записи дейликов и других митов по проекту.
```

Match this shape, not this wording. Also apply
`../qa-management-roles/references/chat-message-style-rules.md` (no
unrequested clarifying questions, no meta-commentary, no default
format-choice closing, no em dashes) to this message and any other chat
message drafted from this skill:

- Open with who you are (new M2 on the project) and that you'd like a call
  about the project - one sentence, no preamble.
- Name the real information gap in one sentence (no full picture yet -
  business, current priorities, how things feel from the inside). Don't
  add a meta-comment explaining that this isn't a status report or an
  obligation - let the plain, direct tone carry that on its own instead of
  spelling it out.
- One sentence connecting to the department head's ask for more M2
  visibility/planning, framed as needing *their* input/opinion - not as
  them owing M2 a report.
- Propose a short call (15-20 minutes) with a near-term window (today/
  tomorrow), not a vague "sometime this week."
- Close with a plain list of topics, pulled from the same sources as the
  full question list (see Source Order) but condensed to short topic
  phrases, not full interview-style questions - this message schedules the
  conversation, it isn't the conversation.
- **Always include one obligatory topic asking for access to recordings of
  dailies and other project meetings** (not just synced notes) - M2 needs
  to review these directly to track requirements, follow the actual
  situation, and build internal plans; manual note-taking doesn't scale at
  the current data volume. Frame it as wanting to be looped in / given
  access, not as extra work for them to produce. Include this even when it
  doesn't come from a specific gap in Source Order - it's a standing ask
  for every first-contact message, not situational.
- Same guardrail as the full question list: never reveal
  `individual_risk` content or its existence.

## Guardrails

- Never phrase a question so it reveals `individual_risk`
  content, or that such a note exists.
- Do not include project-level strategy/staffing/client questions unless
  this person is genuinely the only source for that specific fact.
- Do not invent a question about a metric that already has real data —
  check for the latest value first.
- If a person has almost no data anywhere (a near-empty `individual_metrics`
  and dev plan), say so plainly and lead the question list with the basics
  needed to close that gap, rather than padding with generic questions.
- Do not write into or append prep questions into `individual_development_plan`,
  `individual_metrics`, or `project_risk` from this skill — candidate prep questions
  do not mutate records automatically; updates occur from actual 1to1 outcomes.
