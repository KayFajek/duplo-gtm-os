# Workflow: how leads and replies move

The outbound motion end to end is in `gtm-system.md`; inbound demo requests are in `inbound-system.md`. This file holds the routing rules that run in n8n. Workflow files and wireframe cards: `n8n/`.

## n8n: Clay to Sheet (Week 4, live since 2026-12-04)
- **Trigger:** a Clay HTTP API column on the W3 People table posts each ICP-fit row (`Fit Score` not empty) to the n8n webhook `clay-leads`.
- **Routing rule:** a fit score of 70 or higher is hot, lower is other, and a row missing its fit score or company, or whose email has no @ (Clay sends "none" when there is no work email), goes to review without a guessed score.
- **Each route:** hot, other and review each append one row to the Leads tab of "n8n Week 4 Reply Triage", with `route` and a short `reasons`. Repeat rows are dropped.
- **First live run (2026-12-04):** all 20 ICP-fit rows sent (Clay status 200 on 20 of 20); expected split 3 hot, 3 other, 14 review (no work email).
- **Fit score:** Clay formula from persona, persona rank, segment, foreign-currency mentions and hiring volume (weights in `n8n/wireframe.md`, Card 2).

## n8n: reply triage (live since 2026-12-02)
- **Trigger:** a reply posted to the webhook `duplo-reply` (today by test; later the sequencer, TO DECIDE).
- **Routing rule:** Claude Haiku classifies the reply; interested or unsubscribe only at confidence 0.7 or higher, everything else (including empty replies and missing emails, from v2) goes to review.
- **Each route:** interested goes to the Interested tab, Slack `#replies` and a HubSpot contact; unsubscribe goes to the Suppression tab; review goes to the Review tab and Slack `#replies`.
