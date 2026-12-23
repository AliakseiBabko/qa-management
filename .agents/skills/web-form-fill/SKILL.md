---
name: web-form-fill
description: Fill in and submit a web form (typically a Google Form for peer/performance feedback about a colleague) in a live browser session, with the user watching - read the questions aloud to the user, turn the user's own wording into polished answers, optionally enrich or verify them against workspace sources (knowledge base, earlier 1:1s, project documents) on request, then fill, review, and submit only after explicit confirmation. Use when the user shares a form link and says they will dictate or approve the answers; not for drafting a free-standing document or chat reply (use the matching report/reply skill) and not for forms that need credentials or payment details.
---

# Web Form Fill

The user owns the opinions; this skill only carries them into the form
faithfully. Nothing is submitted without the user's explicit go-ahead,
because a submitted form cannot be taken back.

## Browser rules

- Use the Playwright MCP browser (`browser_navigate`, `browser_snapshot`,
  `browser_fill_form`, `browser_click`). Prefer snapshots over screenshots.
- **Sign-in is the user's job.** If the form redirects to a Google (or
  other) sign-in page, stop and ask the user to complete it in the open
  browser window, then continue. Never type, request, or store a password,
  code, or token. A form that disables its inputs until sign-in has the
  same cause - re-snapshot after the user confirms.
- Fields can look disabled in the first snapshot of a page that has not
  finished loading or authenticating; re-snapshot before concluding the
  form is read-only.

## Workflow

1. **Open and read the form.** Navigate, snapshot, and extract every
   question: its number, text, whether it is required, its type
   (free text, single choice, scale, checkbox), and every option label
   verbatim. Note any pre-filled or automatic fields (e-mail capture,
   "record my e-mail" checkbox).
2. **Show the questions to the user** in chat, compactly, with scale
   options spelled out. The user is also looking at the browser, so do not
   re-explain what is obvious; flag only the things that need a decision
   (scales, required fields, who the form is about).
3. **Collect the user's wording.** Take it as the source of truth. Do not
   invent facts, examples, or ratings the user did not give. For a scale
   question the user has not answered, ask - never pick a default.
4. **On request, ground or enrich.** Only when the user asks ("check the
   1:1s", "look in the knowledge base"): search the smallest relevant
   source first (`search_workspace.py`, the person's 1:1 file, project
   documents), read-only, and report what the evidence supports or
   contradicts. Offer additions as suggestions marked with their source;
   the user decides what goes in. Follow the owning skill's rules for that
   source (for example `qa-management-roles` for M1/M2 data).
5. **Draft the final answers** question by question, in the form's own
   language (Russian unless the form is in another language). Keep the
   user's meaning and tone, tighten phrasing, keep it concrete and
   evidence-based. Follow the user's style rules: no long dashes between
   words, plain native-sounding wording, no filler. Feedback about a named
   colleague stays factual and about observed work, not personality.
6. **Confirm before touching the form.** Show the full final set once, as a
   numbered list matching the form's numbering, and wait for approval or
   edits. Use the user's edited wording verbatim afterwards.
7. **Fill the form.** Use `browser_fill_form` / `browser_click` per field.
   Radio scales: select by the exact option label. Then take a fresh
   snapshot and compare every field against the approved list, including
   required fields left empty and the e-mail checkbox state.
8. **Submit only on an explicit instruction** to submit, after reporting
   the verification result. Confirm the success page afterwards and say
   so plainly; if the page shows an error or validation message, report it
   and do not retry blindly.

## Handling details learned in use

- **Who the form is about.** If the user names the person, use that name
  exactly as given. If the user says "you can fill in the name" without
  giving it, ask which person rather than inferring one from an index or
  recent assessment: a wrong guess lands in a form about a real colleague.
- **Scale answers come with reasons.** Users often justify a rating in
  passing ("1, not 2, because ..."). Keep that reasoning: when the user
  asks, put it into the form's closing free-text question as plain prose,
  rating by rating, using only reasons the user actually gave. Where they
  gave none, say only "above expectations, but not the maximum"-level
  wording; never invent a justification.
- **Restyling a free-text answer.** When the user asks for a different
  style, rewrite the whole answer as flowing prose, not labelled blocks
  ("Explanation of ratings: ..."), keep every fact, and re-verify all fields
  afterwards.
- **Fields that look disabled** right after navigation usually mean the
  sign-in redirect has not completed; re-navigate to the form URL after the
  user signs in.
- **Forms with a stray option** (for example an extra unlabeled "Option 6")
  are form bugs; never select one.
- **Verifying.** After filling, read back the checkbox states, the checked
  radio labels, and the text values with `browser_evaluate` and compare them
  with the approved list. Success is the confirmation page text ("Your
  response has been recorded" or the localized equivalent).
- **Submit authorization.** An explicit "submit" from the user after they
  have seen the final text is enough; a request to adjust the wording and
  then submit authorizes submitting the adjusted text.

## Boundaries

- This repo is public. Names, answers, and any feedback text stay in the
  chat and the browser; never write them to a repo file, a commit message,
  or `.local/`. A saved copy goes to the Drive workspace only if the user
  asks for one.
- Do not fill forms that ask for passwords, payment details, or other
  secrets, and do not submit on the user's behalf without them seeing the
  final answers first.
- Forms that are not about people (surveys, registrations) use the same
  flow, minus the source-grounding step unless asked.

## Closing

If the pass was a real piece of work (not an abandoned attempt), record the
closing telemetry as AGENTS.md describes for a no-queue pass.
