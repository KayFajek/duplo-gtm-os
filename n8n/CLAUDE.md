# n8n workflows for Duplo GTM

Build, test and fix n8n workflows for Duplo, a Lagos B2B fintech selling finance software to mid-market and enterprise African businesses. Read the root `CLAUDE.md` first: its rules (sources, no invented numbers, no em dashes, ask before sending or publishing, work log) apply here too.

## Instance and access
- n8n Cloud, Starter plan, one instance (address: ask the user; kept out of the repo because webhooks have no auth yet).
- No `N8N_API_URL` / `N8N_API_KEY` and no `N8N_MCP_ACCESS_TOKEN`, by choice. Claude writes importable JSON only and cannot see what is live: never assume the live workflow matches a file here.
- Tools: n8n-mcp (`search_nodes`, `get_node`, `validate_node`, `validate_workflow`) and the 14 n8n-mcp skills. Never guess a node name or parameter; check it with the MCP.

## Safety
- Never activate a workflow; the user imports, tests and activates. Ask before sending or publishing anything.
- Test on copies named `[TEST] …` in the n8n `Test` folder, never on a `Live` workflow.
- Never put credentials, API keys, sheet IDs or webhook URLs in a file. Credentials are picked in each node after import.
- Test calls to a webhook (curl) only when the user asks, with example.com emails.

## Credentials and defaults
- In n8n: Google Sheets, HubSpot (Service Key), Anthropic, Slack (app, n8n Slack node). No Apify: W3 job posts come from Clay Find Jobs.
- Data comes from: Clay HTTP API columns and the sequencer's reply webhook, posting to n8n webhooks.
- Results: Google Sheet "n8n Week 4 Reply Triage". Append with Minimise API Calls on (`options.useAppend: true`).
- AI nodes: use the exact model the user names (default `claude-haiku-5-5`, temperature 0). If none is named, ask.
- Alerts and failures: Slack `#replies`.

## Naming and files
- n8n names `Duplo · <area> · <what>`; test copies `[TEST] Duplo · …`; folders `Live` and `Test`.
- One JSON per workflow in `n8n/`, kebab-case; new versions get `-v2`, older versions stay.
- Name nodes for what they do ("Has reply and email?", not "If1"), with a one-line note each. Use the exact field names in `wireframe.md`.

## What is live (as told by the user)
- `Duplo · Replies · AI classify and route`: `duplo-replies-ai.json` is live; `duplo-replies-ai-v2.json` (dedupe, missing-data check, Slack node, retries) is built and waits for import. Webhook path `duplo-reply`.
- `duplo-error-alerts.json` (`Duplo · Ops · Error alerts`): built, waits for import.
- `Duplo · Leads · Clay to Sheet`: `clay-to-sheet.json` is live since 2026-12-04 (webhook `clay-leads`, Leads tab).
- `duplo-replies.json` (keyword version): reference only.

## Backlog
1. Sequencer reply webhook (Instantly or PlusVibe, TO DECIDE) posts into `duplo-reply`, with header auth.

## How to build
1. No build without a filled card in `wireframe.md`. If the trigger, a failure path or "Done means" is missing, ask first and wait for "go".
2. `get_node` before configuring; use the `typeVersion` it reports. Native node first, Code last, with a `Why Code:` or `Why HTTP:` note.
3. Missing data goes to review. Never score or route on a guess. Webhook data is under `$json.body`.
4. Every workflow has an error path: retries on external calls, and `Duplo · Ops · Error alerts` set in Settings > Error workflow (remind the user at every handover).
5. Run `validate_workflow` and test any Code locally; explain each node in one line; list the manual steps; check against "Done means".
6. Clay HTTP API body: insert columns with `/` (never type `{{Column}}`: it arrives as text) and keep `fit_score` unquoted. Clay marks every body column required, so an empty cell blocks the row ("Some inputs missing"): send a never-empty fallback (e.g. `Email for n8n` = email or "none") and check it in n8n.
7. Test URL: start with **Execute workflow** on the canvas; "Listen for test event" inside the Webhook panel runs only that node.

## Git and logging
- Commit and push only when the user asks. Log every change in `work-log/YYYY-Www.md`.
