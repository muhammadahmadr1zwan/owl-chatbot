# readiness_app: instruction-conflict cases through POST /api/check

- SYNTHETIC instruction-conflict cases for readiness_app/. Expectations written 2026-11-17 before running them through the app.
- Run at: 2026-12-08T13:09:06-05:00
- Code revision: 28a1366
- Content checker: local only (no AI model configured; content items are placeholders)
- Draft for every case: fixtures/readiness/draft_2_okay.txt (155 words). Cases: `fixtures/readiness/instruction_conflicts/cases.json`.
- Word count and instruction issues matched expectations in 7 of 7 cases.

## ordinary_okay_draft

Unchanged readiness flow: the original synthetic assignment.

Instructions (length lines):

> Read the assigned article (Lee & Ortiz, 2023) and write a summary for a classmate who has not read it. Your summary must be between 150 and 250 words.

Expected word count **Present**, issue none. Actual **Present**, issues none. Match: yes.

Word count row: Draft: 155 words. Required: 150–250 words.

Other checks still returned 8 content items (Needs review: 8).

## real_conflict

Demo case. 150-250 words and 'the same summary must be at least 300 words' cannot both be met.

Instructions (length lines):

> Read the assigned article (Lee & Ortiz, 2023) and write a summary for a classmate who has not read it. Your summary must be between 150 and 250 words.
> Length note: the same summary must be at least 300 words.

Expected word count **Needs review**, issue conflict. Actual **Needs review**, issues conflict. Match: yes.

Word count row: Draft: 155 words. The instructions state word limits that cannot both be met, so length was not judged. Next: Ask your instructor which word limit applies.

Instruction issue, **Conflicting word limits**:

- “Your summary must be between 150 and 250 words.”
- “Length note: the same summary must be at least 300 words.”

These limits apply to the same submission but cannot both be met: 150–250 words versus at least 300 words. Next: Ask your instructor which word limit applies before revising for length.

Other checks still returned 8 content items (Needs review: 8).

## real_conflict_brief_example

The example from the meeting brief, verbatim.

Instructions (length lines):

> Write 500–600 words.
> The same submission must be at least 800 words.

Expected word count **Needs review**, issue conflict. Actual **Needs review**, issues conflict. Match: yes.

Word count row: Draft: 155 words. The instructions state word limits that cannot both be met, so length was not judged. Next: Ask your instructor which word limit applies.

Instruction issue, **Conflicting word limits**:

- “Write 500–600 words.”
- “The same submission must be at least 800 words.”

These limits apply to the same submission but cannot both be met: 500–600 words versus at least 800 words. Next: Ask your instructor which word limit applies before revising for length.

Other checks still returned 1 content items (Needs review: 1).

## compatible_min_and_max

A minimum and a maximum in separate sentences form one range, not a conflict.

Instructions (length lines):

> Read the assigned article (Lee & Ortiz, 2023) and write a summary for a classmate who has not read it. Your summary must be at least 150 words. It must be no more than 250 words.

Expected word count **Present**, issue none. Actual **Present**, issues none. Match: yes.

Word count row: Draft: 155 words. Required: 150–250 words.

Other checks still returned 8 content items (Needs review: 8).

## abstract_vs_main_text

Limits for different parts of the document. Not a conflict; Python cannot count sections separately, so length is not judged.

Instructions (length lines):

> Read the assigned article (Lee & Ortiz, 2023) and write a summary for a classmate who has not read it. The abstract must be at most 50 words. The main text must be between 150 and 250 words.

Expected word count **Not evaluated**, issue none. Actual **Not evaluated**, issues none. Match: yes.

Word count row: Draft: 155 words. No required word limit for the whole submission was found, so length was not judged. Not judged: at most 50 words (applies to the abstract); 150–250 words (applies to the main text). Next: If a section has its own limit, check that section's length separately.

Other checks still returned 8 content items (Needs review: 8).

## recommendation_vs_mandatory_max

A recommendation is not enforced and does not conflict with the mandatory maximum.

Instructions (length lines):

> Read the assigned article (Lee & Ortiz, 2023) and write a summary for a classmate who has not read it. We recommend at most 120 words. Your summary must not exceed 250 words.

Expected word count **Present**, issue none. Actual **Present**, issues none. Match: yes.

Word count row: Draft: 155 words. Required: at most 250 words. Not judged: at most 120 words (recommended).

Other checks still returned 8 content items (Needs review: 8).

## explicit_replacement

The later limit explicitly replaces the earlier one, so it is used and no conflict is reported.

Instructions (length lines):

> Read the assigned article (Lee & Ortiz, 2023) and write a summary for a classmate who has not read it. Your summary must be between 100 and 120 words.
> Correction: the summary must be between 150 and 250 words instead.

Expected word count **Present**, issue replaced. Actual **Present**, issues replaced. Match: yes.

Word count row: Draft: 155 words. Required: 150–250 words.

Instruction issue, **Earlier word limit replaced**:

- “Your summary must be between 100 and 120 words.”
- “Correction: the summary must be between 150 and 250 words instead.”

The instructions say the later limit replaces the earlier one, so 150–250 words is used.

Other checks still returned 8 content items (Needs review: 8).
