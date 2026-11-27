# Duplo inbound system: demo request to deal

Status: v1 built and tested in HubSpot and Clay, 2026-11-25 to 2026-11-27 (Treford Week 3 build). Test portal, test records only.
Companion to [gtm-system.md](gtm-system.md) (outbound). Outbound replies that book a demo enter this same lifecycle and pipeline at SQL.

Items marked **TO CONFIRM** were not visible from the repo; check them in HubSpot and update this file.

## The flow at a glance

```
Demo form (HubSpot)
  -> contact created, Lifecycle = Lead
  -> Workflow 1 sends the record to Clay (webhook)
  -> Clay checks the company and writes ICP fit + ICP reason back to the contact
  -> Workflow 1 branches on ICP fit
       Meets criteria        -> MQL, owner, call task, internal notification
       Doesn't meet criteria -> stays Lead, Lead status = Unqualified
       Needs review          -> no action, lands in the Needs review segment for a person
  -> sales sets SQL after a good discovery call
  -> Workflow 2 (SQL -> deal): branches on company size
       Small / Mid / Large            -> deal at Discovery held, owned by the contact owner
       Unknown or outside the range   -> no deal; task "Confirm deal amount" for the contact owner
     then sets the associated company's Lifecycle = Opportunity (HubSpot syncs it to the contact)
  -> deal moves through the pipeline -> Customer on closed won
```

## 1. The rule, written before the build

The ICP check runs in Clay (column `ICP Fit`) and is based on `context/icp/icp.md`, section 1 and "Not a fit".

| Verdict | Rule | Source |
|---|---|---|
| Needs review | Personal email (Gmail, Yahoo, Outlook, iCloud and similar), or Clay finds no company name or no HQ country | Can't check a company we can't identify |
| Meets criteria | Company HQ country is Nigeria or South Africa (NG, ZA) | `icp.md`: "Nigeria first. South Africa second" |
| Doesn't meet criteria | HQ anywhere else | `icp.md` Not a fit: "Businesses outside Nigeria and South Africa" |

No headcount floor: `icp.md` gives none, and the W3 outbound spec made the same call on 2026-11-17. Headcount is still written to HubSpot for deal sizing. The PaidHR template rule (Nigeria, Kenya or Ghana; 10 to 1,000 staff; industry exclusions) was **not** used.

Known limit: Clay's company data lists Paystack's HQ as the US, so a Lagos-run company registered abroad fails. A fallback on the form's Country field is a possible v2 change (not built).

## 2. Lifecycle stages: what must be true, and what moves it

| Stage | What must be true | Moved by |
|---|---|---|
| Lead | A person submitted the demo form (or arrived by import or Clay) | Form submission |
| MQL | Business email, company Meets criteria, asked for a demo | **Workflow 1** (automatic, on ICP fit) |
| SQL | Sales confirms a real need, the right people and a next step | A person (sales), by hand. This is Workflow 2's trigger |
| Opportunity | A deal exists in the pipeline | **Workflow 2** (Edit record: Lifecycle stage on associated companies = Opportunity; the contact followed on the Afriskaut test) |
| Customer | Deal closed won | Deal stage |

## 3. Pipeline

Deals are created at **Discovery held** (seen on the Afriskaut deal, 2026-11-26). TO CONFIRM: the pipeline name and win % per stage. Stage entry rules (from the Week 3 template, adapted to Duplo):

| Stage | Move here when the buyer... |
|---|---|
| Discovery held | Talked through their finance-operations pain |
| Scope validation | Confirmed entities, payment volume and who decides |
| Negotiation and pricing | Is reviewing a proposal |
| Contracting | Agreed terms; contract out for signature |
| Closed won / Closed lost | Signed / said no or went quiet (record the reason) |

