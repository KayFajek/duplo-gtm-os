# W3 Clay build: finance, AP and tax hiring (Nigeria)

Test build of [workflow-spec.md](../workflow-spec.md), following [the build guide](w3-finance-ap-tax-hiring-clay-build-guide.md) and its [flow diagram](w3-finance-ap-tax-hiring-clay-flow.png). Built 2026-11-18 to 2026-11-20.

**Clay workbook:** https://app.clay.com/workspaces/1090253/workbooks/wb_0tonznk9eCaAawxD7mq
(View access for reviewers is given from the workbook's Share button.)

No lead data is kept in this repo: no exports, no names, no emails. The counts below are read from the live tables.

## Tables

| Table | One row per | Rows | Auto-run |
|---|---|---|---|
| Finance Leadership, Accounting, Nigeria (Job Posts) | job post from Clay Find Jobs | 84 | off |
| exclusions | excluded company, matched on domain | 64 | off |
| Employers | employer with no domain on its post | 4 | off |
| Companies | company domain | 40 | off |
| People | person (Find People search plus Claygent fallback) | 75 | off |

## Funnel

| Step | Count |
|---|---|
| Find Jobs search, Nigeria, last 90 days | 77 posts (first search), 120 (widened titles) |
| Posts imported | 84 |
| Posts that pass the free checks (`Post Passes?`) | 40 |
| Companies created from passing posts | 40 rows, 27 in scope after exclusions |
| Companies through the company gate (`Company Ready?`) | 15 |
| People found (Find People 70, Claygent fallback 5 after dedupe) | 75 |
| Candidates (right persona, ready company, not the vacant role, still employed) | 41 |
| Recipients (one economic buyer and one champion per company, max) | 20 |
| Ready to Contact | 20 |
| Verified work emails on the company domain (Send Ready) | 6 of 20 (30%) |
| Recorded "not found" (LinkedIn only, spec section 7) | 14 |

Segments of the 27 in-scope companies: S1 5, S2 2, S3 10, S4 3, S5 2, excluded 1, unclear 4. Cells of the 20 ready people: 1 (2), 3 (4), 9 (3), 11 (9), 12 (2).

## Cost per paid step

Read from Clay's cell cost data on 2026-11-20 (`print_cost_report`). Free steps (search, imports, formulas, lookups, Send table data) are not listed.

| Table (Clay credits, table total) | Column | Runs | Cost (USD, Clay's figure) |
|---|---|---|---|
| Job Posts (96.9) | Description (Web), Claygent | 51 | $3.14 |
| Employers (7.6) | Domain (web), Claygent | 4 | $0.22 |
| Companies (79.7) | Finance Ops Person (web), Claygent | 9 | $1.05 |
| | Finance Leader (web), Claygent | 7 | $0.75 |
| | Segment (web), Claygent fallback | 16 | $0.65 |
| | Enrich Company | 27 | $0.19 |
| | Segment (AI), Use AI gpt-4.1-mini | 27 | $0.08 |
| People (38.8) | Enrich Person | 21 | $0.15 |
| | Find Work Email (Prospeo) | 20 | $0.14 |
| | Find Work Email (Findymail) | 16 | $0.11 |
| | Still Employed (web), Claygent | 1 | $0.07 |
| | Find Work Email (LeadMagic) | 16 | $0.07 |
| | Find Work Email (Icypeas) | 18 | $0.05 |
| **Total** | | | **223.0 credits, $6.65** |

Clay reports credits per table and dollars per column, so per-column credits are not shown. Job Posts includes 10 descriptions run by hand before the API build and 2 re-runs. Cost per ready person: about 11 credits ($0.33). Cost per verified email: about 37 credits ($1.11).

## HubSpot check (added 2026-11-24)

- **5.4 HubSpot check** built on Companies: `HubSpot Lookup` (HubSpot "Look up object", Company, filter Company Domain Name = `Company Domain`, run only when `Exclusion Match` is empty), then `HubSpot Lifecycle`, `HubSpot Last Contacted`, `HubSpot Open Deals` and `HubSpot Block?` (customer, open deal above 0, or contacted in the last 90 days). `Pre-check OK?` now includes `HubSpot Block? !== true` (guide 5.7).
- Result: 27 companies looked up, 0 found in HubSpot, 0 blocked; `Company Ready?` unchanged at 15. The connected HubSpot portal holds 1 company today (HubSpot's own sample record), so the check will start blocking once Duplo's real customers and deals are in that portal. Cost: 0 Clay credits.
- The block formula was checked against that sample record (last contacted 2026-11-21): blocked = true. A company HubSpot does not know: false.

## S2 outlet count (added 2026-11-24, replaces guide 6.4 Google Places)

- No Google Places key, so S2 companies get a Claygent outlet count instead: `Outlet Count (web)` (customer-facing locations in Nigeria from the company website, Google Maps listings and news; returns null rather than guessing, with the source URL), then `Outlet Count` and `Location Count Cluster` (10_plus, under_10, unknown).
- `Fit Evidence?` for S2: Location Count Cluster is 10_plus, or a post mentions locations, or (only when the count is unknown) the company-level multi-location evidence is yes. A firm count under 10 now overrides the AI's multi-location answer.
- Result: Hotel Capitol 1 location (stays dropped). GidiStays: the Claygent found no list, so a manual override of 11 units (Outlet Count Override, sourced from its website and guest reviews, checked 2026-11-24) puts it at 10_plus. `Company Ready?` unchanged at 15. Cost: about 1.8 credits for 2 companies.

## Not built yet

- **Google Places** (guide 6.4) can still replace the Claygent count later if S2 grows; it needs a Google Places API key.
- **Part 11 copy formulas and Part 13 sequencer**: stretch steps, not started.

## Where this build departs from the spec (needs a spec decision)

1. **Company-level fit evidence.** `Fit Evidence?` also accepts multi-location or foreign-currency evidence found in the company's own description or website (`Segment (AI)` and `Segment (web)`), not only in the job post. Post evidence alone passed 5 of 27 companies.
2. **Wider Find Jobs titles** (46 keywords, no description keyword filter) and "Account Officer" in `Title Family`.
3. **Persona rules widened**: finance or business or regional controller, treasury officer and accounts manager count; assistants and non-finance operations (people, IT, security, marketing, supply chain) do not.
4. **Claygent people fallback** looks for both personas (finance leader and finance operations person) at ready companies with nobody found.
5. **Employment check fallback**: `Still Employed (web)` runs only when Enrich Person returns nothing.
