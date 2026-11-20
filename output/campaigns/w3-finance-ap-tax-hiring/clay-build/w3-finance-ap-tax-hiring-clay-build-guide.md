# Clay Build Guide: W3 Finance, AP and Tax Hiring (Duplo)

A step-by-step guide to building `output/campaigns/w3-finance-ap-tax-hiring/workflow-spec.md` in Clay. Written for someone who has never built anything in Clay. Follow the parts in order. Each step tells you **why** it exists, **what to click**, **what to type**, **how to check it worked** and **what it costs**.

> **Don't skip the checks.** The most common Clay mistake is running a paid column on hundreds of rows before checking it worked on 1. Every step below ends with a check. If the check fails, fix it before moving on.

Spec version used: COPY-APPROVED 2026-11-12, with the Clay-readiness amendments and build-guide fixes of 2026-11-17. Test size: **25 job posts**.

---

## Contents

- [What you are building](#what-you-are-building)
- [Clay words you need](#clay-words-you-need)
- [Before you start](#before-you-start)
- [Part 0. Set up the workbook](#part-0-set-up-the-workbook)
- [Part 1. Exclusions table](#part-1-exclusions-table)
- [Part 2. Load the job posts](#part-2-load-the-job-posts)
- [Part 3. Free checks on each post](#part-3-free-checks-on-each-post)
- [Part 4. Employers table: find each domain once](#part-4-employers-table-find-each-domain-once)
- [Part 5. Companies table: each company once](#part-5-companies-table-each-company-once)
- [Part 6. Enrich and classify each company](#part-6-enrich-and-classify-each-company)
- [Part 7. The company gate](#part-7-the-company-gate)
- [Part 8. Find the buyers (People table)](#part-8-find-the-buyers-people-table)
- [Part 9. Route each person to a cell](#part-9-route-each-person-to-a-cell)
- [Part 10. Find and verify the work email](#part-10-find-and-verify-the-work-email)
- [Part 11. Write the email and LinkedIn lines](#part-11-write-the-email-and-linkedin-lines)
- [Part 12. Views for the operator](#part-12-views-for-the-operator)
- [Part 13. Connect the sequencer (build it, don't run it)](#part-13-connect-the-sequencer)
- [What it costs](#what-it-costs)
- [Final checklist](#final-checklist)
- [When something goes wrong](#when-something-goes-wrong)
- [Things the spec needs to fix](#things-the-spec-needs-to-fix)

---

## What you are building

The spec says: find Nigerian companies that posted a **finance, accounts payable, treasury or tax job in the last 90 days**, keep only companies in four segments (FMCG and distribution, multi-location restaurants and retail, logistics and manufacturing, B2B services and SaaS) that show multi-location or foreign-currency evidence, then find **one champion and one economic buyer** at each. Each company lands in one of **12 cells** (3 role families x 4 segments), and each cell gets its own approved email and LinkedIn lines.

You will build **5 tables** inside **1 workbook**:

![How the W3 finance hiring workflow moves through Clay](w3-finance-ap-tax-hiring-clay-flow.png)

Each row of the picture is a table. The numbers are the order you build in. Step 0 is the list you upload first.

Why this shape:
- **Signal first.** The trigger is a dated company event (a job post), so the root table holds job posts, not people or companies.
- **Each employer's domain is found once**, in a small Employers table, so an employer that posts every week isn't paid for every week.
- **Company checks happen once per company** in their own table. If one company posted three finance jobs, you pay to enrich and classify it once, not three times. The three posts are rolled up into one company row.
- **People are found only at companies that passed every company check**, so you never pay for emails at a company you can't send to.
- **Everything paid runs late**, and only on rows that passed every free check before it.

What a finished row in **People** looks like, reading left to right:

| Person | Title | Company | Persona | Role title | Role family | Segment | Cell | Ready? | Email | E1 L1 … DM1 |
|---|---|---|---|---|---|---|---|---|---|---|
| Chidi A. | Head of Treasury | Acme Foods | champion | Accounts Payable Officer | payables_treasury | S1 | 5 | Yes | chidi@acme… | You're hiring for the Accounts Payable Officer role at Acme Foods. … |

(Made-up example values. Acme Foods is not a real prospect.)

---

## Clay words you need

| Word | What it means |
|---|---|
| **Workbook** | A folder of tables for one campaign. |
| **Table** | A spreadsheet. One row per job post, per company or per person. |
| **Source** | Where a table's rows come from (a CSV, a webhook, a Clay search, another table). |
| **Column** | One piece of information per row. Three kinds matter: **plain** (you type or import it), **formula** (Clay calculates it, free), **enrichment / action** (Clay calls a data provider, an AI or an outside tool, usually costs). |
| **Formula** | A small calculation, like a spreadsheet formula. Free. Clay has an AI helper: describe what you want in plain English and it writes the formula for you. |
| **Enrichment** | A column that looks something up (company size, an email). Costs **Actions**, and sometimes **Data Credits**. |
| **Use AI** | A column that sends each row to an AI model with your prompt. Reads only what is already in the row. Costs Actions plus a small AI cost. |
| **Claygent** | An AI column that can also **browse the web**. Costs more than Use AI. Used here to find domains, and as a fallback when Use AI can't decide. |
| **HTTP API** | A column that calls any web address (here: Google Places). Costs about 1 Action per row in Clay, plus whatever the outside service charges. |
| **Webhook** | A web address Clay gives a table so another tool (here: n8n) can send rows into it. |
| **Lookup** | A column that reads matching rows from another table in your workbook. Free. "Single row" returns one match, "multiple rows" returns a list. |
| **Send table data** | A column that copies rows from this table into another table. Free. |
| **Dedupe** | A table setting that keeps only one row per value of a key column (for example one row per domain). |
| **Run condition** ("Only run if") | A rule on a paid column: it only runs on rows where the rule is true. This is how you avoid paying for rows you'll throw away. |
| **Auto-run** | When on, new columns run on every row by themselves. **Keep it off** while building. |
| **Actions** | Clay's main usage meter. About 1 Action per enrichment per row. Unused Actions expire monthly. |
| **Data Credits** | A second meter, used when Clay pays a data provider for you (for example, email finders). |
| **Waterfall** | One column that tries several email providers in order until one finds an email. |
| **View** | A saved filter on a table, like "only rows ready to send". |

---

## Before you start

Tick these off **before** the build session. None of them should be done live.

- [ ] **Clay account** with access to the workspace you'll build in. Note which plan it's on (Settings → Plans & billing). Webhook sources and the HTTP API column may need a paid plan: check yours.
- [ ] **HubSpot connected to Clay** (Settings → Connections → HubSpot). Part 5 checks every company against HubSpot.
- [ ] **A Google Places API key.** In Google Cloud, enable **Places API (New)** and create an API key. Google bills Places calls on its own account, outside Clay. Part 6.4 uses it for S2 companies only.
- [ ] **Email finder keys** (optional, Settings → Connections), if you'll use your own provider keys. Without them, Clay uses its own and charges Data Credits. The spec's provider order is still TO DECIDE (see Part 10).
- [ ] **The spec is open** next to you: `output/campaigns/w3-finance-ap-tax-hiring/workflow-spec.md`. Sections 2 (who's in and out), 4 (signals), 5 (cells), 6 (variables) and Copy are what you're building.
- [ ] **Choose where the 25 job posts come from** (Part 2): **Option A**, Clay's Find Jobs search (nothing to prepare, no tools outside Clay), or **Option B**, a CSV from one Apify run of the Jobberman or MyJobMag scraper (Part 2.2 shows the columns).
- [ ] **The Exclusions CSV** is ready (Part 1 shows exactly what goes in it).
- [ ] **Test size: 25 job posts.** You can add more later through the n8n webhook.

---

## Part 0. Set up the workbook

**Why:** one place for everything in this campaign, so anyone can find it and follow it.

1. In Clay, click **+ New** (top left) → **Workbook**.
2. Name it: `Duplo · W3 Finance, AP and Tax Hiring`.
3. In the workbook description, paste: *"Signal: Nigerian companies in S1 to S4 that posted a finance, AP, treasury or tax job in the last 90 days. Spec: duplo-gtm-os/output/campaigns/w3-finance-ap-tax-hiring/workflow-spec.md. 12 cells (role family x segment). Not sendable until the sequencer is chosen and launch is approved."*

**Check:** the workbook appears in your Clay home with that name.
**Cost:** free.

---

## Part 1. Exclusions table

**Why:** the spec (section 2, Exclude) lists companies we must never email: Duplo itself, Duplo's customers, competitors and the accredited e-invoicing providers. HubSpot (Part 5) is the source of truth for customers and deals, but this list catches the publicly named ones even if HubSpot is incomplete. Every company is checked against it by **domain**.

### 1.1 Make the CSV

Create a spreadsheet with **3 columns** and save it as `exclusions.csv`:

| Company Name | Domain | Type |
|---|---|---|
| Duplo | tryduplo.com | Self |
| Eat'N'Go | | Customer |
| Prunet Digital | | Customer |
| PressOne Africa | | Customer |
| MDS | | Customer |
| SmartCiti | | Customer |
| Kredete | | Customer |
| Riz Remit | | Customer |
| Maersk | | Customer |
| DP World | | Customer |
| Krones | | Customer |
| Heineken | | Customer |
| Baobab | | Customer |
| Miva Open University | | Customer |
| IMG | | Customer |
| SMT | | Customer |
| Zipline | | Customer |
| Dillyvest | | Customer |
| The Initiates Group | | Customer |
| Flinx | | Customer |
| Turret | | Customer |
| Bujeti | | Competitor |
| Flex Finance | | Competitor |
| Paystack | | Competitor |
| Moniepoint | | Competitor |
| Interswitch | | E-invoicing provider |
| Redtech | | E-invoicing provider |
| DigiTax | | E-invoicing provider |
| Afri Invoice | | E-invoicing provider |
| Pillarcraft | | E-invoicing provider |
| Pronalytics | | E-invoicing provider |
| Remita | | E-invoicing provider |

Where these names come from: customers from `context/docs/case-studies.md`; competitors and e-invoicing providers from `context/positioning/competitors.md` (spec section 2).

**Domain** is how every other table matches against this list, so fill it in for every row. Type it plain, the way Clay shows domains: `bujeti.com`. No `https://`, no `www.`, no slash at the end. Find each one on the company's LinkedIn page or website.

- **Leave a domain blank rather than guess it.** "MDS", "IMG", "SMT" and "Turret" are short names shared by many companies. Only fill them in when Duplo confirms which company it is.
- **Large customers have Nigerian entities with their own domains.** Maersk, DP World, Krones and Heineken operate in Nigeria through local companies. Ask Duplo which entity is the customer and use that entity's domain (you may need two rows, one for the global domain and one for the Nigerian one).

> **Why domain and not name:** names clash. "Turret", "Flinx" and "Baobab" are also names of unrelated companies, and the same company can appear as "Interswitch", "Interswitch Group" or "Interswitch Limited". A domain belongs to one company.

### 1.2 Upload it

1. Inside the workbook, click **+ Add table** → **Import CSV**.
2. Upload `exclusions.csv`. Name the table `Exclusions`.
3. Change the `Domain` column's type to **URL** (column header → Edit column → Data type).

**Check:** 33 rows (Miva has two domains), 3 columns. Every filled-in domain is written plain. A ready-made file is next to this guide: `exclusions.csv`, with sources for each domain in `exclusions-sources.md`.
**Cost:** free.

---

## Part 2. Load the job posts

**Why:** this is the trigger (spec sections 1 and 3). Every later part reads the same column names, so pick **one** of the two ways below to fill the `Job Posts` table. Everything from Part 3 on is the same for both.

| | **Option A: Clay Find Jobs** (2.1) | **Option B: board CSV or webhook** (2.2) |
|---|---|---|
| Where posts come from | LinkedIn job posts, searched inside Clay | Jobberman and MyJobMag, scraped outside Clay (Apify, then n8n) |
| Tools outside Clay | None | Apify (bills on its own account) and n8n |
| Company domain | Comes with each post, so most employers skip Part 4 | Not on the post: found in Part 4 |
| Job description | **Not included.** You fetch it in Part 3.5a (paid, per passing post) | Included |
| Recruiter filter in the search | None. Recruiters are removed for free in Part 3.4 | None. Same Part 3.4 checks |
| Cost to load | Free (check your plan) | Free in Clay |

Option A is the simplest if you don't want to run scrapers. Note that the spec (section 3) names Jobberman and MyJobMag as the boards; LinkedIn via Find Jobs is a different board with different employers on it. See "Things the spec needs to fix".

### 2.1 Option A: Clay Find Jobs

**Step 1. Search.**

1. In the workbook: **+ Add table** → **Find jobs** (it may sit under **Find companies** or the **Companies** category, labelled "Find Jobs" or "Jobs"). If you can't see it, search the source list for "jobs".
2. Fill in the filters. Labels can differ slightly; use the closest one:
   - **Job title** (keywords, any of): `accountant`, `accounts payable`, `payables`, `accounts officer`, `accounts receivable`, `treasury`, `cash management`, `reconciliation`, `tax`, `VAT`, `e-invoicing`, `finance officer`, `finance manager`, `finance analyst`, `financial controller`, `head of finance`, `head of accounts`, `CFO`, `bookkeeper`, `credit controller`. These are the words in spec signal 2, so anything they find has a chance of passing Part 3.2.
   - **Location / country:** Nigeria.
   - **Posted date:** within the last 90 days, or the closest option (spec signal 1). For the test, a shorter window like 30 days gives fresher posts.
   - **Limit:** 25 (the test size).
3. Click **Save to table** (or "Import" / "Continue"), choose **this workbook**, and name the table `Job Posts`.
4. **Turn Auto-run OFF straight away**: open the table's settings (the ⚙ or "…" menu at the top of the table) → **Auto-update / Auto-run** → off. Do this before adding any column.

**Step 2. Rename the columns to the names this guide uses.** Click each column header → **Edit column** → rename. Clay formulas follow a renamed column, so this is safe.

| Find Jobs column (may differ slightly) | Rename to | Notes |
|---|---|---|
| Job Post LinkedIn URL (or "Job URL" / "URL") | `Job URL` | The dedupe key. Set its type to **URL** |
| Company Name | `Employer Name` | Needed by the free recruiter and name checks in Part 3.4 |
| Job Title | `Job Title` | Raw title |
| Domain (or "Company Domain") | `Source Domain` | The employer's website. If it's blank on a row, Part 4 finds it |
| Location (if there is one) | `Location` | See step 3 if there's no location column |
| Posted Date (or "Posted At") | `Posted Date` | See step 3 for the format |
| Recruiter LI URL | (leave as is) | Not used |

**Step 3. Add the columns Find Jobs doesn't give you** (all formulas, free):

| Column | Plain English | Formula |
|---|---|---|
| `Source Board` | Always the text LinkedIn | `"LinkedIn"` |
| `Location` | **Only if Find Jobs gave no location column.** Always Nigeria, because the search was filtered to Nigeria | `"Nigeria"` |

- **Posted Date format:** open 2 cells. If they look like `2026-11-03` or `2026-11-03T09:15:00Z`, you're done: Part 3.3 reads both. If they say "2 weeks ago", add a formula `Posted Date (ISO)` with the plain English *"Today minus the number of days, weeks x 7 or months x 30 in Posted Date, as YYYY-MM-DD"*, let the AI helper write it, check 3 rows by hand, and use `{{Posted Date (ISO)}}` wherever this guide says `{{Posted Date}}`.
- **Job Description** is filled in later, by Part 3.5a, only for posts that pass the free checks.

**Step 4. Dedupe.** Table settings → **Deduplicate** → choose `Job URL`.

**Step 5. Later: weekly pulls.** Once the test works, check whether your plan lets the Find Jobs source **refresh on a schedule** (table settings or the source's "…" menu → schedule / auto-refresh). If it does, set it to weekly; with dedupe on `Job URL`, re-found posts don't create new rows. If it doesn't, re-run the search by hand each week. Keep Auto-run off on paid columns until you've reviewed a week's run.

**Check:** about 25 rows; the columns `Job URL`, `Employer Name`, `Job Title`, `Source Domain`, `Location`, `Posted Date`, `Source Board` all exist; no duplicate Job URLs; most rows have a `Source Domain`.
**Cost:** free in the test runs reported for this source. Watch the Actions counter before and after the search to confirm on your plan.

### 2.2 Option B: board CSV (and later the n8n webhook)

In production, n8n runs the Apify scrapers weekly and sends each post into a Clay webhook. For the 25-post test you import the same columns as a CSV, so the table is identical when the webhook goes live. Importing is **free**. (Apify bills its scraper runs on its own account.)

**Step 1. Make the CSV.** From one Apify run, export 25 posts into `job-posts.csv` with exactly these columns (spec section 3, "Trigger table rules"):

| Column | Example | Notes |
|---|---|---|
| `Job URL` | https://www.jobberman.com/listings/... | The dedupe key |
| `Source Board` | Jobberman | Jobberman or MyJobMag |
| `Employer Name` | Acme Foods Limited | As shown on the post |
| `Job Title` | Accounts Payable Officer - Lagos | Raw title |
| `Job Description` | (full text) | Needed for the FX, location and e-invoicing checks |
| `Location` | Lagos, Nigeria | |
| `Posted Date` | 2026-11-03 | **ISO date.** The boards show "2 weeks ago": convert it (scrape date minus days, weeks x 7 or months x 30). Leave out posts you can't date |
| `Scrape Date` | 2026-11-17 | |
| `Source Domain` | (leave empty) | Boards don't give a domain. The column only exists so later formulas work the same as Option A; Part 4 finds the domain |

Pick posts from the board's accounting and finance category, so most of the 25 are real finance roles.

**Step 2. Import it.**

1. In the workbook: **+ Add table** → **Import CSV**. Upload `job-posts.csv`. Name the table `Job Posts`.
2. **Turn Auto-run OFF**: open the table's settings (the ⚙ or "…" menu at the top of the table) → find **Auto-update / Auto-run** → off. Do this before adding any column.
3. Table settings → **Deduplicate** → choose `Job URL`.
4. Change `Job URL`'s type to **URL**.

**Step 3. Later: the n8n webhook.** When the n8n pipe is ready (not needed for the test):
1. In `Job Posts`: **+ Add source** (may be called "Import data" or "Add rows") → **Webhook**. Clay shows a webhook URL.
2. Give the URL to whoever builds the n8n flow. n8n must send the same 9 fields with the same names.
3. Send 1 test post from n8n and check it lands in the right columns.

**Check:** 25 rows, 9 columns, no duplicate Job URLs, every Posted Date looks like `2026-11-03`.
**Cost:** free.

---

## Part 3. Free checks on each post

**Why:** drop the posts we know are wrong **before** spending anything (spec section 2 and signals 1, 2, 4 and 5). Every column here is free except 3.5a, which only Option A needs.

> **Build order with Option A (Find Jobs):** 3.1, `Title Family` (3.2), 3.3, 3.4, 3.4b, 3.6, then 3.5a, then `Role Family` (3.2) and 3.5b. `Role Family` and 3.5b read `Job Description`, which only exists after 3.5a. With Option B, follow the parts in order.

**How to add a formula column:** click **+ Add column** (right end of the table) → **Formula**. You can type the formula, or click **Use AI** inside the formula box and describe it in plain English. When the formula refers to another column, type `/` and pick the column from the list. Below, columns are written as `{{Column Name}}`. Keep each plain-English line as the column description.

### 3.1 `Role Title`: the cleaned job title

**Why:** the title is printed in the copy ("You're hiring for the Accounts Payable Officer role…"). Spec section 6 says: no reference codes, no location suffix.

- **Plain English:** *"Take Job Title. Remove anything in brackets. Remove reference codes like 'Ref: 123' or 'Job ID 45'. If a dash, en dash, pipe or comma is followed by a Nigerian city, Nigeria, remote, hybrid or onsite, cut from that separator to the end. Collapse spaces and trim."*
- **Formula:**
```javascript
({{Job Title}} || "")
  .replace(/\s*[\(\[].*?[\)\]]/g, "")
  .replace(/\b(ref|job id|req)\b[\s:#.-]*\w+/gi, "")
  .replace(/\s*[-–|,]\s*[^-–|,]*\b(Lagos|Abuja|Port Harcourt|Ibadan|Kano|Nigeria|remote|hybrid|onsite)\b.*$/i, "")
  .replace(/\s+/g, " ")
  .trim()
```
- **Check:** "Senior Accountant - Lagos" → "Senior Accountant". "Accounts Payable Officer (Ref: AP-102)" → "Accounts Payable Officer". "Treasury Analyst, Abuja (Contract)" → "Treasury Analyst". "Head of Finance & Admin" stays as it is.

#### 3.1b `Role Title (AI)`: only for titles still too long (optional)

Spec section 6: if the cleaned title is still over 60 characters, an AI column shortens it.

1. **+ Add column** → **Use AI**.
2. Prompt:
   > *Here is a job title from a Nigerian job board: "{{Role Title}}". Return only the role name, the way a person would say it in a sentence ("We're hiring an ___"). Remove company names, departments in brackets, locations, contract types and codes. Keep the seniority word if there is one (Senior, Head of, Lead).*
3. Output format: **JSON** with one field `role_title` (text).
4. **Run condition:** `({{Role Title}} || "").length > 60`
5. Run on **2 rows** that qualify (if none of your 25 do, skip this column for now).
6. Then add a formula `Role Title Final`: *"Role Title (AI) role_title if it exists, otherwise Role Title"*: `{{Role Title (AI)}}?.role_title || {{Role Title}}`. If you skip 3.1b, make `Role Title Final` simply `{{Role Title}}`.

From here on, every formula that needs the title uses `{{Role Title Final}}`.

### 3.2 `Title Family` and `Role Family` (signal 2, a router)

**Why:** the role family is one of the two routing axes (spec section 4, signal 2). `Title Family` reads the title only, and decides if the post is a finance role at all. `Role Family` adds one rule: a description that mentions e-invoicing sends the post down the tax route, because the tax route wins ties.

#### `Title Family`

- **Plain English:** *"From Role Title Final only: tax_einvoicing if it matches tax, VAT, WHT or e-invoicing; otherwise payables_treasury if it matches the payables or treasury words, or the capital letters AP as a word; otherwise finance_buildout if it matches the general finance words, or the capital letters AR as a word; otherwise blank. AP and AR are case-sensitive, everything else is not."*
- **Formula:**
```javascript
/\btax\b|\bVAT\b|\bWHT\b|e-?invoic/i.test({{Role Title Final}} || "") ? "tax_einvoicing"
: (/accounts? payables?|\bpayables\b|treasury|cash management|disbursements?|reconciliation/i.test({{Role Title Final}} || "") || /\bAP\b/.test({{Role Title Final}} || "")) ? "payables_treasury"
: (/accountant|accounts? (officer|assistant|executive|supervisor|clerk)|head of accounts|finance (officer|manager|analyst|executive|director|lead)|financial (controller|analyst|accountant)|head of finance|\bCFO\b|finance (and|&) admin|bookkeeper|accounts? receivables?|credit control(ler)?/i.test({{Role Title Final}} || "") || /\bAR\b/.test({{Role Title Final}} || "")) ? "finance_buildout"
: ""
```

#### `Role Family`

- **Plain English:** *"Blank if Title Family is blank. Otherwise tax_einvoicing if Title Family is tax_einvoicing or the Job Description mentions e-invoicing, NRS or Merchant Buyer Solution. Otherwise Title Family."*
- **Formula:**
```javascript
!{{Title Family}} ? ""
: ({{Title Family}} === "tax_einvoicing" || /e-?invoic|\bNRS\b|Merchant Buyer Solution/i.test({{Job Description}} || "")) ? "tax_einvoicing"
: {{Title Family}}
```

**Check:** "Compliance Officer" → blank (on purpose: usually AML work). "VAT Officer" → tax_einvoicing. "Officer, AP" → payables_treasury. "Accounts Officer" → finance_buildout. "Credit Controller" → finance_buildout. "Internal Auditor" → blank. An "Accountant" post whose description mentions NRS e-invoicing → tax_einvoicing.

### 3.3 The trigger (signal 1)

| Column | Plain English | Formula |
|---|---|---|
| `Nigerian Location?` | True if Location mentions Nigeria, Abuja, FCT, Port Harcourt, Ibadan or any Nigerian state name as a whole word | `/\b(Nigeria\|FCT\|Abuja\|Port Harcourt\|Ibadan\|Abia\|Adamawa\|Akwa Ibom\|Anambra\|Bauchi\|Bayelsa\|Benue\|Borno\|Cross River\|Delta\|Ebonyi\|Edo\|Ekiti\|Enugu\|Gombe\|Imo\|Jigawa\|Kaduna\|Kano\|Katsina\|Kebbi\|Kogi\|Kwara\|Lagos\|Nasarawa\|Niger\|Ogun\|Ondo\|Osun\|Oyo\|Plateau\|Rivers\|Sokoto\|Taraba\|Yobe\|Zamfara)\b/i.test({{Location}} \|\| "")` |
| `Remote Only?` | True if Location is empty, or says only remote, hybrid, work from home or anywhere (no place named) | `!/[a-z]/i.test(({{Location}} \|\| "").replace(/\b(remote\|hybrid\|work from home\|anywhere)\b/gi, ""))` |
| `In Nigeria?` | True if Nigerian Location is true, or Remote Only is true and Source Board is Jobberman or MyJobMag | `{{Nigerian Location?}} === true \|\| ({{Remote Only?}} === true && /jobberman\|myjobmag/i.test({{Source Board}} \|\| ""))` |
| `Days Since Posted` | Whole days between Posted Date and today, blank if there's no date | `{{Posted Date}} ? Math.floor((Date.now() - new Date({{Posted Date}}).getTime()) / 86400000) : null` |
| `Trigger?` | True if Title Family is not blank, In Nigeria is true, and Days Since Posted is 90 or less | `{{Title Family}} !== "" && {{In Nigeria?}} === true && {{Days Since Posted}} !== null && {{Days Since Posted}} <= 90` |

(In the table above, `\|` is how Markdown shows a `|`. Type a plain `|` in Clay.)

**Check:** a post dated 100 days ago → `Trigger?` false. A "Sales Manager" post → false. A Jobberman post with Location "Remote" → `In Nigeria?` true. A post with Location "Remote, Ghana" → false.

> **Remote posts** (spec section 2, Geo): they pass here because both boards are Nigerian, but the company must later show a Nigerian post location or a Nigerian HQ (Part 7, `Operates in Nigeria?`).
>
> **Find Jobs (Option A):** `Source Board` is LinkedIn, which isn't a Nigerian board, so a LinkedIn post saying only "Remote" does **not** pass. That's on purpose: LinkedIn remote posts can be from anywhere. Posts with a Nigerian city or "Nigeria" in `Location` pass as normal. If you had to set `Location` to `"Nigeria"` in Part 2.1, every post passes this check, because the search itself was filtered to Nigeria.

### 3.4 Employer name checks (spec section 2, Exclude)

**Why:** recruiters, "confidential" posts, accounting and audit firms, and government bodies can be spotted from the employer name for free, before you pay to find their domain.

- **Column:** `Name Exclusion`
- **Plain English:** *"recruiter if Employer Name matches confidential, recruit, staffing, talent, HR services/solutions/consult, outsourc or manpower; advisory if it matches a Big 4 or other accounting firm name or 'Chartered Accountants'; government if it matches ministry, federal, state government, commission, authority or local government; otherwise blank."*
- **Formula:**
```javascript
/confidential|recruit|staffing|talent|HR (services|solutions|consult)|outsourc|manpower/i.test({{Employer Name}} || "") ? "recruiter"
: /\b(KPMG|Deloitte|PwC|PricewaterhouseCoopers|EY|Ernst|Andersen|BDO|Grant Thornton|Mazars|Forvis|Baker Tilly|Crowe|RSM|SIAO|Chartered Accountants)\b/i.test({{Employer Name}} || "") ? "advisory"
: /\b(ministry|federal|state government|commission|authority|local government)\b/i.test({{Employer Name}} || "") ? "government"
: ""
```
- **Check:** "Confidential Employer" → recruiter. "KPMG Advisory Services" → advisory. "Federal Ministry of Finance" → government. "Prunet Digital Agency" → blank ("agency" is left out on purpose).

#### 3.4b `Excluded Domain`: a blocklist that grows each week (free)

**Why:** Find Jobs has no filter to leave out recruitment agencies, and some agencies have names that don't sound like agencies, so the name check above misses them. When a post arrives with a domain (Option A's `Source Domain`), it can be checked against `Exclusions` straight away, for free. This also stops Duplo's customers, competitors and e-invoicing providers at the post stage. With Option B, `Source Domain` is empty, so this lookup finds nothing and the same check happens later, in Part 5.3.

1. In `Exclusions`, add a row for each agency you spot: Company Name, Domain (plain, like `example.com`), Type = `Recruiter`.
2. In `Job Posts`: **+ Add column** → **Lookup single row in other table**. Table `Exclusions`, match column `Domain`, value `{{Source Domain}}`. Name it `Excluded Domain`. Run on all rows (free). Open a few `Source Domain` cells first: if they include `https://` or `www.`, the match fails, so match on the cleaned `Company Domain` instead (build its formula from 4.6 now; with no `Employer Domain` column yet, use `({{Source Domain}} || "")` in place of the first part).

**First-run review (about 2 minutes):** sort `Job Posts` by `Employer Name` and read down the list. Every name you recognise as a recruiter, staffing firm or HR outsourcer goes into `Exclusions` as in step 1. Then re-run `Excluded Domain`. Every agency you add is dropped for free in every later run.

**Check:** add one test row to `Exclusions` with the `Source Domain` of one post. That post's `Excluded Domain` fills in and its `Post Passes?` (3.6) turns false. Delete the test row.

### 3.5 Fit evidence words (signals 4 and 5)

#### 3.5a `Job Description` for Find Jobs posts (Option A only, paid)

**Why:** three checks read the job description: foreign currency (signal 5), multiple locations (signal 4) and the e-invoicing rule in `Role Family` (3.2). Find Jobs doesn't return a description. Without one, `Mentions FX?` and `Mentions Locations?` are always false, and Part 7 drops every S1, S3 and S4 company. So fetch the description, but only for posts that already passed every free check. **Skip 3.5a if you used Option B**: your CSV already has `Job Description`.

Build `Post Passes?` (3.6) first, then come back here.

1. **+ Add column** → **Claygent**. Name it `Description (web)`.
2. Prompt:
   > *Open this job post: {{Job URL}}. It is for "{{Job Title}}" at {{Employer Name}}.*
   >
   > *Return the full text of the job description exactly as written on the page: the responsibilities, requirements and any "about the company" text that belongs to this one job. Don't include other jobs, "similar jobs", ads or navigation text. Don't summarise or rewrite it.*
   >
   > *If the page won't open or asks you to sign in, search the web for the same job title and employer (for example on the company's careers page or another job board) and use that copy of the same job. If you can't find this exact job, return found: false and an empty description.*
3. Output format: **JSON**, with exactly these fields:
   - `found`: true or false
   - `description`: text
   - `source_url`: text (the page the text came from)
4. **Run condition:** `{{Post Passes?}} === true`. (Clay rejects `!{{Job Description}}` here as a loop, because `Job Description` is built from this column. To avoid paying twice, run it only on rows whose `Job Description` is empty: filter the table, select those rows, and run the column on the selection.)
5. Run on **2 to 3 posts**. Open each `Job URL` in your browser and compare: is it the same job, and is the whole description there? LinkedIn may block it; if all 3 come back `found: false`, see "When something goes wrong".
6. Then add the formula column `Job Description` (Option A has no imported column by that name, so the formula can take it):

| Column | Plain English | Formula |
|---|---|---|
| `Job Description` | The description from Description (web), or blank | `{{Description (web)}}?.description \|\| ""` |

7. Run `Description (web)` on the rest of the passing posts.

**Check:** every passing post has a `Job Description` or `found: false`. Note how many were `found: false`: those posts can only reach Part 7 as S2 chains with 10 or more Google Places results.
**Cost:** Claygent, more per row than Use AI because it browses, on **passing posts only**. Read the counter on the 3-row test and multiply.

#### 3.5b The two evidence formulas (both options)

| Column | Plain English | Formula |
|---|---|---|
| `Mentions Locations?` | True if Job Description mentions branches, outlets, depots, regions, regional offices, stores (but not "stores officer/keeper/ledger/account"), multiple locations, or "across … locations" | `/\b(branch(es)?\|outlets\|depots\|regions\|regional offices)\b\|\bstores\b(?! (officer\|keeper\|ledger\|account))\|multiple locations\|across (all )?(our )?(\w+ )?locations/i.test({{Job Description}} \|\| "")` |
| `Mentions FX?` | True if Job Description mentions USD, FX, forex, foreign currency, dollars, domiciliary, Form M, letters of credit, importers, exporters, imports, exports, import duty, or international suppliers, vendors, clients, customers, payments or transfers | `/\b(USD\|FX\|forex\|foreign currenc(y\|ies)\|dollars?\|domiciliary\|Form M\|letters? of credit\|importers?\|exporters?\|imports\|exports\|import dut(y\|ies))\b\|international (suppliers\|vendors\|clients\|customers\|payments\|transfers)/i.test({{Job Description}} \|\| "")` |

**Check:** a description saying "It is important to export reports to Excel" → `Mentions FX?` false. "Process USD payments to international suppliers" → true. Read 5 descriptions where `Mentions FX?` is true: does each one really involve foreign-currency payments? The spec asks for this check on 30 real posts before scaling (signal 5). If it over-matches, note which word caused it.

### 3.6 `Post Passes?`

- **Plain English:** *"True if Trigger is true, Name Exclusion is blank and Excluded Domain found nothing."*
- **Formula:**
```javascript
{{Trigger?}} === true && !{{Name Exclusion}} && !{{Excluded Domain}}
```

**Check:** sort by `Post Passes?`. Open every "false" row and make sure it deserves to be out. If a good row is false, fix the formula, not the row. Write down how many of the 25 pass.
**Cost:** free.

---

## Part 4. Employers table: find each domain once

**Why:** job boards give an employer name, not a website. Every later check (exclusions, HubSpot, enrichment, people search) matches on **domain**. The spec (section 3, "Domain") says to find it **once per employer**, not once per post: an employer with three posts, or one that posts every week, is only paid for once. A small `Employers` table does that.

> **With Option A (Find Jobs)**, most posts already have a `Source Domain`, so only the employers without one go through this part. The run condition in 4.2 does that for you. Build Part 4 anyway: it's how blank domains get filled.

### 4.1 `Employer Key` (in Job Posts, free)

- **Plain English:** *"Employer Name without Plc, Limited, Ltd, Nigeria, Nig. or Holdings, without trailing commas or dots, spaces collapsed, lowercased."*
- **Formula:**
```javascript
({{Employer Name}} || "").replace(/\b(Plc|Limited|Ltd|Nigeria|Nig|Holdings)\b\.?/gi, "").replace(/[\s,.]+$/, "").replace(/\s+/g, " ").trim().toLowerCase()
```
- **Check:** "Nestle Nigeria Plc" and "NESTLE NIGERIA PLC." both → "nestle". "Nazareth Fisheries LTD." → "nazareth fisheries".

### 4.2 Create the `Employers` table and send employers to it

1. **+ Add table** → **Blank table**. Name it `Employers`. Add text columns `Employer Key`, `Employer Name`, `Job Title`, `Location`, `Job URL`.
2. Table settings → **Deduplicate** → choose `Employer Key`. Turn **Auto-run off**.
3. Back in `Job Posts`: **+ Add column** → **Send table data** → destination `Employers`. Map the five columns from the matching Job Posts columns.
4. **Run condition:** `{{Post Passes?}} === true && !!{{Employer Key}} && !{{Source Domain}}`
5. Run on **1 row**, check it arrived, then run on all rows.

**Check:** `Employers` has one row per employer without a source domain (Option B: every passing employer), fewer or equal to the passing posts. The first post from each employer is the one kept: that's fine, Claygent only needs one example.
**Cost:** free.

### 4.3 `Domain (lookup)`: the cheap name-to-domain step

1. In `Employers`: **+ Add column** → search **domain** and pick Clay's company-name-to-domain enrichment (may be called "Find company domain", "Company name to domain" or "Find company website"). Input: `{{Employer Name}}`. If you can't find one, skip to 4.4: Claygent then runs on every employer.
2. **Run condition:** `!!{{Employer Key}}`
3. Run on **1 row**. **Add as column** the domain (`Domain (lookup)`) and, if it returns one, the company name (`Name (lookup)`).
4. Then run on the rest.

| Column | Plain English | Formula |
|---|---|---|
| `Lookup Name Matches?` | True if Domain (lookup) is not empty and the lowercased Name (lookup) contains the Employer Key, or the Employer Key contains it. If there is no Name (lookup) column, true when Domain (lookup) is not empty | `!!{{Domain (lookup)}} && (!{{Name (lookup)}} \|\| String({{Name (lookup)}}).toLowerCase().includes({{Employer Key}}) \|\| {{Employer Key}}.includes(String({{Name (lookup)}}).toLowerCase()))` |

**Cost:** about **1 Action per employer** (check the counter on the 1-row test).

### 4.4 `Domain (web)`: Claygent, only when 4.3 didn't find a match

1. **+ Add column** → **Claygent**.
2. Prompt:
   > *Find the official website of the employer that posted this job in Nigeria.*
   >
   > *Employer name: {{Employer Name}}. Example job title: {{Job Title}}. Location: {{Location}}. Job post: {{Job URL}}.*
   >
   > *Open the job post if it helps, then search for the company. Return the company's own website domain, written plain, for example acme.com: no https, no www, no path. If the company has a Nigerian site and a global site, return the Nigerian one only if the job post links to it; otherwise return the global one.*
   >
   > *If the employer is a recruitment agency hiring for an unnamed client, or you can't be sure which company it is, return an empty domain.*
   >
   > *confidence: "high" if the name, industry and location on the website clearly match the job post. "low" if you found a likely site but something doesn't match. "none" if you found nothing.*
   >
   > *evidence: one short sentence saying how you matched it.*
3. Output format: **JSON**, with exactly these fields:
   - `domain`: text
   - `confidence`: text, must be one of `high`, `low`, `none`
   - `evidence`: text
4. **Run condition:** `!!{{Employer Key}} && {{Lookup Name Matches?}} !== true`
5. Run on **3 employers you can judge yourself**: a well-known company, a small company, and one with a common name. Check each domain in your browser. If one is wrong, fix the prompt and re-run the same 3.
6. Then run on the rest.

### 4.5 `Company Domain` (in Employers)

1. Add a plain text column `Domain Override`. Leave it empty; you only type in it when fixing a domain by hand.
2. Add the formula:

- **Plain English:** *"Take Domain Override if filled; otherwise Domain (lookup) if Lookup Name Matches is true; otherwise the Domain (web) domain if its confidence is high; otherwise blank. Lowercase it and remove https://, http://, www. and anything after the first slash."*
- **Formula:**
```javascript
({{Domain Override}}
  || ({{Lookup Name Matches?}} === true ? {{Domain (lookup)}} : "")
  || ({{Domain (web)}}?.confidence === "high" ? {{Domain (web)}}?.domain : "")
  || "").toLowerCase().replace(/^https?:\/\//, "").replace(/^www\./, "").split("/")[0].trim()
```
- Change its type to **URL**.

**Check:** every employer has a plain domain or a blank. Employers where Claygent said `low` show up in the `Domain review` view (Part 12). Fix them by typing the right domain into `Domain Override`, or leave them out of the test. They are never sent until someone confirms the domain (spec section 3).

### 4.6 Bring the domain back to each post (in Job Posts, free)

1. In `Job Posts`: **+ Add column** → **Lookup single row in other table** → table `Employers`, match `Employer Key` = `{{Employer Key}}`. Name it `Employer`.
2. From one cell, **Add as column** the employer's `Company Domain`, and name it `Employer Domain`.
3. Add a plain **Text** column named `Domain Override`. Leave it empty. You only type in it when `Source Domain` is wrong (step 5).
4. Add the formula below and set its type to **URL**:

| Column | Plain English | Formula |
|---|---|---|
| `Company Domain` | Domain Override if filled, otherwise Source Domain, otherwise Employer Domain; lowercased, without https://, http://, www. or anything after the first slash | `({{Domain Override}} \|\| {{Source Domain}} \|\| {{Employer Domain}} \|\| "").toLowerCase().replace(/^https?:\/\//, "").replace(/^www\./, "").split("/")[0].trim()` |

5. Read down `Company Domain` before Part 5. Find Jobs sometimes returns the domain of a link-in-bio page or an old address instead of the employer's site. In the first test run, one Dangote post came back as `linkbio.co` and Watu Credit as `watu.co.com` (which redirects to `watu.com`). For any row like that, type the employer's real domain into `Domain Override`. Only use a domain you have opened and confirmed.

**Check:** two posts from the same employer show the same `Company Domain`, and none is a link-in-bio, job board or email-provider domain. With Option A, a post with `Source Domain` "https://www.acme.com/" shows `acme.com`.
**Cost:** Part 4 in total: 1 name-to-domain run per employer, plus Claygent (more per row than Use AI, because it browses) only for employers the cheap step couldn't match. A new post from an employer already in `Employers` costs nothing.

---

## Part 5. Companies table: each company once

**Why:** company facts and checks happen **once per company** (spec section 2). Several posts from one company become one company row, and the posts' signals are rolled up onto it.

### 5.1 Create the empty table

1. **+ Add table** → **Blank table**. Name it `Companies`.
2. Add two text columns: `Company Domain` (type URL) and `Employer Name`.
3. Table settings → **Deduplicate** → choose `Company Domain`.
4. Turn **Auto-run off** here too.

### 5.2 Send companies over from Job Posts

Back in `Job Posts`:

1. **+ Add column** → **Send table data** (sometimes listed as "Write to table").
2. Destination table: `Companies`.
3. Map: `Company Domain` → `{{Company Domain}}`, `Employer Name` → `{{Employer Name}}`.
4. **Run condition:** `{{Post Passes?}} === true && !!{{Company Domain}}`
5. Run it on **1 row**. Open `Companies` and check the company arrived with the right domain.
6. Then run on all rows.

**Check:** `Companies` has fewer or equal rows than passing posts, and no duplicate domains.
**Cost:** free.

### 5.3 `Exclusion Match` (lookup)

1. **+ Add column** → **Lookup single row in other table**.
2. Table: `Exclusions`. Match column in Exclusions: `Domain`. Value from this table: `{{Company Domain}}`.
3. Run it on all rows (lookups are free).

**Check:** temporarily add a row to `Exclusions` with the domain of one company in your Companies table. Its `Exclusion Match` should fill in. Then delete the test row.

### 5.4 HubSpot check (customers, open deals, contacted in the last 90 days)

**Why:** spec section 2: Duplo customers, companies with an open deal and companies contacted in the last 90 days are out. HubSpot is the source of truth.

1. **+ Add column** → search **HubSpot** → **Lookup company** (may be called "Find company in HubSpot" or "Lookup object"). Object: Company. Match on the HubSpot property **Company domain name** (`domain`) = `{{Company Domain}}`.
2. Ask it to return these properties. The spec (section 2, Exclude) names them; they are HubSpot's standard company properties. If one isn't listed in your portal, ask your HubSpot admin which property holds it:
   - **Lifecycle stage** (`lifecyclestage`)
   - **Last contacted** (`notes_last_contacted`)
   - **Number of open deals** (`hs_num_open_deals`; if your portal doesn't have it, use **Number of associated deals** (`num_associated_deals`) and check those deals by hand)
3. **Run condition:** `!{{Exclusion Match}}`
4. Run on **1 row** of a company you know is in HubSpot. **Add as column** the three properties: `HubSpot Lifecycle`, `HubSpot Last Contacted`, `HubSpot Open Deals`.
5. Watch the Actions counter before and after this 1 row. Then run the rest.

Then add the formula:

| Column | Plain English | Formula |
|---|---|---|
| `HubSpot Block?` | True if lifecycle stage is customer, or open deals is above 0, or last contacted is within the last 90 days | `({{HubSpot Lifecycle}} \|\| "").toLowerCase() === "customer" \|\| Number({{HubSpot Open Deals}} \|\| 0) > 0 \|\| ({{HubSpot Last Contacted}} ? (Date.now() - new Date({{HubSpot Last Contacted}}).getTime()) / 86400000 <= 90 : false)` |

A company HubSpot doesn't know comes back blank, so `HubSpot Block?` is false: that's correct (never contacted).

**Check:** a known Duplo customer in HubSpot → true. A company never in HubSpot → false.
**Cost:** HubSpot lookups may use Actions depending on your plan. Read the counter on the 1-row test.

### 5.5 Roll up the posts onto each company (signals 2, 4, 5 and 6)

**Why:** routing and copy work at company level. If a company posted two jobs, we need one role family, one role title, and one answer for "foreign currency?", "multiple locations?" and "how many finance roles?".

1. **+ Add column** → **Lookup multiple rows in other table** → table `Job Posts`, match `Company Domain` = `{{Company Domain}}`. Name it `Posts`. Run on all rows (free).
2. Open one `Posts` cell. You'll see a list of rows. Note how the list is shaped and what the column names inside each row are called. The formulas below assume each row's fields use your column names (`Post Passes?`, `Role Family`, `Role Title Final`, `Posted Date`, `Mentions FX?`, `Mentions Locations?`, `Nigerian Location?`). If your cell looks different, paste the plain English into the AI helper and let it write the formula from the real cell.

| Column | Plain English | Formula |
|---|---|---|
| `Qualifying Posts` | The list of rows in Posts where Post Passes is true (handle the list arriving either directly or inside "records") | `(Array.isArray({{Posts}}) ? {{Posts}} : ({{Posts}}?.records \|\| [])).filter(r => r["Post Passes?"] === true)` |
| `Role Family` | tax_einvoicing if any qualifying post is tax_einvoicing, else payables_treasury if any is, else finance_buildout if any is, else blank | `{{Qualifying Posts}}.some(r => r["Role Family"] === "tax_einvoicing") ? "tax_einvoicing" : {{Qualifying Posts}}.some(r => r["Role Family"] === "payables_treasury") ? "payables_treasury" : {{Qualifying Posts}}.some(r => r["Role Family"] === "finance_buildout") ? "finance_buildout" : ""` |
| `Role Title` | The Role Title Final of the most recent qualifying post whose Role Family equals this company's Role Family | `({{Qualifying Posts}}.filter(r => r["Role Family"] === {{Role Family}}).sort((a, b) => String(b["Posted Date"]).localeCompare(String(a["Posted Date"])))[0] \|\| {})["Role Title Final"] \|\| ""` |
| `Job Posted Date` | The newest Posted Date among qualifying posts | `({{Qualifying Posts}}.map(r => String(r["Posted Date"] \|\| "")).sort().reverse()[0]) \|\| ""` |
| `Mentions FX?` | True if any qualifying post mentions foreign currency | `{{Qualifying Posts}}.some(r => r["Mentions FX?"] === true)` |
| `Mentions Locations?` | True if any qualifying post mentions locations | `{{Qualifying Posts}}.some(r => r["Mentions Locations?"] === true)` |
| `Nigerian Post?` | True if any qualifying post has Nigerian Location true (not just remote) | `{{Qualifying Posts}}.some(r => r["Nigerian Location?"] === true)` |
| `Hiring Volume Cluster` | team_growing if the qualifying posts have 2 or more different role titles (ignoring capitals), otherwise single_hire | `{{Qualifying Posts}}.map(r => String(r["Role Title Final"] \|\| "").toLowerCase()).filter((t, i, a) => a.indexOf(t) === i).length >= 2 ? "team_growing" : "single_hire"` |

> **Companies with several posts** (spec section 4, design notes): the role family follows the tie order across all the company's posts (tax, then payables, then build-out). The title printed in the copy is the most recent post in that family, and the posted date is the most recent of all.

> **Why distinct titles:** the same job posted on both Jobberman and MyJobMag, or re-posted a week later, has the same cleaned title, so it counts once (spec signal 6). Copy only ever gets the label, never the number.

### 5.6 `Company Short` (the name printed in the copy)

- **Plain English:** *"Employer Name without Plc, Limited, Ltd, Nigeria, Nig. or Holdings, without trailing commas or dots, spaces collapsed. If that leaves nothing, blank."*
- **Formula:**
```javascript
({{Employer Name}} || "").replace(/\b(Plc|Limited|Ltd|Nigeria|Nig|Holdings)\b\.?/gi, "").replace(/[\s,.]+$/, "").replace(/\s+/g, " ").trim()
```
- After Part 6.1, change it to fall back to the enriched name: `(…the formula above…) || {{Company Name (enriched)}}`.

**Check:** "Nestle Nigeria Plc" → "Nestle". "GIG Logistics Ltd." → "GIG Logistics". "Food Concepts Nig. Ltd" → "Food Concepts". Read every result once: it is printed in subject lines.

### 5.7 `Pre-check OK?`

- **Plain English:** *"True if Exclusion Match found nothing, HubSpot Block is not true, and Role Family is not blank."*
- **Formula:**
```javascript
!{{Exclusion Match}} && {{HubSpot Block?}} !== true && {{Role Family}} !== ""
```

**Check:** every excluded or HubSpot-blocked company shows false.
**Cost:** free.

---

## Part 6. Enrich and classify each company

### 6.1 `Enrich Company`

**Why:** the segment classifier needs the company's industry and description (spec section 3, Firmographics). Industry also catches recruiters, accounting firms and government bodies that the name check missed.

1. **+ Add column** → **Enrich Company**. Input: `{{Company Domain}}`.
2. **Run condition:** `{{Pre-check OK?}} === true`
3. Run on **1 row only**. Click the cell and read what came back.
4. From that cell, **Add as column**: company **name**, **industry**, **employee count**, **description** (the "About" text) and **headquarters country**. Rename them `Company Name (enriched)`, `Industry`, `Employees`, `Description`, `HQ Country`.
5. Check the 1 row against the company's LinkedIn page. Right company? Right industry?
6. If yes, run on the rest.

**Cost:** about **1 Action per company**.

> No headcount gate: the spec has **no headcount floor in v1** (decided 2026-11-17). `Employees` is kept as information only.

### 6.2 `Industry Exclusion` (free)

| Column | Plain English | Formula |
|---|---|---|
| `Industry Exclusion` | recruiter if Industry is Staffing and Recruiting or Human Resources Services; advisory if Industry is Accounting; government if Industry is Government Administration; otherwise blank | `/staffing and recruiting\|human resources services/i.test({{Industry}} \|\| "") ? "recruiter" : /^accounting$/i.test(({{Industry}} \|\| "").trim()) ? "advisory" : /government administration/i.test({{Industry}} \|\| "") ? "government" : ""` |

### 6.3 `Segment (AI)`: the segment classifier (signal 3, a router)

**Why AI and not a formula:** the segment is about **what the company actually does**, not its LinkedIn label. A distributor of drinks may call itself "Retail", a logistics startup "Software Development". The segment decides which cell, and which email, the company gets.

The spec says to build this prompt with `/prompt-builder` (spec section 3). The prompt below is a working draft from the spec's segment definitions; run `/prompt-builder` on it before scaling past the test.

1. **+ Add column** → **Use AI**.
2. Prompt:
   > *You are sorting a Nigerian company into one outbound segment. Decide from what the company actually does, not from its name or its LinkedIn industry label alone.*
   >
   > *Company: {{Company Short}} ({{Company Domain}}). LinkedIn industry: {{Industry}}. Employees: {{Employees}}. Description: {{Description}}. It recently advertised this job: {{Role Title}}.*
   >
   > *Segments:*
   > *- S1: makes or distributes fast-moving consumer goods (food, drinks, household or personal-care products), or wholesales them to retailers and distributors.*
   > *- S2: runs a chain of restaurants, quick-service outlets, supermarkets or retail stores with physical locations.*
   > *- S3: logistics, freight, haulage, shipping, ports, or industrial manufacturing that is not consumer goods.*
   > *- S4: sells services or software to other businesses: agencies, professional services firms (other than accounting firms), B2B software and SaaS.*
   > *- S5: a bank, microfinance bank, insurer, fintech, payments or remittance company.*
   > *- excluded: a recruitment, staffing or HR outsourcing firm; an accounting, audit or tax-advisory firm; a government ministry, agency, commission or other public body.*
   > *- unclear: the information isn't enough to choose, or none of the above fits.*
   >
   > *Rules: a consumer-goods manufacturer is S1, not S3. A restaurant or retail brand with stores is S2 even if it also manufactures. If two segments fit, choose the one that describes most of its revenue. Don't guess: use unclear.*
   >
   > *evidence: one short quote or fact from the description that supports your answer. Empty if unclear.*
3. Output format: **JSON**, with exactly these fields:
   - `segment`: text, must be one of `S1`, `S2`, `S3`, `S4`, `S5`, `excluded`, `unclear`
   - `evidence`: text
4. **Run condition:** `{{Pre-check OK?}} === true && !{{Industry Exclusion}}`
5. Run on **3 companies you can judge yourself**: an FMCG company, a restaurant or supermarket chain, and a services or software company. Read each answer and its evidence. If one is wrong, fix the prompt and re-run the same 3.
6. Then run on the rest.

#### 6.3b `Segment (web)`: Claygent, only when 6.3 can't decide

1. **+ Add column** → **Claygent**.
2. Same prompt as 6.3, with this line added at the start: *"Visit {{Company Domain}}, mainly the About, Products, Locations and Careers pages, and base your answer on what you find there."*
3. Same JSON output format as 6.3.
4. **Run condition:** `{{Pre-check OK?}} === true && !{{Industry Exclusion}} && ({{Segment (AI)}}?.segment === "unclear" || !{{Description}})`
5. Run on **1 row**, read the answer against the website yourself, then the rest.

#### 6.3c `Segment` (free formula)

| Column | Plain English | Formula |
|---|---|---|
| `Segment` | The web answer if there is one, otherwise the AI answer, otherwise blank | `{{Segment (web)}}?.segment \|\| {{Segment (AI)}}?.segment \|\| ""` |

> **What `unclear` means for routing:** the spec drops S5, `excluded` and `unclear` (section 2). An unclear company gets no email. That's the safe side: every cell's copy is written for one segment, and a wrong segment means a wrong email.

**Check:** filter `Segment` = S1, S2, S3 and S4 in turn, and read the `evidence` for each. Would you agree with every one?
**Cost:** Use AI about **1 Action plus a small AI cost per company**. Claygent costs more per row, but only runs on the unclear ones.

### 6.4 `Places`: store count for S2 only (signal 4)

**Why:** S2 companies must show multi-location evidence (spec section 2), and cells 2, 6 and 10 talk about stores. Google Places gives a count of locations. One call returns up to 20 results, which is enough for the "10 or more" test (spec section 3).

1. **+ Add column** → **HTTP API** (may be called "HTTP API request").
2. Method: **POST**. URL: `https://places.googleapis.com/v1/places:searchText`
3. Headers:
   - `Content-Type`: `application/json`
   - `X-Goog-Api-Key`: your Google Places API key (store it as a Clay secret if your plan offers that, so it isn't visible in the table)
   - `X-Goog-FieldMask`: `places.displayName,places.websiteUri`
4. Body:
```json
{ "textQuery": "{{Company Short}} Nigeria", "regionCode": "NG" }
```
5. **Run condition:** `{{Segment}} === "S2" && {{Pre-check OK?}} === true`
6. Run on **1 row**. Open the cell: you should see a `places` list with names and websites. Compare it with Google Maps.
7. Then run on the rest.

Then add the formulas:

| Column | Plain English | Formula |
|---|---|---|
| `Places Count` | Number of places whose name contains Company Short, or whose website contains Company Domain. Blank if Places didn't run | `{{Places}} ? ({{Places}}?.places \|\| []).filter(p => (!!{{Company Short}} && (p.displayName?.text \|\| "").toLowerCase().includes({{Company Short}}.toLowerCase())) \|\| (!!{{Company Domain}} && (p.websiteUri \|\| "").toLowerCase().includes({{Company Domain}}.toLowerCase()))).length : null` |
| `Location Count Cluster` | unknown if Places Count is blank, 10_plus if it's 10 or more, under_10 otherwise | `{{Places Count}} === null ? "unknown" : {{Places Count}} >= 10 ? "10_plus" : "under_10"` |

> **Why the name filter:** a search for "Chicken Republic Nigeria" can also return unrelated places nearby. Counting only matching names or websites stops other businesses inflating the count.

**Check:** for one S2 company, count its branches on Google Maps yourself. `Location Count Cluster` should agree.
**Cost:** about **1 Action per S2 company** in Clay, plus Google's charge per call on your Google account.

---

## Part 7. The company gate

**Why:** decide once, per company, whether it's worth finding people there (spec section 2: operates in Nigeria, segment S1 to S4 plus fit evidence; S2 needs multi-location evidence). Free.

| Column | Plain English | Formula |
|---|---|---|
| `Operates in Nigeria?` | True if Nigerian Post is true, or HQ Country mentions Nigeria | `{{Nigerian Post?}} === true \|\| /nigeria/i.test({{HQ Country}} \|\| "")` |
| `Fit Evidence?` | For S2: true if Location Count Cluster is 10_plus or Mentions Locations is true. For S1, S3, S4: true if Mentions Locations or Mentions FX is true | `{{Segment}} === "S2" ? ({{Location Count Cluster}} === "10_plus" \|\| {{Mentions Locations?}} === true) : ({{Mentions Locations?}} === true \|\| {{Mentions FX?}} === true)` |
| `Company Ready?` | True if Pre-check OK, no Industry Exclusion, Operates in Nigeria, Segment is S1 to S4, and Fit Evidence is true | `{{Pre-check OK?}} === true && !{{Industry Exclusion}} && {{Operates in Nigeria?}} === true && ["S1", "S2", "S3", "S4"].includes({{Segment}}) && {{Fit Evidence?}} === true` |

Then create a view: view dropdown at the top of `Companies` → **+ New view** → name it `Ready for people` → filter `Company Ready?` = true.

**Check:** open every `Company Ready?` = false row and say out loud which rule dropped it. Open every true row: is this a company Duplo would want to talk to?
**Cost:** free.

---

## Part 8. Find the buyers (People table)

**Why:** spec section 2 (Recipient): one **champion** (finance operations, treasury or AP lead) and one **economic buyer** (CFO, Head of Finance, Finance Director or Financial Controller) per company. CEO, Founder or MD only when no finance leader is found. Never the person in the vacant role. Searching is **free**.

### 8.1 Search people at the ready companies

1. In the workbook: **+ Add table** → **Find people**.
2. At the top of the filters, choose to find people **at companies from a table** (may be called "Companies from table" or "Search companies in a table"). Pick table `Companies`, view `Ready for people`.
   > **Why a view and not pasted domains:** the search stays tied to the view, so it always searches exactly the companies that passed. Pasted domains are a snapshot.
3. Set:

| Filter | Set it to | Why |
|---|---|---|
| **Job title: include** (current job) | CFO · Chief Financial Officer · Head of Finance · Finance Director · Director of Finance · Financial Controller · VP Finance · Operations Lead · Operations Manager · Operations Associate · Finance Operations · Treasury Manager · Treasury Analyst · Treasury Lead · Head of Treasury · Accounts Payable Lead · Accounts Payable Manager · Accounts Payable Supervisor · Accounts Payable Officer · AP Manager · AP Lead · Head of Accounts · Finance Manager · CEO · Chief Executive Officer · Founder · Co-Founder · Managing Director | Every title in the spec's "Persona title match" table |
| **Person location: country** | Nigeria | Spec section 2 (Geo) |

4. Look at the **total count** above the preview and write it down. This is your free volume check.
5. Import. Name the table `People`.
6. **Turn Auto-run OFF** on `People`.
7. Click any cell in the search source column. Find the person's **company domain** (inside the matched job, under company → domain) → **Add as column** → rename it `Company Domain`, type URL. Make sure `First Name`, `Job Title` and `LinkedIn Profile` are columns too (Add as column if not).
8. Table settings → **Deduplicate** → choose `LinkedIn Profile`.

> One domain can match several companies in Clay's database. Compare the number of companies in the results with the `Ready for people` view's row count. People whose company doesn't come back as ready in 8.3 are dropped there.

**Check:** open 3 LinkedIn profiles: right company, right kind of title?
**Cost:** free.

### 8.2 `Persona Raw` (free)

- **Plain English:** *"economic_buyer if Job Title matches the CFO / head of finance / finance director / financial controller / VP finance words. Otherwise champion if it matches the operations, finance operations, treasury, accounts payable, head of accounts or finance manager words, or AP as a capital word followed by lead, manager or officer. Otherwise ceo_fallback if it matches CEO, chief executive, founder or managing director. Otherwise blank."*
- **Formula:**
```javascript
/\bCFO\b|chief financial officer|head of finance|finance director|director,? (of )?finance|financial controller|\bVP,? finance/i.test({{Job Title}} || "") ? "economic_buyer"
: (/operations (lead|manager|associate)|finance operations|treasury (manager|analyst|lead)|head of treasury|accounts payable (lead|manager|supervisor|officer)|head of accounts|finance manager/i.test({{Job Title}} || "") || /\bAP ([Ll]ead|[Mm]anager|[Oo]fficer)/.test({{Job Title}} || "")) ? "champion"
: /\bCEO\b|chief executive|founder|managing director/i.test({{Job Title}} || "") ? "ceo_fallback"
: ""
```
- **Check:** "Chief Financial Officer" → economic_buyer. "Head of Treasury" → champion. "Founder & CEO" → ceo_fallback. "Marketing Manager" → blank.

#### `Persona Rank` (free)

**Why:** when two people match one persona at the same company, the spec's rank table (section 2, "Persona title match") decides. Lower wins.

- **Plain English:** *"For economic_buyer: 1 for CFO or chief financial officer, 2 for finance director, director of finance, head of finance or VP finance, otherwise 3. For ceo_fallback: 1 for CEO or chief executive, 2 for managing director, otherwise 3. For champion: 1 for any treasury title, 2 for accounts payable or AP lead/manager/officer (AP in capitals), 3 for finance operations, head of accounts or finance manager, otherwise 4. Blank if Persona Raw is blank."*
- **Formula:**
```javascript
{{Persona Raw}} === "economic_buyer"
  ? (/\bCFO\b|chief financial officer/i.test({{Job Title}} || "") ? 1 : /finance director|director,? (of )?finance|head of finance|\bVP,? finance/i.test({{Job Title}} || "") ? 2 : 3)
: {{Persona Raw}} === "ceo_fallback"
  ? (/\bCEO\b|chief executive/i.test({{Job Title}} || "") ? 1 : /managing director/i.test({{Job Title}} || "") ? 2 : 3)
: {{Persona Raw}} === "champion"
  ? (/treasury/i.test({{Job Title}} || "") ? 1 : (/accounts payable/i.test({{Job Title}} || "") || /\bAP ([Ll]ead|[Mm]anager|[Oo]fficer)/.test({{Job Title}} || "")) ? 2 : /finance operations|head of accounts|finance manager/i.test({{Job Title}} || "") ? 3 : 4)
: null
```
- **Check:** "Chief Financial Officer" → 1. "Financial Controller" → 3. "Treasury Analyst" → 1. "Operations Manager" → 4. "Managing Director" → 2.

### 8.3 Bring company facts to each person (lookup)

1. **+ Add column** → **Lookup single row in other table** → table `Companies`, match `Company Domain` = `{{Company Domain}}`. Name it `Company Facts`. Run on all rows (free).
2. From one cell, **Add as column**: `Company Ready?`, `Company Short`, `Role Family`, `Role Title`, `Segment`, `Mentions FX?`, `Hiring Volume Cluster`.

Then:

| Column | Plain English | Formula |
|---|---|---|
| `Vacant Role?` | True if this person's Job Title, lowercased and trimmed, is the same as the company's Role Title, lowercased and trimmed | `({{Job Title}} \|\| "").toLowerCase().trim() === ({{Role Title}} \|\| "").toLowerCase().trim()` |
| `Candidate?` | True if Company Ready is true, Persona Raw is not blank, Vacant Role is not true and Still Employed is not NO | `{{Company Ready?}} === true && {{Persona Raw}} !== "" && {{Vacant Role?}} !== true && {{Still Employed?}} !== "NO"` |

`Still Employed?` is built in 8.6. Until then, leave the last part out of the formula and add it back after 8.6.

### 8.4 Pick one person per persona, per company (in Companies)

**Why:** spec section 7: "Up to one person per persona". The CEO fallback depends on whether a finance leader was found at the company, which only the company row can see.

In `Companies`:

1. **+ Add column** → **Lookup multiple rows in other table** → table `People`, match `Company Domain` = `{{Company Domain}}`. Name it `People Found`. Run on all rows (free).
2. Add these formulas (same note as 5.5: check the field names in one real cell first):

| Column | Plain English | Formula |
|---|---|---|
| `Candidates` | The rows in People Found where Candidate is true | `(Array.isArray({{People Found}}) ? {{People Found}} : ({{People Found}}?.records \|\| [])).filter(r => r["Candidate?"] === true)` |
| `Finance Leader Found?` | True if any candidate's Persona Raw is economic_buyer | `{{Candidates}}.some(r => r["Persona Raw"] === "economic_buyer")` |
| `Chosen Economic Buyer` | LinkedIn Profile of the economic_buyer candidate with the lowest Persona Rank; if there is none, of the ceo_fallback candidate with the lowest Persona Rank; otherwise blank | `(({{Candidates}}.filter(r => r["Persona Raw"] === "economic_buyer").sort((a, b) => (a["Persona Rank"] \|\| 9) - (b["Persona Rank"] \|\| 9))[0]) \|\| ({{Candidates}}.filter(r => r["Persona Raw"] === "ceo_fallback").sort((a, b) => (a["Persona Rank"] \|\| 9) - (b["Persona Rank"] \|\| 9))[0]) \|\| {})["LinkedIn Profile"] \|\| ""` |
| `Chosen Champion` | LinkedIn Profile of the champion candidate with the lowest Persona Rank, otherwise blank | `({{Candidates}}.filter(r => r["Persona Raw"] === "champion").sort((a, b) => (a["Persona Rank"] \|\| 9) - (b["Persona Rank"] \|\| 9))[0] \|\| {})["LinkedIn Profile"] \|\| ""` |

On a tie in rank, the person the search returned first wins (spec section 2). Note that `Finance Leader Found?` counts any finance leader the search found, even one later marked not employed: if the only finance leader turns out to have left, re-run 8.4 and the CEO fallback is picked.

### 8.5 `Recipient Persona` (back in People)

1. In `People`, re-run the `Company Facts` lookup (so it picks up the new Companies columns) and **Add as column**: `Chosen Economic Buyer`, `Chosen Champion`.
2. Add the formula:

| Column | Plain English | Formula |
|---|---|---|
| `Recipient Persona` | economic_buyer if this person's LinkedIn Profile is the Chosen Economic Buyer, champion if it is the Chosen Champion, otherwise blank | `{{LinkedIn Profile}} && {{LinkedIn Profile}} === {{Chosen Economic Buyer}} ? "economic_buyer" : {{LinkedIn Profile}} && {{LinkedIn Profile}} === {{Chosen Champion}} ? "champion" : ""` |

**Check:** each ready company has at most one economic_buyer and one champion. A company with a CFO found has no CEO chosen. A company with no finance leader has its CEO, Founder or MD chosen as economic_buyer. A company with both a CFO and a Financial Controller has the CFO chosen.
**Cost:** free.

### 8.6 `Still Employed?`: check the chosen people before paying for emails

**Why:** Clay's people search can lag by months. The spec (section 2, Recipient, and section 3, "Still employed") says each chosen recipient is re-checked, and only `YES` gets an email. It runs on at most 2 people per company.

1. In `People`: **+ Add column** → **Enrich Person** (may be called "Enrich person from LinkedIn profile"). Input: `{{LinkedIn Profile}}`.
2. **Run condition:** `{{Recipient Persona}} !== ""`
3. Run on **1 row**. Open the cell and find the person's **current** job (often the first item under experience, with no end date). **Add as column**: its company domain (`Current Company Domain`), its company name (`Current Company`) and its end date (`Current End Date`). If the cell has no domain, add the company name only.
4. Then run on the rest of the chosen people.

| Column | Plain English | Formula |
|---|---|---|
| `Still Employed?` | Blank if Enrich Person hasn't run. NO if Current End Date is filled. YES if Current Company Domain equals Company Domain, or Current Company (lowercased) contains Company Short (lowercased). NO if there is a current company and it doesn't match. REVIEW if there is no current company | `!{{Enrich Person}} ? "" : {{Current End Date}} ? "NO" : (({{Current Company Domain}} && String({{Current Company Domain}}).toLowerCase().replace(/^www\./, "") === ({{Company Domain}} \|\| "").toLowerCase()) \|\| ({{Current Company}} && {{Company Short}} && String({{Current Company}}).toLowerCase().includes({{Company Short}}.toLowerCase()))) ? "YES" : {{Current Company}} ? "NO" : "REVIEW"` |

5. Now add `&& {{Still Employed?}} !== "NO"` to `Candidate?` (8.3), if you left it out.
6. If any row is `NO`: re-run `People Found` in `Companies` (8.4) and `Company Facts` in `People` (8.5). The next-ranked person becomes the chosen one. Run Enrich Person on that new row only (the run condition already limits it).

**Check:** open 2 YES rows and 1 NO row on LinkedIn. Is each answer right? `REVIEW` rows go to the `Still employed review` view (Part 12) and are not contacted until someone checks them.
**Cost:** about **1 Action per chosen person** (up to 2 per company).

### 8.7 People not found? Claygent fallback (optional)

The spec allows Claygent to find people (section 3). Use it only for ready companies where the search found nobody.

1. In `Companies`: **+ Add column** → **Claygent**.
2. Prompt:
   > *Find the most senior finance person at {{Company Short}} ({{Company Domain}}) in Nigeria: CFO, Head of Finance, Finance Director or Financial Controller. Use the company website and public LinkedIn profiles. Return their full name, current job title and LinkedIn profile URL. If you can't find one with a public LinkedIn profile, return empty fields. Don't guess names.*
3. Output **JSON**: `full_name`, `job_title`, `linkedin_url` (text), `evidence` (text).
4. **Run condition:** `{{Company Ready?}} === true && !{{Chosen Economic Buyer}} && !{{Chosen Champion}}`
5. Run on **1 row**, check the person on LinkedIn, then the rest.
6. Add **Send table data** to `People` (map name, title, LinkedIn Profile, Company Domain), run condition: `!!{{Claygent column}}?.linkedin_url`. Then re-run 8.2 to 8.6 for those rows.

**Cost:** Claygent costs more per row (it browses); only on ready companies with nobody found.

---

## Part 9. Route each person to a cell

### 9.1 `Cell`

The spec's 12 cells are role family x segment (section 5): tax cells 1 to 4, payables cells 5 to 8, build-out cells 9 to 12, in segment order S1, S2, S3, S4.

- **Plain English:** *"If Role Family is set and Segment is S1 to S4: start from 0 for tax_einvoicing, 4 for payables_treasury, 8 for finance_buildout, add 1 for S1, 2 for S2, 3 for S3, 4 for S4, and return the number as text. Otherwise blank."*
- **Formula:**
```javascript
({{Role Family}} && ["S1", "S2", "S3", "S4"].includes({{Segment}}))
  ? String({"tax_einvoicing": 0, "payables_treasury": 4, "finance_buildout": 8}[{{Role Family}}] + ["S1", "S2", "S3", "S4"].indexOf({{Segment}}) + 1)
  : ""
```
- **Check:** payables_treasury + S2 → "6". tax_einvoicing + S1 → "1". finance_buildout + S4 → "12".

### 9.2 `Ready to Contact?`

Every check from the spec in one column. Only rows with **true** get an email lookup and copy.

- **Plain English:** *"True if Company Ready is true, Recipient Persona is not blank, Vacant Role is not true, Still Employed is YES and Cell is not blank."*
- **Formula:**
```javascript
{{Company Ready?}} === true && {{Recipient Persona}} !== "" && {{Vacant Role?}} !== true && {{Still Employed?}} === "YES" && {{Cell}} !== ""
```

The spec has no held cells: all 12 cells can send once launch is approved.

**Check:** filter `Ready to Contact?` = true. Open every row. Would you be happy for each of these people to get the email?
**Cost:** free.

---

## Part 10. Find and verify the work email

**Why:** we only look up emails for people we will actually contact. This is usually the most expensive step.

> **Provider order is still TO DECIDE** (spec section 3): it waits on the 20-company Nigerian coverage test. For the 25-post test you can use the playbook order below; revisit it once the test is done.

1. **+ Add column** → **Find work email** (Clay's email waterfall).
2. Inputs: full name `{{Full Name}}`, company domain `{{Company Domain}}`, LinkedIn `{{LinkedIn Profile}}`.
3. Providers, in the spec's playbook order: **Prospeo, Icypeas, Leadmagic, Findymail**. Put any you've connected with your own key first.
4. Turn on **validation** (the spec names Bounceban; use it if your waterfall offers it, otherwise Clay's built-in validation). Choose the strict setting: **don't accept "catch-all" or "risky"** (the spec's catch-all policy is still TO DECIDE, so strict is the safe default).
5. **Run condition:** `{{Ready to Contact?}} === true`
6. Run on **1 row**. Read the result: an email, plus a status such as "valid".
7. Then run on the rest of the `Ready to Contact?` rows.
8. From the waterfall, **Add as column**: `Work Email` (type Email) and `Email Status`.

Then add:

| Column | Plain English | Formula |
|---|---|---|
| `Email Domain Matches?` | True if the part of Work Email after @ equals Company Domain | `({{Work Email}} \|\| "").split("@")[1]?.toLowerCase() === ({{Company Domain}} \|\| "").toLowerCase()` |

**Check:** every row with an email has status valid. Rows where `Email Domain Matches?` is false go to the `Email review` view. Rows with no valid email stay in the table: the spec sends them **LinkedIn only** (section 7).
**Cost:** Actions plus Data Credits **for each provider step that actually runs**.

---

## Part 11. Write the email and LinkedIn lines

**Why:** the spec's copy is built from lines, and each line changes with the row's role family, cell or segment. Every version is already written and approved (spec "Copy" section), so **these are formulas, not AI**. Free, and identical every time.

Add these columns in `People`. Each one starts with `!{{Ready to Contact?}} ? "" :`, so rows that won't be contacted stay blank. The wording inside the quotes is copied **exactly** from the spec's Copy section. Don't edit it here: change the spec first, then the formula.

For each one, paste the plain English into the formula's **Use AI** helper and keep it as the column description, then compare what Clay wrote with the formula below.

`{{Company Short}}` is the spec's `{{company_name}}`, `{{Role Title}}` is `{{role_title}}`, `{{First Name}}` is `{{first_name}}`.

### 11.1 Email 1

#### `e1l1`: the signal line (routes on Role Family)

- **Plain English:** *"If Ready to Contact is false, leave blank. If Role Family is tax_einvoicing, write: You're hiring for the [Role Title] role right as NRS e-invoicing is being phased in by business size. Otherwise write: You're hiring for the [Role Title] role at [Company Short]."*
- **Formula:**
```javascript
!{{Ready to Contact?}} ? "" :
{{Role Family}} === "tax_einvoicing"
  ? "You're hiring for the " + {{Role Title}} + " role right as NRS e-invoicing is being phased in by business size."
  : "You're hiring for the " + {{Role Title}} + " role at " + {{Company Short}} + "."
```
- **Check:** the role title reads naturally inside the sentence (no codes, no city).

#### `e1l2`: the situation line (routes on Cell; cells 7 and 8 also on Mentions FX?)

- **Plain English:** *"If Ready to Contact is false, leave blank. Otherwise pick the approved situation line for the Cell from the spec's e1l2 list; for cells 7 and 8, pick the mentions_fx true or false version using Mentions FX."*
- **Formula:**
```javascript
!{{Ready to Contact?}} ? "" :
({
  "1": "Once it reaches you, each invoice to your distributors and retailers will need an NRS reference number before it goes out.",
  "2": "Across your stores, supplier invoices probably add up fast, and an invoice that isn't cleared can cost you the input VAT on it.",
  "3": "Part of that job is probably connecting your ERP to the NRS, which has to go through an accredited Systems Integrator or Access Point Provider.",
  "4": "If you invoice larger companies, I'd imagine they will want NRS-cleared invoices, since an invoice that isn't cleared can cost them the input VAT on it.",
  "5": "My guess is whoever takes it will be paying a long list of suppliers and keeping an eye on cash across more than one bank.",
  "6": "With each store raising its own vendor bills, I'd imagine a big part of that job is getting approvals and payments through on time.",
  "7": {{Mentions FX?}} === true
    ? "From the job post, some contractor and vendor payments probably go out in foreign currency too."
    : "I'd guess that job means paying a long list of contractors and vendors every month.",
  "8": {{Mentions FX?}} === true
    ? "From the job post, I'd guess that includes paying some contractors outside Nigeria."
    : "In a services business, I'd guess that means contractors, salaries and vendor bills, each needing someone's sign-off.",
  "9": "When you collect from lots of retailers, my guess is a big part of the new hire's week will be matching each payment to the retailer who sent it.",
  "10": "With spending happening in every store, I'd imagine one of the first asks of that hire is a clear view of where it goes.",
  "11": "If payments go out both locally and abroad, my guess is a good share of that job is reconciling across separate bank portals.",
  "12": "That's often the stage where a growing services business puts more structure around approvals and spend."
})[{{Cell}}] || ""
```
- **Check:** one row from cell 7 with Mentions FX true and one with false get different lines. No ready row is blank.

#### `e1l3`: the value prop (routes on Role Family)

- **Plain English:** *"If Ready to Contact is false, leave blank. Otherwise pick the approved e1l3 line for the Role Family."*
- **Formula:**
```javascript
!{{Ready to Contact?}} ? "" :
({
  "tax_einvoicing": "Duplo is licensed by the NRS as both a Systems Integrator and an Access Point Provider, so invoices are cleared, paid and reconciled in one system.",
  "payables_treasury": "Duplo runs payments, spend, NRS e-invoicing and treasury on one platform, and can pay up to 500 recipients at a time.",
  "finance_buildout": "Duplo runs payments, spend, NRS e-invoicing and treasury on one platform, so a growing finance team works from one place."
})[{{Role Family}}] || ""
```

#### `social_proof` (routes on Segment)

These are the spec's `{{social_proof_s1}}` to `{{social_proof_s4}}`, from `context/messaging/facts.md`.

- **Plain English:** *"If Ready to Contact is false, leave blank. Otherwise pick the approved social proof line for the Segment."*
- **Formula:**
```javascript
!{{Ready to Contact?}} ? "" :
({
  "S1": "Heineken is one of the companies on Duplo today.",
  "S2": "Eat'N'Go, which operates Domino's Pizza, Cold Stone Creamery and Pinkberry, runs payments and approvals for over 70 of its stores on Duplo.",
  "S3": "Maersk, DP World and Krones are among the 1,000+ businesses on Duplo.",
  "S4": "Prunet Digital, a Lagos agency, moved its approvals off WhatsApp and onto Duplo, and put it simply: \"Duplo gave us our time back.\""
})[{{Segment}}] || ""
```
- **Check:** the S4 line shows the quote marks, not backslashes. Names are spelt exactly as in facts.md ("Eat'N'Go").

### 11.2 Email 2

#### `e2l1`: new value (routes on Role Family)

```javascript
!{{Ready to Contact?}} ? "" :
({
  "tax_einvoicing": "Your invoice data passes through whoever connects you to the NRS, so security probably matters as much as compliance.",
  "payables_treasury": "The same payout run on Duplo covers 80+ currencies across 160+ countries, not only naira.",
  "finance_buildout": "Setting this up before the new hire starts is usually easier than moving them onto it later."
})[{{Role Family}}] || ""
```
- **Plain English:** *"If Ready to Contact is false, leave blank. Otherwise pick the approved e2l1 line for the Role Family."*

#### `e2l2`: proof (routes on Role Family; build-out also on Segment)

- **Plain English:** *"If Ready to Contact is false, leave blank. Tax: the certifications line. Payables: the $1bn volume line. Build-out and S4: the PressOne Africa line. Build-out and S1, S2 or S3: the $1bn volume line."*
- **Formula:**
```javascript
!{{Ready to Contact?}} ? "" :
{{Role Family}} === "tax_einvoicing"
  ? "Duplo holds ISO 27001 and 22301, is PCI DSS and NDPR compliant, and holds a CBN PSSP licence."
  : ({{Role Family}} === "finance_buildout" && {{Segment}} === "S4")
    ? "PressOne Africa, which grew from managing 10 businesses to supporting thousands, put it this way: \"Invest in structure early.\""
    : "Over $1bn in annualised payment volume now runs through Duplo."
```

### 11.3 Email 3

#### `e3l1`: referral line (routes on Role Family)

- **Plain English:** *"If Ready to Contact is false, leave blank. Otherwise pick the approved e3l1 line for the Role Family, with Company Short inserted."*
- **Formula:**
```javascript
!{{Ready to Contact?}} ? "" :
({
  "tax_einvoicing": "If e-invoicing sits with someone else at " + {{Company Short}} + ", I'm happy to take this to them instead.",
  "payables_treasury": "If vendor payments sit with someone else at " + {{Company Short}} + ", I'm happy to take this to them instead.",
  "finance_buildout": "If finance tools are someone else's call at " + {{Company Short}} + ", I'm happy to take this to them instead."
})[{{Role Family}}] || ""
```

### 11.4 LinkedIn DM1

#### `dm1_line` (routes on Role Family; build-out also on Hiring Volume Cluster)

- **Plain English:** *"If Ready to Contact is false, leave blank. Otherwise pick the approved DM1 line for the Role Family; for finance_buildout, pick the team_growing or single_hire version using Hiring Volume Cluster."*
- **Formula:**
```javascript
!{{Ready to Contact?}} ? "" :
{{Role Family}} === "tax_einvoicing"
  ? {{First Name}} + ", is the new " + {{Role Title}} + " going to own e-invoicing at " + {{Company Short}} + ", or does that sit with the wider finance team?"
  : {{Role Family}} === "payables_treasury"
    ? {{First Name}} + ", will the new " + {{Role Title}} + " mainly run vendor payments at " + {{Company Short}} + ", or reconciliation as well?"
    : {{Hiring Volume Cluster}} === "team_growing"
      ? {{First Name}} + ", with more than one finance role open at " + {{Company Short}} + ", is the team taking on new areas or mainly adding capacity?"
      : {{First Name}} + ", is the " + {{Role Title}} + " hire part of a wider build-out of the finance team at " + {{Company Short}} + "?"
```

DM2 is static (spintax only), so it goes straight into the LinkedIn tool, not into Clay.

### 11.5 Read the whole sequence

Pick **three ready rows from different cells** (for example one tax, one payables, one build-out). For each, paste the lines into a document in the spec's order:

- **Email 1:** first name, `e1l1`, `e1l2`, `e1l3`, `social_proof`, one CTA option, signature.
- **Email 2:** first name, `e2l1`, `e2l2`, one CTA option, signature.
- **Email 3:** first name, `e3l1`, one referral question, one sign-off line, signature.
- **DM1:** `dm1_line`.

Read each one out loud. If any line sounds wrong for that person, find which column produced it and fix the column's inputs (usually `Role Title` or `Company Short`), not the wording.

> **Spintax stays in the sequencer, not in Clay.** The subject options, CTAs ("Worth a look before the new hire starts?" and its variants), Email 3's closing lines and DM2 contain `{option|option}` spintax. Put those directly in the sequencer template. Sequencers don't process spintax that arrives inside a Clay variable.

**Check:** no ready row has a blank line. Names, titles and companies read naturally.
**Cost:** free.

---

## Part 12. Views for the operator

**Why:** someone opening these tables later should see what matters without understanding every column.

| Table | View | Filter | Who uses it |
|---|---|---|---|
| `People` | `Ready to send: email` | `Ready to Contact?` = true AND `Email Status` = valid AND `Email Domain Matches?` = true | The person loading the email sequencer |
| `People` | `Ready to send: LinkedIn only` | `Ready to Contact?` = true AND (`Work Email` is empty OR `Email Status` is not valid) | The person loading the LinkedIn tool |
| `People` | `Email review` | `Ready to Contact?` = true AND `Email Domain Matches?` = false | Check by hand |
| `People` | `Champions` / `Economic buyers` | `Recipient Persona` = champion / economic_buyer | Loading the two campaigns (Part 13) |
| `People` | `Still employed review` | `Recipient Persona` is not empty AND `Still Employed?` = REVIEW | Check by hand on LinkedIn |
| `Companies` | `Ready for people` | `Company Ready?` = true | Feeds the people search (Part 8) |
| `Companies` | `Dropped` | `Company Ready?` = false | Spot-checking the gates |
| `Employers` | `Domain review` | `Company Domain` is empty AND `Domain (web)` confidence = low | Fixing domains by hand (`Domain Override`) |
| `Job Posts` | `Dropped posts` | `Post Passes?` = false | Spot-checking the free checks |

In the ready views, hide helper formulas (`Qualifying Posts`, `Candidates`, `Days Since Posted`…) and keep: name, title, company, persona, cell, email, and the copy lines. **Don't hide paid columns or lookups**: they show where the data came from.

---

## Part 13. Connect the sequencer

**Build this, but don't run it.** The spec is not sendable yet: the sequencer (Instantly or PlusVibe), the LinkedIn tool, the catch-all policy and the economic buyer's start offset are all TO DECIDE (spec section 7), and launch needs `/campaign-qa`, `/inbox-placement-test` and the user's approval.

1. In the sequencer, once chosen, create **two** campaigns and **leave them paused**:
   - `Duplo · W3 · Champions`
   - `Duplo · W3 · Economic buyers` (starts after the champion campaign, offset TO DECIDE; spec section 5 says both recipients get the same copy in v1)
2. In each template, follow the spec's Copy section:
   - **Email 1 subject:** the three rotated subjects (`{{company_name}} finance hire`, `finance hire at {{company_name}}`, `{{company_name}} finance team`), using the sequencer's subject variants.
   - **Email 1 body:** `{{first_name}},`, then `{{e1l1}}`, `{{e1l2}}`, `{{e1l3}}`, `{{social_proof}}`, the CTA spintax and `{{sender_signature}}`.
   - **Email 2 (day 3) and Email 3 (day 10):** same thread, `Re:` subject, bodies as in the spec.
   - `{{sender_signature}}` is set per inbox in the sequencer.
3. In `People`: **+ Add column** → the sequencer's "Add lead to campaign" action (one column per campaign).
4. Map: email `{{Work Email}}`, first name `{{First Name}}`, and custom fields `company_name` → `{{Company Short}}`, `e1l1`, `e1l2`, `e1l3`, `social_proof`, `e2l1`, `e2l2`, `e3l1` → the matching columns.
5. **Run condition:** `{{Ready to Contact?}} === true && {{Email Status}} === "valid" && {{Email Domain Matches?}} === true && {{Recipient Persona}} === "champion"` (use `"economic_buyer"` for the second column).
6. **Stop.** On launch day, run it on 1 row, check the lead appears correctly in the paused campaign, then run the rest.

LinkedIn (tool TO DECIDE): when chosen, push `First Name`, `LinkedIn Profile` and `dm1_line`. The connect request is empty, DM1 goes 1 to 2 days after acceptance, and DM2 (static spintax) 3 to 5 days after DM1, **only before Email 3** (spec, DM2 timing rule). A reply on any channel stops every step for that person.

**Cost:** about **1 Action per lead pushed**. The emails themselves cost nothing in Clay.

---

## What it costs

Free: the CSV imports, the Find Jobs search (confirm on your plan, Part 2.1), formulas, lookups, Send table data, the people search, views.

Paid, and only on rows that passed every check before it:

| Step | Runs on | Rough cost |
|---|---|---|
| Role Title (AI) (3.1b, optional) | Posts whose cleaned title is over 60 characters | 1 Action + a small AI cost per post |
| Description (web) Claygent (3.5a, Option A only) | Posts that passed every free check | More per row than Use AI (browses) |
| Domain (lookup) (4.3) | Each employer once (not each post); with Option A, only employers Find Jobs gave no domain | About 1 Action per employer |
| Domain (web) Claygent (4.4) | Only employers the cheap step couldn't match | More per row than Use AI (browses) |
| HubSpot lookup (5.4) | Companies not on the Exclusions list | Depends on your plan: read the counter on 1 row |
| Enrich Company (6.1) | Companies that passed the pre-check | 1 Action per company |
| Segment (AI) (6.3) | Pre-check companies with no industry exclusion | 1 Action + a small AI cost per company |
| Segment (web) Claygent (6.3b) | Only companies the AI marked unclear, or with no description | More per company than Use AI |
| Places HTTP (6.4) | S2 companies only | About 1 Action per company in Clay, plus Google's charge |
| Enrich Person for `Still Employed?` (8.6) | Chosen people only (up to 2 per company) | About 1 Action per person |
| Claygent people fallback (8.7, optional) | Ready companies where the search found nobody | More per company than Use AI |
| Email waterfall (10) | `Ready to Contact?` people only | Actions + Data Credits per provider step that runs |
| Sequencer push (13) | Valid, matching emails only | 1 Action per lead |

Outside Clay: Google Places (per call) bills on its own account. With Option B, Apify (scraper runs) does too.

**Option A changes the example below:** you pay Claygent once per passing post for the description (18 posts in the example), but most employers come with a domain, so the domain steps (4.3, 4.4) shrink to the few without one.

**Example for the 25-post test, Option B** (made-up counts to show the arithmetic; yours will differ): say 18 posts pass Part 3, from 14 employers. Say the cheap domain step matches 10 of them and Claygent finds the other 4. Say 12 companies pass the pre-check, 2 of them need the Claygent segment fallback, 3 are S2, and 7 end up `Company Ready?`. Say 12 people are chosen (up to 2 per company) and all 12 are still employed. That's about 14 (Domain lookup) + 4 (Domain Claygent) + 12 (Enrich Company) + 12 (Segment AI) + 2 (Segment Claygent) + 3 (Places) + 12 (Enrich Person) + (12 x up to 4 waterfall steps) + 12 (push, on launch day only) ≈ **85 to 120 Actions**, plus the HubSpot lookups, a few Data Credits for emails and the AI costs. Claygent rows cost more than 1 Action each, so the real number may be higher.

Watch the Actions counter (top of Clay) before and after each paid step, and write the numbers down. That's your real cost per row.

---

## Final checklist

- [ ] Auto-run is **off** on every table.
- [ ] Every paid column has a **run condition**.
- [ ] Every paid column was tested on **1 row** (AI columns: 2 to 3 rows you could judge) and the cell was read before running more.
- [ ] Option A only: every passing post has a `Job Description` or `found: false`, and `Exclusions` holds every recruiter spotted in the first-run review.
- [ ] `Job Posts` has no duplicate Job URLs; `Employers` has no duplicate Employer Keys; `Companies` has no duplicate domains; `People` has no duplicate LinkedIn profiles.
- [ ] No company is ready whose only posts are remote and whose HQ is outside Nigeria.
- [ ] Every `Ready to Contact?` person has `Still Employed?` = YES.
- [ ] No company from `Exclusions`, and no HubSpot customer, open deal or company contacted in the last 90 days, is `Company Ready?`.
- [ ] No S2 company is ready without multi-location evidence.
- [ ] No "Compliance Officer", recruiter, accounting firm or government post got through.
- [ ] Each ready company has at most one champion and one economic buyer, and nobody whose title equals the vacant role.
- [ ] Three sample sequences (different role families) were read out loud and make sense.
- [ ] Sequencer campaigns exist, **paused**; push columns built and **not run**.
- [ ] Actions spent are written down per step.

---

## When something goes wrong

| What you see | Likely cause | Fix |
|---|---|---|
| Almost every post has `Trigger?` false | `Posted Date` isn't an ISO date, so `Days Since Posted` is blank | Fix the date column in the CSV (or in n8n) to `YYYY-MM-DD`. With Find Jobs, add `Posted Date (ISO)` (Part 2.1, step 3) |
| Find Jobs posts with Location "Remote" all fail `In Nigeria?` | On purpose: LinkedIn isn't a Nigerian board (Part 3.3) | Nothing to fix. If many good posts are remote, raise it as a spec question |
| `Description (web)` returns `found: false` on most posts | LinkedIn blocks the page, or the post has closed | Check 2 URLs in a private browser window. If LinkedIn needs a sign-in, those posts can't get FX or location evidence: ask for the spec change in "Things the spec needs to fix" (item 4), or use Option B |
| A recruiter post passed `Post Passes?` | Its name doesn't sound like an agency, and its domain isn't in `Exclusions` yet | Add it to `Exclusions` with Type = Recruiter (Part 3.4b), re-run `Excluded Domain`. Part 6.2 and the segment AI also catch it later |
| A finance post has a blank `Title Family` | Its title uses a word the regex doesn't know | Note the title. Don't edit the formula alone: add the word to spec signal 2 first, then the formula |
| `Mentions FX?` is true on posts with no foreign currency | A word in the list is too broad for that post | Note the word and the post; the spec says to swap in a Use AI check if it keeps over-matching |
| An employer has the wrong domain | Common company name, or a recruiter post | In `Employers`, type the right domain in `Domain Override` (or leave the employer out), then re-run the `Employer` lookup in `Job Posts` |
| The same company shows up as two employers | The two posts spell the name differently ("GTCO" vs "Guaranty Trust") | Fine: both get the same domain, and `Companies` dedupes on domain |
| Many chosen people come back `NO` from `Still Employed?` | The people search data is stale for Nigeria | Note the rate for the coverage test; the next-ranked person is picked after re-running 8.4 and 8.5 |
| A column ran on every row and spent Actions | Auto-run was on, or no run condition | Turn auto-run off; add the run condition; you can't get Actions back, so note the spend |
| Formula shows an error | A column name changed, or a value is blank | Re-pick the column with `/`; guard blanks with `\|\| ""` |
| Rollup formulas (5.5, 8.4) return nothing | The lookup's list is shaped differently, or the field names inside differ | Open one lookup cell, then paste the plain English into the AI helper so it writes the formula from the real cell |
| Lookup finds nothing | The two domains are written differently (`www.acme.com` vs `acme.com`) | Compare them side by side; retype the Exclusions domain plain |
| `Places Count` is 0 for a known chain | `Company Short` differs from the brand name on Google Maps | Check the `Places` cell; if the brand name differs, note it for the spec (the count only matches name or website) |
| Two economic buyers at one company | `Recipient Persona` compares LinkedIn URLs written differently | Make sure both columns come from the same `LinkedIn Profile` field |
| Email status is "catch-all" or "risky" | The company's mail server accepts everything | Leave it out. The person goes to the LinkedIn-only view |
| A copy line is blank on a ready row | `Cell`, `Role Family` or `Segment` is blank or misspelt | Check the three routing columns on that row |
| `\"` shows inside an email | The quote was typed into a plain text field, not a formula | Keep the line as a formula, exactly as in Part 11 |

---

## Things the spec needs to fix

Found while writing this guide. Items 1 to 4 and 6 to 8 were fixed in the spec on 2026-11-17 (spec "Amendments") and are built into this guide:

- **Fixed:** companies with several posts (Part 5.5); one person per persona by rank (Parts 8.2 and 8.4); domains found once per employer (Part 4); e-invoicing provider reference now points to `competitors.md`; HubSpot properties named (Part 5.4); remote posts (Parts 3.3 and 7); still-employed check (Part 8.6).

Still open:

1. **Section 2, Exclude, customers:** HubSpot is the source of truth, but the Exclusions CSV also carries the publicly named customers. Several (MDS, IMG, SMT, Turret, and the Nigerian entities of Maersk, DP World, Krones and Heineken) need Duplo to confirm the exact company and domain.
2. **Section 3, segment classifier:** the spec says to build it with `/prompt-builder`. This guide gives a draft prompt from the spec's segment definitions; run `/prompt-builder` on it and test on real companies before scaling.
3. **Section 7, still TO DECIDE:** sequencer (Instantly or PlusVibe), LinkedIn tool, email providers and validator, catch-all policy, and the economic buyer's start offset. The build works up to Part 10 without them; Parts 10 and 13 need them before launch.
4. **Section 3, job post source (added 2026-11-18):** the spec names Jobberman and MyJobMag via Apify. This guide adds Clay Find Jobs (LinkedIn posts) as Option A. The spec should say whether Find Jobs is an approved source, and how LinkedIn remote posts count (this guide drops them unless the location names Nigeria). Find Jobs gives no job description, so signals 4 and 5 depend on Part 3.5a fetching it from LinkedIn. If that's blocked, a proposed spec change is to also accept company-level FX and multi-location evidence from an AI read of the Enrich Company description (importer, exporter, branches, depots). Not approved yet.
5. **Section 4, signal 2 (added 2026-11-18):** the title regex misses "Accounting Officer/Manager" and "Finance Specialist/Associate/Business Partner". Proposed: add `accounting (officer|manager|supervisor|lead|assistant|executive)` and `finance (specialist|associate|business partner)` to finance build-out. Not approved yet; Find Jobs returns more of these LinkedIn-style titles. Update 2026-11-19: the live W3 table now searches 46 title keywords (these plus Finance Analyst, Finance Executive, Account Officer and others), with no description-keyword filter, and its `Title Family` also accepts "Account Officer" and "Account Assistant" (the Nigerian name for an accounts role). This took the test from 14 to 28 in-scope companies. The spec should adopt or reject this.
6. **Found in the live build (2026-11-20), see `README.md` in this folder:** the test build accepts company-level fit evidence (from `Segment (AI)` and `Segment (web)`), widens the persona title rules (finance, business or regional controller, treasury officer, accounts manager count; assistants and non-finance operations do not), adds a Claygent people fallback for both personas, and an employment web check when Enrich Person returns nothing. Two practical facts for this guide: Enrich Company takes the company LinkedIn URL (Find Jobs gives it as `company_url`), not the domain; and `Qualifying Posts` must keep only the fields the roll-ups need, because full post rows exceed Clay's cell size limit. 5.4 HubSpot and 6.4 Places were not built (tools not connected). The spec should adopt or reject each.
