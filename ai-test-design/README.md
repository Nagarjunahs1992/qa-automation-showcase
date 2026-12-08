# AI-assisted test design (human-verified)

How I use an AI model to draft test cases from requirements — and why a human review step is non-negotiable.

| Step | File | Who |
|---|---|---|
| 1. Requirement | [01-sample-prd.md](01-sample-prd.md) | Product (fictional feature) |
| 2. Prompt | [02-prompt-template.md](02-prompt-template.md) | QA |
| 3. AI draft | [03-ai-draft.md](03-ai-draft.md) | AI model |
| 4. Review notes | [04-review-notes.md](04-review-notes.md) | QA reviewer |
| 5. Final suite | [05-reviewed-test-cases.md](05-reviewed-test-cases.md) | QA (source of truth) |

**What the review typically catches:** duplicate cases, cases that test the UI text instead of the rule,
missed boundaries, assumptions the PRD never made, and missing negative / role-based paths.
In this example the reviewer removed 2 cases, fixed 3 and added 4.

The feature, data and product here are fictional. No employer or customer material is used.
