# Learnings: inbound demo-to-deal build (2026-11-25 to 2026-11-27)

What broke or surprised us while building [inbound-system.md](../../context/docs/inbound-system.md), and what to do next time.

| What happened | Why | Do next time |
|---|---|---|
| Every lead came back "Needs review: No company data found" | The Clay table was on Manual, so `Enrich company` never ran; only the HubSpot write-back column was run by hand | Turn auto-run on for any table fed by a webhook, then test with one real submission |
| ICP Fit could never return Meets criteria | Clay's formula helper rewrote the formula to read `hq_country` from the webhook (a field the form never sends) and compared lowercase text to "Nigeria" | After using the formula helper, read the formula: it must use the enriched columns (Name, Country), not `{{Webhook}}` fields that don't exist |
| Gmail leads were enriched as "gmail.com" | `Personal Email?` is stored as the text "true"/"false"; `=== true` never matched | Compare Clay booleans as text: `String({{Personal Email?}}) === "true"` |
| Editing a formula didn't change existing rows at first | Existing cells kept the old value until the formula was saved again | Re-save the formula (or re-run the column) and re-read a row before trusting the result |
| Paystack failed the Nigeria rule | Clay's company data lists its HQ as the US | Treat enrichment HQ as a hint; consider a fallback on the form's Country field |
| Deal amounts needed a Duplo decision | The guide's naira amounts are illustrative for PaidHR; Duplo publishes only USD tiers | Record the amount as a builder decision (Small = NGN 1,000,000 here), keep it out of copy, and revisit with real deal data |
| HubSpot's official MCP connector can't build forms or workflows | Its tools cover CRM records, properties, segments and content only | Build workflows by hand, through the Automation API (v4, beta) with a private app token, or in the browser |