Deal amount: Workflow 2 branches on the associated company's Number of employees into **Small, Mid, Large, and Unknown or outside the range**. Small branch amount: **NGN 1,000,000**, set by the builder for the Duplo workflow (decision 2026-11-27; the Afriskaut deal got it). TO CONFIRM: the Mid and Large amounts. These are planning figures for the test build, **not published Duplo prices**: Duplo publishes Premium Tier 1 at $50 a month and Premium Tier 2 at $100 a month, and Enterprise is "Request a Quote" ([tryduplo.com/pricing](https://www.tryduplo.com/pricing), see `context/docs/research/company.md`). Don't quote these amounts in copy.

Known issue: the deal name is `[Company Name (enrolled contact)] . Duplo`. The Afriskaut contact had no Company name, so its deal is named ". Duplo". The form asks for company name, so new submissions should fill it; a safer token is the associated company's Name (written by Clay).

## 4. Ownership: owner, task, due date

| Step | Owner | Task | Due |
|---|---|---|---|
| Workflow 1, Meets criteria | Contact owner: "Rotate contact to 1 owner" (the builder). Afriskaut: owner set | "Call [First name] about their Duplo demo", assigned to the contact owner. Internal email "New MQL: [First name], [Company name]" to the builder | TO CONFIRM (template: 1 business day) |
| Workflow 2, Small / Mid / Large | Deal owner = contact owner | No new task: the Workflow 1 call task is the next action | |
| Workflow 2, Unknown or outside the range | Contact owner | "Confirm deal amount" | TO CONFIRM |
| Needs review | A person working the Needs review segment | Decide fit by hand | No SLA yet (TO DECIDE) |

## 5. Build

