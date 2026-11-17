# W3: Finance, AP and tax hiring (workflow spec)

**Status:** COPY-APPROVED 2026-11-12 (E1, E2, E3, DM1, DM2, plus the full-sequence review revisions). Structure approved 2026-11-12 and amended the same day to add `{{social_proof_s1}}` and `{{social_proof_s3}}`. Clay-readiness amendments and build-guide fixes 2026-11-17 (see "Amendments" at the end); copy unchanged. Sequencer export pending.

This is workflow C from the 2026-11-12 proposal, built on signal U2 (tracker row W3 in `context/icp/signal-matrix.md`).

Inputs:
- `context/icp/icp.md`, `context/icp/personas.md`, `context/icp/signal-matrix.md`
- `context/docs/gtm-system.md`, `context/docs/research/`
- `knowledge-base/playbooks/workflow-anatomy.md`, `signal-matrix-framework.md`

Flags:
- Facts source: `context/messaging/facts.md` (created 2026-11-12). Positioning: `context/positioning/` (created 2026-11-12).
- Nigerian coverage of Clay enrichment, Find People and the email providers is untested. Run the 20-company test before scaling past the demo table.
- Regexes in this spec are written for Clay formulas (JavaScript). In Markdown tables, `\|` means a plain `|` in the formula. Case-insensitive (`/i`) unless marked "case-sensitive".

Labels: INFERRED = not supported by the research. TO DECIDE = an open choice, tracked in `gtm-system.md` "Decisions still open".

---

## 1. Mother intent (trigger) [ENGINE]

A Nigerian company in an active Duplo segment has posted a finance, accounts payable, treasury or tax/VAT job in the last 90 days.

Catalog match: "Hiring specific roles" (`workflow-anatomy.md`). Signal U2 (`signal-matrix.md`).

---

## 2. Inclusion / exclusion [ICP]

### Include

| Box | Rule | Source |
|---|---|---|
| Geo | Job location in Nigeria, and the company operates in Nigeria. Post level: the location names Nigeria or a Nigerian state or city, OR it says only remote, hybrid or nothing and the post comes from Jobberman or MyJobMag (both Nigerian boards). Company level: at least one qualifying post names a Nigerian location, OR enriched HQ country = Nigeria. A company whose only posts are remote and whose HQ is outside Nigeria is out | `icp.md` (South Africa is out in v1); remote rule decided 2026-11-17 |
| Segment | S1 FMCG and distribution, S2 multi-location QSR and retail, S3 logistics, ports and manufacturing, S4 B2B services and SaaS | `signal-matrix.md` Matrix 1 |
| Fit evidence | At least one pattern from `icp.md` section 3B:<br>- multi-location: Places count of 10 or more (signal 4), or `mentions_locations = true`<br>- foreign-currency flows: `mentions_fx = true` (signal 5)<br>**S2 must have multi-location evidence.** Foreign-currency evidence alone does not admit an S2 company, because cells 2, 6 and 10 talk about stores.<br>Turnover (₦1bn or more) is not built in v1: there is no source Clay can reach for it (`icp.md` open questions) | `icp.md` sections 3B and 5 |
| Size | No headcount floor in v1 (decided 2026-11-17). Fit evidence does the filtering. Headcount is kept as a field, not a gate | User decision; `icp.md` gives no floor |
| Trigger | Job title matches a finance role family (signal 2), posted within 90 days | `gtm-system.md` step 1 |
| Recipient | **Champion** and **economic buyer**, classified by the title regexes in "Persona title match" below.<br>CEO, Founder or Managing Director is the economic buyer **only when no CFO, Head of Finance, Finance Director or Financial Controller is found** at the company (decided 2026-11-17).<br>Never the person in the vacant role: exclude anyone whose cleaned title equals the cleaned `role_title`.<br>Up to one person per persona, picked by the rank in "Persona title match" below.<br>**Still employed:** before any email lookup, each chosen recipient is re-checked (see Sources, "Still employed"). Only `YES` is contacted; on `NO` the next-ranked candidate is chosen and checked. The influencer is out of v1 | `personas.md`; `gtm-system.md` step 6; rank and still-employed check added 2026-11-17 |

### Persona title match

