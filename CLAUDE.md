# Duplo GTM Context OS

## Company
Duplo (tryduplo.com) is a Lagos-based B2B fintech, founded in 2021 by Yele Oyekola (CEO) and Tunde Akinnuwa. It describes itself as "The financial operating system for African businesses". Products: expense management, global payments and accounts, NRS e-invoicing (licensed as both Systems Integrator and Access Point Provider) and treasury management. Nigeria is its home market and South Africa its expansion market. It has raised $13M across three rounds (YC, Oui Capital, Liquid2 and others) and claims 1,000+ businesses and over $1bn in annualised payment volume. Sources and dates are in `context/docs/research/company.md`.

Key context files:
- `context/icp/icp.md`: ICP in five layers, plus who is not a fit. Read before any targeting.
- `context/icp/personas.md`: champion, economic buyer and influencer personas. Read before any copy.
- `context/icp/signal-matrix.md`: segments x personas with angles, buying signals scored, build-first list and workflow tracker. Read before choosing or building a workflow.
- `context/docs/gtm-system.md`: end-to-end outbound system (12 steps, tools, decisions, open decisions). Read before building or changing any part of the outbound motion.
- `context/docs/inbound-system.md`: inbound demo request to deal (HubSpot form, Clay ICP check, Workflow 1 Lead to MQL, Workflow 2 MQL to SQL and deal, pipeline, owners, test evidence). Built 2026-11-27. Read before changing HubSpot lifecycle, pipeline or inbound routing.
- `context/docs/workflow.md`: routing rules that run in n8n (Clay to Sheet lead scoring, reply triage). Read before changing a route.
- `context/docs/architecture.md`: how Clay, n8n, Google Sheets, Slack, HubSpot and Anthropic connect.
- `knowledge-base/learnings/2026-11-inbound-demo-build.md`: what broke in the inbound build and how to avoid it.
- `knowledge-base/learnings/2026-12-week4-clay-to-n8n.md`: what broke connecting Clay to n8n (body chips, required inputs, test URL) and the fixes.
- `context/docs/research/`: `company.md`, `customers.md`, `competitors.md`, `market.md`, `signals.md`, `voice.md` (raw research, sourced and dated 2026-11-12).
- `context/positioning/value-proposition.md`: job, pain, gain and proof per persona.
- `context/positioning/positioning.md`: category, target, alternative, unique value, proof, positioning statement.
- `context/positioning/competitors.md`: competitor table, where Duplo wins and loses, how to respond.
- `context/messaging/messaging.md`: core message, four pillars with proof, persona angles, words to use and avoid.
- `context/docs/case-studies.md`: every customer story found, with source.
- `context/brand-kit/brand.md`: tone of voice, key phrases from Duplo's copy, style rules.
- `context/messaging/facts.md`: the ONLY source of customer names, claims and market facts allowed in outbound copy. Read before writing any copy.
- `output/campaigns/campaign-strategy.md`: 19 ranked campaign ideas.
- `output/campaigns/w3-finance-ap-tax-hiring/workflow-spec.md`: W3 finance, AP and tax hiring workflow. COPY-APPROVED 2026-11-12 (3 emails + 2 LinkedIn DMs); sequencer export and pre-launch QA pending.

## How this folder works
- `.claude/skills/`: reusable Claude skills for GTM tasks. Read when a task matches a skill.
- `context/icp/`: ideal customer profiles and personas. Read before any targeting, prospecting or copy.
- `context/positioning/`: positioning, category and competitive differentiation. Read before strategy or messaging work.
- `context/messaging/`: approved messaging, value props and proof points. Read before writing any copy.
- `context/brand-kit/`: voice, tone, visual and style rules. Read before producing any customer-facing asset.
- `context/docs/research/`: raw research and source material with citations. Read when you need to verify a fact.
- `knowledge-base/playbooks/`: repeatable how-to processes. Read before running a known motion.
- `knowledge-base/learnings/`: what worked, what didn't, and why. Read before planning new campaigns.
- `meetings/`: meeting notes and transcripts. Read when a task references a past conversation or decision.
- `output/campaigns/`: finished and in-progress campaign deliverables. Write here; read for prior examples.
- `n8n/`: n8n workflows (importable JSON), the wireframe cards and the n8n rules. Read `n8n/CLAUDE.md` before building or changing a workflow.
- `tools/`: scripts and tool configs. Read when a task needs automation or an integration.
- `weekly-priorities/`: one file per ISO week (YYYY-Www.md). Read this week's file at the start of every session.
- `work-log/`: one file per ISO week, matching weekly-priorities. Append an entry for every change.

