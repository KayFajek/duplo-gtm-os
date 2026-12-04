# Learnings: Week 4 Clay to n8n to Sheet build (2026-12-03 to 2026-12-04)

Workflow: `n8n/clay-to-sheet.json` (`Duplo · Leads · Clay to Sheet`). Card: `n8n/wireframe.md`, Card 2. Rules: `context/docs/workflow.md`.

## What broke and the fix
| What happened | Why | Fix |
|---|---|---|
| Test run stopped after the Webhook node; nothing in the Sheet | "Listen for test event" inside the Webhook panel runs that node only | Use **Execute workflow** on the canvas, then send one test call |
| Values arrived as `{{First Name}}` or `{{Udoh}}` | Column names typed as text, or chips wrapped in `{{ }}` | Insert every column with `/`; quotes around the chip, nothing else |
| Only 2 of 5 rows reached the Sheet | Every row sent the same literal LinkedIn text, so Drop repeat rows treated them as one person | Same fix as above; the dedupe key needs a real per-person value |
| Rows without a work email never reached n8n ("Some inputs missing") | Clay marks every body column required by default, so an empty cell blocks the row (Remove empty values does not help) | Formula column `Email for n8n` = email or "none"; n8n checks the email contains @, so these rows land in review |
| Clay showed 404 on some rows during testing | The Test URL takes one call per listen | Test one row per listen; run batches only on the Production URL |
| Two test rows sent twice | Drop repeat rows remembers published runs only | Delete test duplicates by hand; expect dedupe only once live |

## What worked
- Wireframe card before the build: the "If it fails" row caught missing email, text scores and repeat runs before any test.
- Testing the routing logic locally on 12 rows before import, then the three brief rows by curl.
- Reading the Clay column config before editing it: it showed the required-inputs default that the UI hides behind toggles.