| Persona | Title regex (person's current title) | Source |
|---|---|---|
| Economic buyer | `\bCFO\b\|chief financial officer\|head of finance\|finance director\|director,? (of )?finance\|financial controller\|\bVP,? finance` | `personas.md` |
| Economic buyer (fallback only) | `\bCEO\b\|chief executive\|founder\|managing director` | `personas.md`; used only if no row above matches |
| Champion | `operations (lead\|manager\|associate)\|finance operations\|treasury (manager\|analyst\|lead)\|head of treasury\|accounts payable (lead\|manager\|supervisor\|officer)\|\bAP ([Ll]ead\|[Mm]anager\|[Oo]fficer)\|head of accounts\|finance manager` (the `\bAP (...)` part is a separate case-sensitive test, so "AP" must be capitals; everything else is case-insensitive) | `personas.md` (testimonial titles plus INFERRED AP titles) |

Output: `recipient_persona` = `economic_buyer` / `champion` / none. "None" rows are dropped. Economic buyer wins if a title matches both.

**Rank (when two people match one persona at the same company).** Lowest rank wins. On a tie, take the first person the search returned.

| Persona | Rank 1 | Rank 2 | Rank 3 | Rank 4 |
|---|---|---|---|---|
| Economic buyer | `\bCFO\b\|chief financial officer` | `finance director\|director,? (of )?finance\|head of finance\|\bVP,? finance` | `financial controller` | |
| Economic buyer (fallback) | `\bCEO\b\|chief executive` | `managing director` | `founder` | |
| Champion | `treasury` | `accounts payable\|\bAP ([Ll]ead\|[Mm]anager\|[Oo]fficer)` (AP case-sensitive) | `finance operations\|head of accounts\|finance manager` | `operations (lead\|manager\|associate)` |

Why this order (INFERRED): for the economic buyer, the most senior finance title owns the budget. For the champion, the titles closest to the payables, treasury and tax work in the trigger come first, and general operations titles come last because they are often not finance roles.

### Exclude

| Who | Why | How Clay reads it |
|---|---|---|
| Banks, microfinance banks, insurers, fintechs (S5) | Banks are a Duplo channel and also compete with it (`competitors.md`). S5 is on hold in v1 | Segment classifier (signal 3) = S5 |
| Recruiters, staffing agencies, "confidential client" posts | The real employer can't be identified | Formula on the trigger row, before any paid column: employer name matches `confidential\|recruit\|staffing\|talent\|HR (services\|solutions\|consult)\|outsourc\|manpower`, OR enriched industry = Staffing and Recruiting / Human Resources Services. Classifier also returns `excluded` for these |
| Accounting, audit and tax-advisory firms | They hire tax and finance staff for client work, not for their own finance function. Without this, they flood cell 4 | Formula: enriched industry = Accounting, OR company name matches `\b(KPMG\|Deloitte\|PwC\|PricewaterhouseCoopers\|EY\|Ernst\|Andersen\|BDO\|Grant Thornton\|Mazars\|Forvis\|Baker Tilly\|Crowe\|RSM\|SIAO\|Chartered Accountants)\b`. Classifier also returns `excluded` for them |
| Duplo customers, open deals, companies contacted in the last 90 days | HubSpot is the source of truth (`gtm-system.md` step 2). Suppression window: 90 days, decided 2026-11-17 | HubSpot company lookup, matched on `domain`. Blocked if any of: `lifecyclestage` = `customer`; `hs_num_open_deals` > 0; `notes_last_contacted` within 90 days. These are HubSpot's standard company properties, not custom ones. If the portal has no `hs_num_open_deals`, use `num_associated_deals` > 0 and check those deals by hand during the test. A company HubSpot doesn't know is not blocked |
| Competitors: Bujeti, Flex Finance, Paystack, Moniepoint, accredited e-invoicing providers (SI/APP): Interswitch, Redtech, DigiTax, Afri Invoice, Pillarcraft, Pronalytics, Remita | `context/positioning/competitors.md` | Lookup on domain against an Exclusions table built from `competitors.md` (competitors and the SI/APP providers) and the named customers in `case-studies.md` |
| Government and public-sector employers | Not in the ICP (INFERRED) | Formula: enriched industry = Government Administration, OR name matches `\b(ministry\|federal\|state government\|commission\|authority\|local government)\b` (not "agency": that would catch agencies like Prunet Digital). Classifier also returns `excluded` |
| Companies the segment classifier marks S5, `excluded` or `unclear` | Routing needs one of S1 to S4 | Signal 3 |
| No fit evidence: no multi-location and no foreign-currency evidence (or an S2 without multi-location evidence) | `icp.md` priority rules: Fail "no evidence" | Formula on signals 4 and 5 |

---

## 3. Sources [ENGINE]

| Purpose | Source | Tool |
|---|---|---|
| Trigger | Jobberman, accounting, auditing and finance category | Apify Jobberman scraper, run weekly by n8n into a Clay webhook table |
| Trigger | MyJobMag (Nigeria, finance field) | Apify MyJobMag scraper, same pipe |
| Trigger (backup) | LinkedIn Jobs | Clay "Find Jobs" (Nigerian coverage untested) |
| Domain | Employer name, resolved to a domain **once per employer**, not once per post | An Employers table, deduped on `employer_key` (the employer name cleaned as `company_name` in section 6, lowercased). Order: (1) Clay's company-name-to-domain enrichment; (2) Claygent only when (1) returns nothing or a company whose name doesn't match the employer. Claygent returns `high` / `low` / `none` confidence. Only `high` (or a domain from step 1 whose enriched name matches the employer) goes on. `low` goes to a manual review view and is never sent until someone confirms the domain. Posts look the domain up from the Employers table by `employer_key` |
| Firmographics | Industry, headcount, country | Clay company enrichment |
| Segment | Hard-enum classifier | Clay Use AI column, built with `/prompt-builder` |
| Outlet count (S2 only) | Google Places API, Text Search, query `{{company_name}} Nigeria` | Clay HTTP. One call returns up to 20 results, which is enough for the 10-or-more test. Count only results whose name contains the normalised company name, or whose website matches the company domain (same-name businesses otherwise inflate the count) |
| Turnover | None in v1 | Not built (no source Clay can reach) |
| Relationship check | Customer, open deal, last contacted within 90 days | HubSpot lookup on domain |
| People | Champion and economic buyer | Clay Find People plus Claygent, into one shared People table |
| Still employed | Chosen recipients only (up to 2 per company) | Clay Enrich Person on the LinkedIn URL, then a formula: `YES` if the current role's company domain equals the company domain (or its company name matches `company_name`) and has no end date; `NO` if the current role is at another company; `REVIEW` if the enrichment returns no current role. Gate requires exactly `YES`. `REVIEW` rows go to a review view |
| Email | Waterfall: Prospeo, Icypeas, Leadmagic, Findymail, then Bounceban validation | Clay waterfall (PLAYBOOK; providers TO DECIDE after the 20-company coverage test). Everything up to Find People can be built first |

### Trigger table rules (n8n before the Clay webhook)

- **Dedupe key:** the job post URL. A post re-scraped in a later weekly run updates its row instead of adding a new one.
- **Posted date:** both boards show relative dates ("3 days ago", "2 weeks ago"). n8n converts them to an ISO date at scrape time: scrape date minus the stated days, weeks x 7 or months x 30. If the date can't be parsed, the row is held, not sent.
- **Fields sent:** job URL, source board, employer name, job title, job description, location, posted date (ISO), scrape date.

---

## 4. Signals table [ENGINE]

| # | Signal | Role | How it's read | Output |
|---|---|---|---|---|
| 1 | Finance-role job post in Nigeria, last 90 days | trigger | Boolean. All three must be true:<br>- the title matches any role-family regex (signal 2)<br>- the location contains Nigeria or a Nigerian state or city, OR it says only remote, hybrid or nothing and the source board is Jobberman or MyJobMag (then the company-level Geo check in section 2 applies)<br>- the post is 90 days old or less | true / false |
| 2 | Role family | router | Regex. The first match wins, in this order:<br>1. **Tax and e-invoicing:** title `\btax\b\|\bVAT\b\|\bWHT\b\|e-?invoic`, OR description `e-?invoic\|\bNRS\b\|Merchant Buyer Solution`. Bare "compliance" is not used: "Compliance Officer" is usually AML or regulatory work<br>2. **Payables and treasury:** title `accounts? payables?\|\bpayables\b\|treasury\|cash management\|disbursements?\|reconciliation`, OR title matches `\bAP\b` (case-sensitive)<br>3. **Finance build-out:** title `accountant\|accounts? (officer\|assistant\|executive\|supervisor\|clerk)\|head of accounts\|finance (officer\|manager\|analyst\|executive\|director\|lead)\|financial (controller\|analyst\|accountant)\|head of finance\|\bCFO\b\|finance (and\|&) admin\|bookkeeper\|accounts? receivables?\|credit control(ler)?`, OR title matches `\bAR\b` (case-sensitive)<br>Receivables and credit control sit in build-out, not payables: the payables copy is about paying suppliers, while the build-out angles (collections in cell 9) fit a receivables hire | enum: `tax_einvoicing` / `payables_treasury` / `finance_buildout` |
| 3 | Segment | router | Use AI classifier on industry and company description. Hard enum. Returns `excluded` for staffing and recruitment firms, accounting, audit and tax-advisory firms, and government bodies. S5, `excluded` and `unclear` are dropped. Runs only after the cheap formula exclusions pass | enum: S1 / S2 / S3 / S4 / S5 / excluded / unclear |
| 4 | Multi-location | context-clause (also an inclusion gate; required for S2; never routes) | Count of outlets from Google Places (S2, filtered as in Sources). Regex on the job description: `\b(branch(es)?\|outlets\|depots\|regions\|regional offices)\b\|\bstores\b(?! (officer\|keeper\|ledger\|account))\|multiple locations\|across (all )?(our )?(\w+ )?locations` | Clusters: unknown / under 10 / 10 or more. Boolean `mentions_locations`. Copy mentions locations only if the cluster is "10 or more" or `mentions_locations` is true |
| 5 | Foreign-currency flows | context-clause (also an inclusion gate; never routes) | Regex on the job description: `\b(USD\|FX\|forex\|foreign currenc(y\|ies)\|dollars?\|domiciliary\|Form M\|letters? of credit\|importers?\|exporters?\|imports\|exports\|import dut(y\|ies))\b\|international (suppliers\|vendors\|clients\|customers\|payments\|transfers)`. Word boundaries stop "important" matching, and bare "export" is left out so "export reports to Excel" doesn't match. Check on 30 real posts before scaling; if it still over-matches, swap in a Use AI boolean | boolean `mentions_fx` |
| 6 | Finance hiring volume | context-clause (never routes) | Clay "Lookup multiple rows" on the trigger table by company domain: count **distinct cleaned `role_title` values** that passed signal 1 within 90 days. The same role on both boards, or re-posted, counts once (dedupe key: job URL, then domain + cleaned title) | Clusters: 1 / 2 or more, labelled `single_hire` / `team_growing`. Copy gets the label only, never the raw count |

Design notes:
- Two routers, so 3 x 4 = 12 cells.
- Tax and e-invoicing wins ties. Any post that touches e-invoicing goes down the deadline-aware route.
- **Companies with several qualifying posts** (decided 2026-11-17). Routing is per company, so the posts are rolled up onto one company row:
  - `role_family`: the same tie order across all the company's qualifying posts: tax and e-invoicing if any post is, else payables and treasury if any post is, else finance build-out.
  - `role_title`: the cleaned title of the most recent qualifying post in that role family.
  - `job_posted_date`: the most recent posted date among the qualifying posts.
  - `mentions_fx` and `mentions_locations`: true if any qualifying post is true.
  - The company re-enters only through a new qualifying post after the 90-day suppression window (section 7).

---

## 5. Routing matrix with angles [ENGINE]

### Axes

- Role family: 3 (tax and e-invoicing, payables and treasury, finance build-out).
- Segment: 4 (S1 to S4).
- **3 x 4 = 12 cells.** Each included company lands in exactly one.

### Data available by cell

| Availability | Fields |
|---|---|
| Every cell | `company_name`, `role_title`, `role_family`, `segment`, `job_posted_date`, the recipient's `first_name` and `persona` |
| Some cells only | `location_count` (S2 via Google Places), `mentions_locations`, `mentions_fx`, `hiring_volume_cluster` |

- No angle depends on conditional data unless the cell says so.
- Turnover band is unknown in this workflow, so no cell may claim which e-invoicing deadline applies to the company.
- Tax cells refer only to the phased NRS rollout, using the timeline in `market.md`.

### The 12 cells

| Cell | Deterministic read | What it tells us (inferred situation) | The angle it earns |
|---|---|---|---|
| 1. Tax and e-invoicing, S1 FMCG and distribution | role_family = tax_einvoicing AND segment = S1 | They are adding tax capacity while NRS e-invoicing moves through the taxpayer bands. FMCG firms issue many invoices to distributors and retailers, and each one now needs clearance. | Clearing distributor and retailer invoices with the NRS, and matching each payment to its cleared invoice in the same system. Duplo holds both NRS licences (SI and APP) and runs collections [company]. |
| 2. Tax and e-invoicing, S2 multi-location QSR and retail | role_family = tax_einvoicing AND segment = S2 | They are adding tax capacity across a chain whose stores buy from many suppliers. As the buyer, the chain can only claim input VAT on supplier invoices that were cleared [market]. | Supplier invoices for every store arrive as cleared e-invoices and are approved and paid from one queue. Input-VAT claims then rest on compliant invoices. |
| 3. Tax and e-invoicing, S3 logistics, ports and manufacturing | role_family = tax_einvoicing AND segment = S3 | They are adding tax capacity in a business that usually runs an ERP and pays many vendors. Compliance means connecting that ERP to the NRS through an accredited SI or APP [market]. | NRS clearance straight from the ERP they already run (SAP, Oracle, Microsoft Dynamics, QuickBooks [company]) through a licensed provider, without replacing the ERP. Vendor payments run on the same platform. |
| 4. Tax and e-invoicing, S4 B2B services and SaaS | role_family = tax_einvoicing AND segment = S4 | They are adding tax capacity in a services firm that invoices corporate clients. Those clients need cleared invoices to claim input VAT [market], so invoice compliance now affects whether the firm gets paid. | Issuing NRS-compliant e-invoices to corporate clients and collecting payment in one place, without a heavy integration project ("No complex or heavy integrations to manage" [voice]). |
| 5. Payables and treasury, S1 FMCG and distribution | role_family = payables_treasury AND segment = S1 | They are staffing the money-out and cash side of a business that pays many suppliers and distributors and holds money in several banks. | Paying suppliers in bulk and seeing cash across every bank from one place ("Control cash across every bank, account and entity" [voice]), without replacing their banks or ERP [company]. |
| 6. Payables and treasury, S2 multi-location QSR and retail | role_family = payables_treasury AND segment = S2 | They are staffing vendor payments in a chain where every store generates its own vendor bills and approvals. | Vendor payments and approvals for every store run through one workflow with defined approval stages. Social proof: `{{social_proof_s2}}`. |
| 7. Payables and treasury, S3 logistics, ports and manufacturing | role_family = payables_treasury AND segment = S3 | They are staffing payouts in a business that pays many contractors, hauliers and vendors, some in foreign currency when `mentions_fx` is true. | Paying hundreds of contractors and vendors in one bulk run (up to 500 recipients [company]), reconciled automatically. When `mentions_fx` is true, local and foreign-currency payouts go in the same run. |
| 8. Payables and treasury, S4 B2B services and SaaS | role_family = payables_treasury AND segment = S4 | They are bringing in someone to run payments in a services firm where a small team pays contractors, salaries and vendors, often approving them in chat. | Moving payment approvals into a defined workflow and paying contractors and salaries by bulk upload. When `mentions_fx` is true, overseas contractors are paid from the same place. Social proof: `{{social_proof_s4}}`. |
| 9. Finance build-out, S1 FMCG and distribution | role_family = finance_buildout AND segment = S1 | They are growing the finance team in a business that collects from many retailers and distributors and has to reconcile those collections. | Retailer collections land in dedicated virtual accounts and reconcile automatically, so the new team starts on that rather than on manual matching [company]. |
| 10. Finance build-out, S2 multi-location QSR and retail | role_family = finance_buildout AND segment = S2 | They are growing the finance team in a chain where spending happens in every store. | Spend visibility across every store, with expense accounts and budgets per store or team, set up while the finance team is being built [company]. |
| 11. Finance build-out, S3 logistics, ports and manufacturing | role_family = finance_buildout AND segment = S3 | They are growing the finance team in a business with local and international payments and an ERP. | One platform for local and international payments that syncs with the ERP, so the growing team doesn't reconcile across separate bank portals [company]. |
| 12. Finance build-out, S4 B2B services and SaaS | role_family = finance_buildout AND segment = S4 | They are formalising finance in a growing services firm. A Duplo SaaS customer gave this stage's advice as "Invest in structure early." [customers] | Putting approvals, expense accounts and reconciliation in place while the finance function is being formalised. Social proof: `{{social_proof_s4}}`. |

### Same cell, two recipients

In v1, both recipients get the same copy for their cell (the approved copy has no persona variants). The economic buyer's sequence starts after the champion's (offset TO DECIDE), so the two don't land on the same day. A persona-specific framing line (day-to-day work for the champion; compliance exposure in cells 1 to 4 and cost and visibility in cells 5 to 12 for the economic buyer) is a v2 copy test.

### Niche-native check

| Cells | Result |
|---|---|
| 1 to 4 | Pass. They rest on Duplo's two NRS licences, which no spend tool in `competitors.md` is shown to hold. |
| 5 to 8 | Pass, on segment detail: distributor payments, per-store bills, haulier payouts, small-team contractor pay. |
| 9 to 12 | Weakest. Close to what Bujeti could claim. Kept in v1 because general finance posts are most of the volume. These are the first cells to cut or sharpen in the weekly review. |

### Branch coverage

- Cells 7 and 8 mention foreign currency only when `mentions_fx` is true.
- Cells 2, 6 and 10 can always mention stores, because S2 inclusion requires multi-location evidence (Places count of 10 or more, or `mentions_locations = true`). Foreign-currency evidence alone does not admit S2.
- No cell uses `location_count` or `hiring_volume_cluster` as its angle. Both are context clauses only.
- `{{social_proof_s1}}` to `{{social_proof_s4}}` come from facts.md, so every segment has a proof line. Logo-drop names (S1 and S3) prove usage only, never a result or a product.

---

## 6. Variables contract [ENGINE]

| Variable | Source field | Exists in branches |
|---|---|---|
| `{{first_name}}` | People table: person first name (Find People or Claygent) | All |
| `{{company_name}}` | Companies table: normalised company name. Formula: remove `\b(Plc\|Limited\|Ltd\.?\|Nigeria\|Nig\.?\|Holdings)\b` and trailing commas or dots, collapse spaces, trim. If the result is empty, use the enriched company name | All |
| `{{role_title}}` | Trigger table: job title, cleaned. Formula, in order: remove bracketed text `\s*[\(\[].*?[\)\]]`; remove reference codes `\b(ref\|job id\|req)\b[\s:#.-]*\w+`; cut everything after ` - `, ` \| ` or `, ` when it names a place or work mode (`Lagos\|Abuja\|Port Harcourt\|Ibadan\|Kano\|Nigeria\|remote\|hybrid\|onsite`); trim. If the result is still over 60 characters, a Use AI column shortens it to the role name only. For a company with several posts, the title of the most recent qualifying post in the company's role family (signals table, design notes) | All |
| `{{role_family}}` | Signal 2 enum | All. Routing only, never printed |
| `{{segment}}` | Signal 3 enum | All. Routing only, never printed |
| `{{recipient_persona}}` | People table: persona enum (champion / economic_buyer) from the regexes in "Persona title match" (section 2) | All. Routing only, never printed |
| `{{job_posted_date}}` | Trigger table: posted date (most recent qualifying post per company) | All. Freshness gate only, never printed |
| `{{location_count_cluster}}` | Signal 4: label from the Google Places count (`10_plus`) | S2 only, when Places returns a count of 10 or more |
| `{{mentions_locations}}` | Signal 4 boolean | All (may be false) |
| `{{mentions_fx}}` | Signal 5 boolean | All (may be false). Used by cells 7 and 8 |
| `{{hiring_volume_cluster}}` | Signal 6 label: `single_hire` / `team_growing` | All |
| `{{social_proof_s1}}` | `context/messaging/facts.md`: Heineken, logo-drop only (added 2026-11-12) | Cells 1, 5, 9 |
| `{{social_proof_s2}}` | `context/messaging/facts.md`: Eat'N'Go, approved phrasing | Cells 2, 6, 10 |
| `{{social_proof_s3}}` | `context/messaging/facts.md`: Maersk, DP World, Krones, logo-drop only (added 2026-11-12) | Cells 3, 7, 11 |
| `{{social_proof_s4}}` | `context/messaging/facts.md`: Prunet Digital, PressOne Africa | Cells 4, 8, 12 |

### Copy variables (Clay formula columns on the People table)

Each is a formula that picks one approved line from the Copy section by its routing key. Every key combination has a line, so none can be empty.

| Variable | Routing key | Source (Copy section) | Exists in branches |
|---|---|---|---|
| `{{e1l1}}` | `role_family` | Email 1, e1l1 (2 lines) | All |
| `{{e1l2}}` | cell (`role_family` + `segment`); cells 7 and 8 also `mentions_fx` | Email 1, e1l2 (14 lines) | All |
| `{{e1l3}}` | `role_family` | Email 1, e1l3 (3 lines) | All |
| `{{social_proof}}` | `segment`: S1 = `{{social_proof_s1}}`, S2 = `_s2`, S3 = `_s3`, S4 = `_s4` | Email 1, social_proof (4 lines) | All |
| `{{e2l1}}` | `role_family` | Email 2, e2l1 (3 lines) | All |
| `{{e2l2}}` | `role_family`; finance build-out also `segment` (S4 vs S1 to S3) | Email 2, e2l2 (4 lines) | All |
| `{{e3l1}}` | `role_family` | Email 3, e3l1 (3 lines) | All |
| `{{dm1_line}}` | `role_family`; finance build-out also `hiring_volume_cluster` | LinkedIn DM1 (4 lines) | All |

Set in the sequencer, not in Clay: `{{sender_signature}}` (per inbox), the Email 1 subject rotation, spintax lines and the static DM2.

Rules:
- If a field isn't delivered by the enrichment, copy can never say it.
- Raw counts, turnover figures and e-invoicing deadline dates specific to the company are not in this contract. Copy must not use them.

---

## 7. Cadence and channel [ENGINE]

**Periodicity:** always-on, weekly.
- n8n runs the Apify scrapers weekly. Job posts are high velocity (`workflow-anatomy.md` periodicity table).
- A post stays eligible for 90 days from its posted date.
- A company re-enters only with a new qualifying post, and only after the 90-day suppression window (decided 2026-11-17).

**Channel:** email and LinkedIn (`gtm-system.md` step 8).

| Item | Detail |
|---|---|
| Email | Instantly or PlusVibe (TO DECIDE). Valid, verified emails only. Catch-all policy TO DECIDE |
| LinkedIn | Tool TO DECIDE (playbook example: HeyReach). Used alone when there's no valid email |
| Sequence shape | Set in the Copy section:<br>- Email 1 on day 0; empty LinkedIn connect 1 to 2 days later<br>- Email 2 on day 3<br>- DM1 1 to 2 days after the connect is accepted; DM2 3 to 5 days after DM1, and only before Email 3<br>- Email 3 on day 10 |
| Multi-threading | Champion first. The economic buyer starts after an offset (TO DECIDE). Up to one person per persona |
| Stop rule | Any reply on any channel stops every step for that person. It then goes to reply handling (`gtm-system.md` step 9) |

**Before launch:**
1. `/campaign-qa` passes.
2. `/inbox-placement-test` passes.
3. The user approves the launch (`CLAUDE.md`: ask before sending).

---

## Definition of done

- [x] Mother intent: one sentence, signal-led, matched to the catalog
- [x] Inclusion: ICP box, trigger definition, recipient [ICP]
- [x] Exclusion: who's out and why
- [x] Sources: trigger and every enrichment
- [x] Signals table: every read is deterministic, every role is declared
- [x] Count clusters declared (signals 4 and 6; neither routes)
- [x] Routing matrix with the angle column complete (12 cells)
- [x] Branch coverage checked
- [x] Variables contract: every variable mapped to its source field
- [x] Engine/ICP markers on every section
- [x] Cadence and channel declared

## Copy

Facts source: `context/messaging/facts.md`, created 2026-11-12.
Sequence: E1 on day 0, E2 on day 3, E3 on day 10 (same thread). LinkedIn: an empty connect with E1, DM1 after acceptance, DM2 a few days later.
Signature: `{{sender_signature}}`, set per inbox.

### Email 1 (APPROVED 2026-11-12, revised after persona review)

**Subject** (static, rotated):
- `{{company_name}} finance hire`
- `finance hire at {{company_name}}`
- `{{company_name}} finance team`

**Body skeleton**
```
{{first_name}},

{{e1l1}}

{{e1l2}}

{{e1l3}}

{{social_proof}}

{Worth a look before the new hire starts?|Would it help to see it before the role is filled?|Worth a look while you're filling the role?}

{{sender_signature}}
```

**e1l1: signal line** (routed by role family; exhaustive, no fallback)
- + TAX_EINVOICING: You're hiring for the {{role_title}} role right as NRS e-invoicing is being phased in by business size.
- + PAYABLES_TREASURY or FINANCE_BUILDOUT: You're hiring for the {{role_title}} role at {{company_name}}.

**e1l2: situation line** (routed by cell)
- + Cell 1 (tax, FMCG): Once it reaches you, each invoice to your distributors and retailers will need an NRS reference number before it goes out.
- + Cell 2 (tax, retail): Across your stores, supplier invoices probably add up fast, and an invoice that isn't cleared can cost you the input VAT on it.
- + Cell 3 (tax, logistics): Part of that job is probably connecting your ERP to the NRS, which has to go through an accredited Systems Integrator or Access Point Provider.
- + Cell 4 (tax, services): If you invoice larger companies, I'd imagine they will want NRS-cleared invoices, since an invoice that isn't cleared can cost them the input VAT on it.
- + Cell 5 (payables, FMCG): My guess is whoever takes it will be paying a long list of suppliers and keeping an eye on cash across more than one bank.
- + Cell 6 (payables, retail): With each store raising its own vendor bills, I'd imagine a big part of that job is getting approvals and payments through on time.
- + Cell 7 (payables, logistics), mentions_fx = true: From the job post, some contractor and vendor payments probably go out in foreign currency too.
- + Cell 7 (payables, logistics), mentions_fx = false: I'd guess that job means paying a long list of contractors and vendors every month.
- + Cell 8 (payables, services), mentions_fx = true: From the job post, I'd guess that includes paying some contractors outside Nigeria.
- + Cell 8 (payables, services), mentions_fx = false: In a services business, I'd guess that means contractors, salaries and vendor bills, each needing someone's sign-off.
- + Cell 9 (build-out, FMCG): When you collect from lots of retailers, my guess is a big part of the new hire's week will be matching each payment to the retailer who sent it.
- + Cell 10 (build-out, retail): With spending happening in every store, I'd imagine one of the first asks of that hire is a clear view of where it goes.
- + Cell 11 (build-out, logistics): If payments go out both locally and abroad, my guess is a good share of that job is reconciling across separate bank portals.
- + Cell 12 (build-out, services): That's often the stage where a growing services business puts more structure around approvals and spend.

**e1l3: value prop** (routed by role family; locked lead-in from facts.md)
- + TAX_EINVOICING: Duplo is licensed by the NRS as both a Systems Integrator and an Access Point Provider, so invoices are cleared, paid and reconciled in one system.
- + PAYABLES_TREASURY: Duplo runs payments, spend, NRS e-invoicing and treasury on one platform, and can pay up to 500 recipients at a time.
- + FINANCE_BUILDOUT: Duplo runs payments, spend, NRS e-invoicing and treasury on one platform, so a growing finance team works from one place.

**social_proof** (routed by segment; exhaustive)
- + S1: Heineken is one of the companies on Duplo today.
- + S2: Eat'N'Go, which operates Domino's Pizza, Cold Stone Creamery and Pinkberry, runs payments and approvals for over 70 of its stores on Duplo.
- + S3: Maersk, DP World and Krones are among the 1,000+ businesses on Duplo.
- + S4: Prunet Digital, a Lagos agency, moved its approvals off WhatsApp and onto Duplo, and put it simply: "Duplo gave us our time back."

**Assembled sample** (cell 6; "Accounts Payable Officer" is an example value)
```
Subject: {{company_name}} finance hire

{{first_name}},

You're hiring for the Accounts Payable Officer role at {{company_name}}.

With each store raising its own vendor bills, I'd imagine a big part of that job is getting approvals and payments through on time.

Duplo runs payments, spend, NRS e-invoicing and treasury on one platform, and can pay up to 500 recipients at a time.

Eat'N'Go, which operates Domino's Pizza, Cold Stone Creamery and Pinkberry, runs payments and approvals for over 70 of its stores on Duplo.

Worth a look before the new hire starts?

{{sender_signature}}
```

### Email 2 (APPROVED 2026-11-12)

Day 3, same thread. **Subject:** `Re:` plus the Email 1 subject, unchanged.

**Body skeleton**
```
{{first_name}},

{{e2l1}}

{{e2l2}}

{Open to a short walkthrough?|Would a quick walkthrough be useful?|Worth a short walkthrough next week?}

{{sender_signature}}
```

**e2l1: new value** (routed by role family; exhaustive, no fallback)
- + TAX_EINVOICING: Your invoice data passes through whoever connects you to the NRS, so security probably matters as much as compliance.
- + PAYABLES_TREASURY: The same payout run on Duplo covers 80+ currencies across 160+ countries, not only naira.
- + FINANCE_BUILDOUT: Setting this up before the new hire starts is usually easier than moving them onto it later.

**e2l2: proof** (routed by role family, and by segment within build-out; exhaustive)
- + TAX_EINVOICING: Duplo holds ISO 27001 and 22301, is PCI DSS and NDPR compliant, and holds a CBN PSSP licence.
- + PAYABLES_TREASURY: Over $1bn in annualised payment volume now runs through Duplo.
- + FINANCE_BUILDOUT and S4: PressOne Africa, which grew from managing 10 businesses to supporting thousands, put it this way: "Invest in structure early."
- + FINANCE_BUILDOUT and S1, S2 or S3: Over $1bn in annualised payment volume now runs through Duplo.

**Assembled sample** (cell 6)
```
Subject: Re: {{company_name}} finance hire

{{first_name}},

The same payout run on Duplo covers 80+ currencies across 160+ countries, not only naira.

Over $1bn in annualised payment volume now runs through Duplo.

Open to a short walkthrough?

{{sender_signature}}
```

### Email 3 (APPROVED 2026-11-12)

Day 10, same thread. **Subject:** `Re:` plus the Email 1 subject, unchanged. Referral and close. No new claims.

**Body skeleton**
```
{{first_name}},

{{e3l1}}

{Who would be the right person?|Who's the best person for this?|Is there someone better placed for it?}

{Either way, this is my last note on it.|Either way, I'll leave it here.}

{{sender_signature}}
```

**e3l1: referral line** (routed by role family; exhaustive, no fallback)
- + TAX_EINVOICING: If e-invoicing sits with someone else at {{company_name}}, I'm happy to take this to them instead.
- + PAYABLES_TREASURY: If vendor payments sit with someone else at {{company_name}}, I'm happy to take this to them instead.
- + FINANCE_BUILDOUT: If finance tools are someone else's call at {{company_name}}, I'm happy to take this to them instead.

**Assembled sample** (cell 6)
```
Subject: Re: {{company_name}} finance hire

{{first_name}},

If vendor payments sit with someone else at {{company_name}}, I'm happy to take this to them instead.

Who would be the right person?

Either way, this is my last note on it.

{{sender_signature}}
```

### LinkedIn

**Connection request:** empty, no note. Sent 1 to 2 days after Email 1.

#### DM1 (APPROVED 2026-11-12)

Sent 1 to 2 days after the request is accepted. One either/or question. No greeting, signature or link.

- + TAX_EINVOICING: {{first_name}}, is the new {{role_title}} going to own e-invoicing at {{company_name}}, or does that sit with the wider finance team?
- + PAYABLES_TREASURY: {{first_name}}, will the new {{role_title}} mainly run vendor payments at {{company_name}}, or reconciliation as well?
- + FINANCE_BUILDOUT and hiring_volume_cluster = team_growing: {{first_name}}, with more than one finance role open at {{company_name}}, is the team taking on new areas or mainly adding capacity?
- + FINANCE_BUILDOUT and hiring_volume_cluster = single_hire: {{first_name}}, is the {{role_title}} hire part of a wider build-out of the finance team at {{company_name}}?

Sample (cell 6): {{first_name}}, will the new Accounts Payable Officer mainly run vendor payments at {{company_name}}, or reconciliation as well?

#### DM2 (APPROVED 2026-11-12, revised in full-sequence review)

Sent 3 to 5 days after DM1, only if there is no reply on either channel.

**Timing rule:** DM2 must go out before Email 3 (day 10). If Email 3 has already been sent, skip DM2. Email 3 says "this is my last note", so DM2 can't arrive after it.

Static. Spintax only.
```
{Asking because|The reason I ask:} I'm with Duplo, and 1,000+ businesses use us for this kind of thing. A new finance hire is often {a natural time to look at how it's set up|when teams look at how it's set up}. {Happy to show you how it works if useful.|Can show you how it works, if that's helpful.}
```

Sample: Asking because I'm with Duplo, and 1,000+ businesses use us for this kind of thing. A new finance hire is often a natural time to look at how it's set up. Happy to show you how it works if useful.

## Next

- Export for the sequencer (`sequencer-export.md`) once Instantly or PlusVibe is chosen.
- Before launch: `/campaign-qa`, `/inbox-placement-test`, and user approval (`CLAUDE.md`).
- Re-confirm the enterprise logos with Duplo before scaling sends (see the facts.md source note).
- Before scaling past the demo table: run the 20-company Nigerian coverage test, then choose the email waterfall providers. Test the signal 2 and signal 5 regexes on 30 real Jobberman posts.

## Amendments

**2026-11-17: Clay-readiness review.** Copy unchanged.
- User decisions: no headcount floor in v1; CEO, Founder or MD is the economic buyer only when no finance leader is found; suppression window 90 days.
- Signal 2 regex: dropped bare "compliance" (misrouted AML roles to tax); `\bAP\b` and `\bAR\b` case-sensitive; added common Nigerian titles (Accounts Officer, Head of Accounts, Finance and Admin, Bookkeeper and others); receivables and credit control placed in finance build-out.
- Signal 5 regex: word boundaries (stopped "important" matching), dropped bare "export", added Form M, letters of credit and domiciliary.
- Signal 4 regex tightened; S2 now requires multi-location evidence.
- Signal 6: distinct cleaned titles per domain via a Clay lookup, so cross-board and re-posted jobs count once.
- Signal 3 enum gains `excluded`. New exclusion for accounting, audit and tax-advisory firms. Every exclusion now has a "How Clay reads it" column.
- Turnover marked as not built in v1. Added persona title regexes, trigger table rules (dedupe key, posted-date parsing), Places name filtering, and cleaning formulas for `role_title` and `company_name`.
- Variables contract now covers every copy variable (e1l1 to dm1_line, plus `social_proof` mapped by segment).
- Stale text removed: old facts.md and positioning flags, "pending facts.md" in cells 6, 8 and 12, "Day gaps TO DECIDE". Persona framing note replaced: both recipients get the same copy in v1.

**2026-11-17: fixes from the Clay build guide.** Copy unchanged. Defaults chosen by Claude on the user's instruction to fix the important issues; any of them can be overridden.
- Multi-post companies: role family follows the tax > payables > build-out order across the company's posts; role title is from the most recent post in that family; posted date is the most recent (signals table, design notes; section 6).
- One person per persona: rank order per persona added under "Persona title match"; ties go to the first search result.
- Domains resolved once per employer through an Employers table (name-to-domain enrichment first, Claygent as fallback); `low` confidence goes to manual review (section 3).
- E-invoicing provider exclusion now points to `context/positioning/competitors.md`, not `market.md`, and names the seven providers.
- HubSpot properties named: `domain`, `lifecyclestage`, `hs_num_open_deals` (fallback `num_associated_deals`), `notes_last_contacted`.
- Remote posts: count when they come from Jobberman or MyJobMag, but the company must then show a Nigerian post location or a Nigerian HQ (section 2, Geo; signal 1).
- Still-employed check on chosen recipients before the email waterfall (Enrich Person plus a formula; only `YES` is contacted).
- Still open: customer domains and Nigerian entities need Duplo to confirm; the segment prompt needs a `/prompt-builder` pass; sequencer, LinkedIn tool, email providers, catch-all policy and the economic buyer offset are TO DECIDE.
