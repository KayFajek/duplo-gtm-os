# Architecture: how the tools connect

Tool roles are in the root `CLAUDE.md` (Tools). The full outbound flow is in `gtm-system.md`.

Lead flow (live 2026-12-04): Clay W3 People, then n8n `Duplo · Leads · Clay to Sheet`, then the Leads tab of the Google Sheet.

| From | To | How | What moves |
|---|---|---|---|
| Clay (W3 People table) | n8n `Duplo · Leads · Clay to Sheet` | Clay HTTP API column, POST JSON to webhook `clay-leads` | One ICP-fit person per call: name, title, company, email, LinkedIn, fit score |
| n8n `Duplo · Leads · Clay to Sheet` | Google Sheets "n8n Week 4 Reply Triage", tab Leads | Google Sheets node, append | One row per person with route (hot, other, review) and reasons |
| Sequencer (TO DECIDE; tests by curl today) | n8n `Duplo · Replies · AI classify and route` | POST JSON to webhook `duplo-reply` | One reply: first_name, email, company, reply |
| n8n reply triage | Anthropic | Anthropic Chat Model (`claude-haiku-5-5`) | Reply text in; category, confidence, reason out |
| n8n reply triage | Google Sheets, same file, tabs Interested, Suppression, Review | Google Sheets node, append | One row per reply |
| n8n reply triage | Slack `#replies` | Slack node | Interested and needs-review alerts |
| n8n reply triage | HubSpot | HubSpot node, contact create or update by email | Interested contacts |
| Any n8n workflow (failure) | Slack `#replies` | `Duplo · Ops · Error alerts` (Error Trigger) | Workflow, node, error, execution link |

No credentials, sheet IDs or webhook URLs are stored in the repo; they live in n8n and Clay.