## Skills
Type `/` to run. Method docs live in `knowledge-base/playbooks/`.
- Strategy: `/signal-matrix` (ICP segments + buying signals), `/campaign-strategy` (15 to 25 ranked outbound ideas).
- Build: `/build-workflow-spec` (structure one play, no copy), then `/campaign-copy` (email + LinkedIn copy from verified facts only).
- Clay builds: `/campaign-contract` > `/design-clay-table-json` > `/import-clay-table` > `/save-clay-schema`; `/build-clay` and `/prompt-builder` for workbooks and AI column prompts.
- Clay build guides: `/clay-build-plan` turns an approved workflow spec into a beginner-friendly, step-by-step Clay build guide (Markdown) plus a swimlane flow diagram (PNG). Instructions only; it never touches Clay. The diagram render needs Google Chrome and `pip install selenium`.
- Clay ops: `/calculate-costs`, `/workspace-cost-audit` (spend), `/export-tables` (CSV), `/campaign-qa` (QA before launch).
- Research: `/crawl4ai` (crawl sites to Markdown), `/agent-browser` (drive a real browser).
- Deliverability and visuals: `/inbox-placement-test` (EmailBison + MailReach), `/miro-gtm-flowchart` (GTM map on Miro).

## Rules
- Cite a source for every company fact.
- Never invent numbers. If a number is unknown, say so.
- No em dashes in any copy.
- Ask before sending or publishing anything.
- Log every change in this week's work log (`work-log/YYYY-Www.md`).

## Tools
GTM stack:
- Clay: enrichment, list building and AI columns. Most Clay skills run through `tools/rex/`.
- HubSpot: CRM, source of truth for contacts, companies and deals.
- Instantly / PlusVibe: cold email sequencing. Check campaigns with `/campaign-qa` before launch.
- n8n: workflow automation between tools.

Local tools (`tools/`, read each README before use):
- `tools/rex/`: unofficial Clay SDK using your browser session. Start with `GETTING_STARTED.md`. Session files stay out of Git.
- `tools/crawl4ai/`, `tools/agent-browser/`: install guides for local crawling and browser control.
- Miro MCP: needed for `/miro-gtm-flowchart`. Plugin `miro@miro-ai` installed at project scope (`.claude/settings.json`) on 2026-11-12. Restart Claude Code and sign in to Miro before first use.
- Clay plugin: `clay@clay-plugins` (official, github.com/clay-run/agent-plugins) installed at project scope (`.claude/settings.json`) on 2026-11-18; marketplace added in user settings. Its `clay` CLI does not run on Windows (native and npm builds are macOS/Linux only, checked 2026-11-19); use Clay MCP tools if connected, or Rex. Restart Claude Code to load the plugin's skills.
- Notion MCP: added at project scope (`.mcp.json`, `https://mcp.notion.com/mcp`) on 2026-11-13. Restart Claude Code and sign in to Notion before first use.
- n8n MCP and skills: `n8n-mcp` server in `.mcp.json` (local `npx n8n-mcp`, stdio) and plugin `n8n-mcp-skills@n8n-mcp-skills` (github.com/czlonkowski/n8n-skills, 14 skills plus hooks) at project scope, installed 2026-11-28. Set `N8N_API_URL` and `N8N_API_KEY` as user environment variables (never in the repo) to manage live workflows; without them only node docs and validation work. Restart Claude Code and approve the server before first use. Test changes on a copy of a live workflow and don't edit it in the n8n UI while Claude is working on it.
- Notion mirror: [Duplo GTM OS](https://app.notion.com/p/417fae47c77d815180afee76cd1d8693), a read-only copy of every file in `context/` and `output/` (raw research excluded), published 2026-11-13. GitHub stays the source of truth: edit files in this repo, then update the matching Notion page.
