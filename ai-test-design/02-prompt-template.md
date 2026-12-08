# Prompt template

```
You are a senior QA engineer. From the requirement below, draft test cases.

Cover: functional, negative, boundary values, role-based access (admin / viewer),
state changes over time, and UI-vs-API consistency.

Rules:
- One behaviour per test case. No duplicates.
- Pre-condition: one short line.
- Steps: numbered, user-level actions.
- Expected result: observable and specific.
- If the requirement is ambiguous, list the question at the end instead of guessing.

Output a table: ID | Title | Pre-condition | Steps | Expected result | Type

Requirement:
<<paste PRD here>>
```
