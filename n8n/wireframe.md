# Wireframe cards: map it before you build it

Fill a card before any n8n build. If the process can't be explained here, it can't be built well. Spend the time on "If it fails" and "Done means": they are the rows people skip.

How to use:
1. Copy the blank card below, fill it in (or photograph a paper card and ask Claude Code to transcribe it).
2. Ask someone to find the missing failure path.
3. Give it to Claude Code: *"Read n8n/wireframe.md, card <name>. Before you build anything, tell me what is missing, unclear or risky. Ask me questions. Do not build until I say go."*
4. When the workflow is built, test it against "Done means".

---

## Blank card

| Field | Your answer | Ask yourself |
|---|---|---|
| Trigger | | What starts this? A form, a Clay row, a schedule, a reply? |
| Input | | Exactly which fields arrive, with their exact names? |
| Steps | | What happens to the data, in order? |
| Branches | | Where does it split, and on what rule? |
| Output | | Where does each branch end up? A Sheet, a chat app, a CRM? |
| If it fails | | What happens when a field is empty, a tool is down, or it runs twice? |
| Done means | | What 3 to 5 test cases prove it works? |

---

## Card 1: Duplo · Replies · AI classify and route (live)

Filled in by Claude Code from the built workflow, 2026-12-03. Reviewed with the user the same day; gaps 1 to 5 fixed in `duplo-replies-ai-v2.json` (see "Changes in v2"). Lines marked **GAP** are still open; **CONFIRM** needs the user's answer.

| Field | Answer |
|---|---|
| Trigger | POST to webhook `duplo-reply`. Today: test replies sent by curl. Later: the sequencer's reply webhook (Instantly or PlusVibe, TO DECIDE) |
| Input | JSON body: `first_name`, `email`, `company`, `reply` (all text). **CONFIRM** the sequencer's real field names once it is chosen |
| Steps | 1. Claude Haiku (`claude-haiku-5-5`) reads the reply and returns JSON: category, confidence (0 to 1), reason. 2. Set route parses it. 3. Switch on route |
| Branches | Interested: category interested and confidence 0.7 or more. Unsubscribe: category unsubscribe and confidence 0.7 or more. Review: everything else (not_now, referral, other, low confidence, unreadable answer, model error) |
| Output | Interested: Interested tab, Slack `#replies`, HubSpot contact create or update. Unsubscribe: Suppression tab. Review: Review tab, Slack `#replies`. Sheet: "n8n Week 4 Reply Triage" |
| If it fails | Empty reply or missing email: straight to Review with the reason, no AI or HubSpot call. Same email and reply already seen: dropped (production runs only). Model error or unreadable answer: Review with the reason. HubSpot error: Sheets and Slack still run. Sheets, Slack, HubSpot and AI calls retry 3 times, 5 seconds apart; a run that still fails posts to `#replies` through `Duplo · Ops · Error alerts`. Rows arriving together don't overwrite each other (Minimise API Calls). **GAP** anyone with the webhook URL can post: add header auth once the sequencer is chosen. **GAP** if Slack itself is down, the error alert is lost too |
| Done means | 1. The 6 test replies land as expected: Adaeze Interested; Tunde Suppression; Ifeoma, Folake and Bisi Review; Emeka Interested. 2. An empty reply lands in Review with "Empty reply." 3. The same reply sent twice to the active copy gives one row. 4. With a wrong HubSpot key, the Sheet row and Slack post still happen. 5. 3 replies sent within a second all appear as separate rows |

Changes in v2 (`duplo-replies-ai-v2.json`): new nodes Drop repeat replies (Remove Duplicates, key email + reply), Has reply and email? (If), Missing data to review (Edit Fields); Slack posts use the Slack node to `#replies` instead of a webhook URL; retries on every external call; Set route reads from the If node. New file `duplo-error-alerts.json`.

---

## Card 2: Duplo · Leads · Clay to Sheet (Week 4 build)

Filled in 2026-12-03 from the user's Week 4 Build Brief and answers. Built as `clay-to-sheet.json`; live since 2026-12-04. Done means 1 to 5 passed: the three curl test rows routed correctly, and all 20 Clay rows sent (Clay status 200 on 20 of 20; expected split 3 hot, 3 other, 14 review).

| Field | Answer |
|---|---|
| Trigger | Clay HTTP API column on the W3 People table POSTs one row to webhook `clay-leads`. It runs only on rows where `Fit Score` is not empty (the 20 ICP-fit rows, `Ready to Contact?` = true) |
| Input | JSON body: `first_name`, `last_name`, `job_title`, `company`, `email` (from the `Email for n8n` column: the work email, or "none"), `linkedin_url` (text) and `fit_score` (number, no quotes). Clay will not send a row with an empty input |
| Steps | 1. Drop a person already logged by an earlier run. 2. Check fit_score is a number from 0 to 100, email contains @ and company is filled. 3. Check the score against 70 |
| Branches | Hot: fit_score 70 or higher. Other: below 70. Review: fit_score, email or company missing or invalid (no score is guessed) |
| Output | Each branch appends one row to the Leads tab of "n8n Week 4 Reply Triage": the 7 fields plus `route` and `reasons` |
| If it fails | Missing or omitted field: review with the missing field named. Score as text ("85"): read as 85. Score outside 0 to 100 or not a number: review. Runs twice: dropped (active workflow only; key is LinkedIn URL, else email, else name and company). Sheets down: 3 retries, then `Duplo · Ops · Error alerts` posts to `#replies`. **GAP** anyone with the webhook URL can post |
| Done means | 1. Score 85 lands as hot. 2. Score 40 lands as other. 3. Empty email lands as review ("Missing or invalid: email"). 4. 5 real Clay rows reach the Leads tab through the active workflow. 5. The 20 rows split 3 hot, 3 other, 14 review (from the scores and emails in Clay on 2026-12-03) |

Fit Score (Clay formula on People, added 2026-12-03, free): blank unless `Ready to Contact?`. Persona: economic_buyer 40, champion 30, ceo_fallback 15. Persona Rank: 1 = 15, 2 = 10, 3 = 5. Segment (icp.md evidence order): S1 25, S2 or S3 20, S4 10. Mentions FX: 10. Hiring Volume team_growing: 10. Weights are a builder decision, not a Duplo fact.