**HubSpot**
- Contact properties `icp_fit` (dropdown: Meets criteria, Doesn't meet criteria, Needs review) and `icp_reason` (text). The dropdown text must match Clay's output letter for letter.
- Demo form: first name, last name, company name, email (required), country, website.
Workflows, from the HubSpot workflows export of 2026-11-26 (both contact-based, filter-criteria trigger, published, re-enrolment off, built in the workflows app by the builder):

| Workflow (name in HubSpot) | Created | Actions, in the export's words | Enrolled |
|---|---|---|---|
| Duplo ( Demo request → MQL) | 2026-11-25 | Send a webhook; Delay (until an event happens); Branch: One property or action output; Edit record; Rotate record to owner; Create task; Send internal email notification | 12 (11 test submissions plus Afriskaut) |
| Duplo · SQL → deal. | 2026-11-26 | Branch: AND/OR logic; Create record; Create task; Edit record | 1 (Afriskaut) |

Workflow 1, step by step (from the canvas, 2026-11-27):
1. Trigger: Lifecycle stage is any of Lead AND Form submission has filled out Duplo Demo Request. Re-enrol off.
2. Send a webhook: POST to the Clay table's webhook.
3. Delay up to 10 minutes until a property value changes (ICP fit).
4. Branch on whether the delay's event happened. Not met: end (the contact stays Lead with no verdict; check the Clay row).
5. Branch on ICP fit:
   - Meets criteria: set Lifecycle Stage = Marketing Qualified Lead; rotate contact to 1 owner; create task "Call [First name] about their Duplo demo" for the contact owner; send internal email "New MQL: [First name], [Company name]".
   - Doesn't meet criteria: set Lead Status = Unqualified.
   - Needs review, or none met: end (the Needs review segment picks these up).

Workflow 2, step by step:
1. Trigger: Lifecycle stage is any of Sales Qualified Lead. Re-enrol off.
2. Branch, checked in order: Small, Mid, Large, Unknown or outside the range (associated company's Number of employees, written by Clay).
3. Small, Mid, Large: create deal `[Company Name] . Duplo`, assigned to the contact owner, at Discovery held.
4. Unknown or outside the range: create task "Confirm deal amount" for the contact owner (no deal).
5. Every branch: set Lifecycle Stage on associated companies = Opportunity.

Notes on Workflow 2:
- Lifecycle is set on the company, not the contact. On the Afriskaut test the contact still moved to Opportunity (HubSpot's company-to-contact lifecycle sync). A contact with no associated company would not move; setting the enrolled contact's Lifecycle Stage directly is safer.
- The Unknown branch also sets Opportunity although no deal exists, which breaks the "Opportunity = a deal exists" rule in section 2. Better: leave lifecycle at SQL in that branch until the amount is confirmed and the deal is created.
- The Clay webhook URL lives only in Workflow 1. Keep it out of this repo (public): anyone with it can post rows into the table.
- Needs review segment (ICP fit is Needs review).

**Clay**: table `Demo Form: ICP Fit Check`, auto-run on.

| Column | What it does |
|---|---|
| Webhook | Receives the record from HubSpot |
| Email, HubSpot Record ID | Read from the webhook (`hs_object_id`, falling back to `objectId`, `vid`) |
| Personal Email? | Flags personal mail providers. Stored as text "true"/"false", so compare with `String(...) === "true"` |
| Company Domain | Website if sent, else the email domain; blank for personal emails |
| Enrich company | Finds the company from the domain. The only paid column, 0.5 credits a row |
| Name, Employee Count, Industry, Country | From Enrich company |
| ICP Fit, ICP Reason | The rule in section 1, plus a one-line reason |
| Employee Band | Maps headcount to HubSpot's Number of Employees options (1-5 ... 1000+) |
| HubSpot Update Contact | Writes ICP fit, ICP reason, Number of Employees |
| HubSpot Lookup Company, HubSpot Company ID | Finds the HubSpot company by domain (skipped for personal emails) |
| HubSpot Update Company | Writes employee count and country |

## 6. Test evidence (2026-11-26 and 2026-11-27)

| Test | Record | Clay verdict | HubSpot result |
|---|---|---|---|
| Should qualify | Afriskaut (the builder's own work email) | Meets criteria: "HQ in NG (Duplo market), Spectator Sports, 20 staff" | Lead to MQL by Workflow 1. Set to SQL by hand 2026-11-26 4:15 PM. At 6:42 PM Workflow 2 created the deal (Discovery held, NGN 1,000,000, Small branch) and moved the contact to Opportunity. Contact owner set; call task from Workflow 1. Timeline shows "created by Workflow" and "moved to Discovery held by Workflow" |
| Should not qualify | test contact at safaricom.co.ke | Doesn't meet criteria: "HQ in KE, outside Duplo markets" | Workflow 1's Doesn't meet branch sets Lead Status = Unqualified; lifecycle stays Lead (TO CONFIRM on the record) |
| Needs review | test contact on gmail.com | Needs review: "Personal email, no company to check" | No action; in the Needs review segment |

Batch test: 11 test submissions (invented names, `test.` email prefix, real company domains), 2026-11-26. Clay results: Meets criteria 7 including Afriskaut (Dangote, Jumia Nigeria, Cowrywise, Chowdeck, Yoco, Takealot), Doesn't meet 4 (Paystack, Safaricom, Hubtel, Fawry), Needs review 1. Delete the `test.` contacts before real use.

Cost: about 0.5 Clay credits per demo request with a business email. HubSpot workflows and the webhook action are included in the portal's plan (Send a webhook needs Operations Hub Professional).

## 7. Open decisions

1. Owner assignment rule for real use (round robin, by segment, or one inbound owner).
2. SLA for the Needs review segment.
3. Whether the form's Country should rescue companies Clay places outside Nigeria and South Africa (the Paystack case).
4. Deal amounts for real use: Small is NGN 1,000,000 by builder decision; confirm Mid and Large, and whether to tie them to Duplo's tiers (section 3).
5. Workflow 2 fixes: set the contact's lifecycle directly, and keep Unknown-branch contacts at SQL until a deal exists (section 5).
6. Whether South Africa stays in the inbound rule while outbound W3 is Nigeria only (`icp.md` open question).
