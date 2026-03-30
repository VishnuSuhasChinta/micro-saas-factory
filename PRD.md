# MicroSaaS Factory — MVP Build PRD
**Autonomous Problem → Validate → Build → Ship Loop**

| | |
|---|---|
| Version | MVP 1.0 |
| Build Target | 7 days |
| Automation | Semi-autonomous (3 human checkpoints) |
| Stack | Python · Claude API · Next.js · Supabase · Stripe · Vercel |
| Goal | One complete idea → validated → coded → deployed loop |

---

## 01 — The Full Loop

One continuous pipeline. Human input at 3 checkpoints only — everything else is automated.

```
M1  SCRAPE          →  Reddit posts from target subreddits
M2  EXTRACT         →  Pain points ranked by frequency + intensity
    ⚑ CHECKPOINT 1  →  You pick the target market / problem cluster
M3  IDEATE          →  3 startup ideas with full specs
    ⚑ CHECKPOINT 2  →  You select 1–2 ideas to validate
M4  LANDING PAGES   →  1 HTML page per idea + Tally waitlist embed
M5  DEPLOY+TRAFFIC  →  Vercel deploy + Reddit post to drive signups
M6  MEASURE         →  Track visits + signups for 3–5 days
    ⚑ CHECKPOINT 3  →  You pick the winner
M7  BUILD           →  Claude Agent customises Next.js template into working MVP
M8  DEPLOY          →  Vercel auto-deploys live product
```

---

## 02 — Module Overview

| Module | Agent | Input | Output | Tech | Day |
|---|---|---|---|---|---|
| M1 Scraper | Reddit Scraper Agent | Subreddit names | 50–100 raw posts JSON | PRAW | 1 |
| M2 Extractor | Pain Point Agent | Raw posts JSON | 10–15 pain points ranked | Claude API | 1 |
| M3 Ideation | Idea Generator Agent | Selected pain points | 3 idea specs JSON | Claude API | 2 |
| M4 Page Builder | Landing Page Agent | 1 idea spec | HTML file per idea | Claude API | 3 |
| M5 Traffic | Distribution Agent | Landing page URL | Reddit post copy | Claude API | 4 |
| M6 Tracker | Signal Tracker Agent | Tally + Vercel data | Daily signups report | Tally API | 4 |
| M7 Builder | Build Agent | Winning idea + template | Modified codebase | Claude API + FS | 6 |
| M8 Deployer | Deploy Agent | Project directory | Live Vercel URL | Vercel CLI | 7 |

---

## 03 — Module Detail

### M1 — Reddit Scraper Agent `Day 1`

**Purpose:** Pull raw problem signal from subreddits.

**MVP scope:**
- Use PRAW to pull top 100 posts from 5–10 hardcoded target subreddits
- Filter: score > 50, contains keywords (`hate`, `wish`, `need`, `broken`, `why isn't there`, `annoying`)
- Output: flat JSON array — problem text, subreddit, score, comment count

**Do NOT build:**
- Twitter/forum scraping — Reddit only
- Spam/meme detection — keyword filter is enough
- Real-time streaming — batch pull on demand

---

### M2 — Pain Point Extraction Agent `Day 1`

**Purpose:** Convert raw posts into structured, ranked pain points.

**MVP scope:**
- Single Claude API call with all 100 posts in prompt (batch, not per-post)
- Prompt: extract top 10–15 distinct pain points, rank by frequency + emotional intensity, return JSON
- Output schema: `{ pain_point, frequency_score, intensity_score, example_posts[], market_hint }`
- No clustering agent, no embeddings, no vector DB — Claude handles grouping in one shot

**Do NOT build:**
- Separate clustering agent — one prompt does this
- Market research agent — save for V2
- Competitor analysis — not needed to validate demand

---

> **⚑ CHECKPOINT 1** — Review extracted pain points. Pick 1–2 problem clusters that match your target market. Edit the JSON or pass your selection into M3.

---

### M3 — Idea Generator Agent `Day 2`

**Purpose:** Generate 3 startup ideas from selected pain points.

**MVP scope:**
- Single Claude API call per pain point cluster
- Prompt: generate 3 startup ideas — each with problem, solution, target user, monetization model, why this wins
- No separate agent personalities — one prompt covers all three angles
- Output: 3 idea specs in JSON, structured to feed directly into M4

**Do NOT build:**
- Multi-agent personality framework (Conservative / Creative / Monetizer) — unnecessary complexity
- Market sizing or TAM calculations

---

> **⚑ CHECKPOINT 2** — Review the 3 ideas. Pick 1–2 to validate. Kill the rest. Your selection feeds directly into the landing page builder.

---

### M4 — Landing Page Builder Agent `Day 3`

**Purpose:** Generate a conversion-optimised landing page per idea.

**MVP scope:**
- Single Claude API call per idea — generates complete HTML + inline CSS in one shot
- Page structure: headline → sub-headline → 3 benefit bullets → social proof placeholder → Tally embed CTA
- Tally.so for waitlist — zero backend, free tier, API for signup counts
- Output: one `.html` file per idea, ready to deploy

**Do NOT build:**
- React/Next.js for landing pages — plain HTML is faster to generate and deploy
- Multiple headline variants — one page per idea is enough to get signal

---

### M5 — Distribution Agent `Day 4`

**Purpose:** Drive targeted traffic to landing pages.

**MVP scope:**
- Claude generates a Reddit post per landing page — title, body, value pitch, subtle CTA
- Post manually to the exact subreddits you scraped from
- Output: ready-to-paste post copy per idea
- Reddit only — no Instagram, no Twitter, no automation

**Why Reddit only:** You scraped from Reddit — the same users who expressed the pain are the validation audience. Highest relevance, no ad spend.

---

### M6 — Signal Tracker Agent `Day 4`

**Purpose:** Aggregate visit + signup data into a daily summary.

**MVP scope:**
- Python script polls Tally API for signup count per form (one form per idea)
- Reads Vercel Analytics API for visit count per deployment URL
- Calculates conversion rate = signups / visits
- Prints daily terminal summary: idea name, visits, signups, conversion %

**Do NOT build:**
- Dashboard or visualisation — terminal output only
- Real-time tracking or webhooks — daily batch poll is enough
- Email/Slack alerts

---

> **⚑ CHECKPOINT 3** — After 3–5 days of signal: pick the winner based on conversion rate + absolute signup count. Feed the winning idea spec into M7.

---

### M7 — Build Agent `Day 6`

**Purpose:** Customise base template into a working MVP for the winning idea.

**What the agent does:**
- Reads the winning idea spec (problem, solution, features, monetization model)
- Generates a `build_spec.json` — a diff of what to change in the base template
- Uses Claude API to rewrite: landing page copy, core feature logic (1–2 screens), Stripe product config
- Writes modified files to disk via Python file I/O
- Does NOT generate a codebase from scratch — only modifies a known-good template

**The Base Template — build this on Day 5, it's load-bearing:**
- Next.js 14 (App Router) + Supabase Auth + Stripe Payments
- Pre-built: auth flow, subscription checkout, basic dashboard shell, API route structure
- Modular — each section in its own component file so the agent rewrites one file at a time
- Clean template = working output. Messy template = broken output. Do not rush Day 5.

**What it can reliably build:**
- Form-based tools: user inputs → AI processes → output displayed
- Simple dashboards with one core feature + paywall
- Anything that maps to: Auth + 1 Feature + Payment

**What it cannot build in MVP:**
- Complex multi-step workflows or real-time features
- Custom DB schemas beyond basic user table
- Mobile apps or non-web products

---

### M8 — Deploy Agent `Day 7`

**Purpose:** Deploy the generated codebase to Vercel.

**MVP scope:**
- Python subprocess calls Vercel CLI — `vercel --prod --name {project-name}`
- Sets env vars (Supabase URL/key, Stripe keys) from a config file before deploying
- Captures output, extracts live URL, prints it
- Total deploy time: ~2 minutes

**Do NOT build:**
- Multi-platform deployment (Railway, Fly.io) — Vercel only
- Rollback or blue/green logic

---

## 04 — Tech Stack

| Layer | Tool | Why |
|---|---|---|
| Reddit Scraping | PRAW | Official API, 30 min setup |
| AI Brain | Claude API (claude-sonnet-4-5) | All extraction, ideation, generation, coding |
| Landing Pages | Plain HTML + inline CSS | Claude-generated, no framework needed |
| Waitlist | Tally.so | Embeds in 1 line, free tier, has API |
| Validation Hosting | Vercel | Deploys HTML in under 1 minute via CLI |
| Traffic | Reddit | Same audience who expressed the pain |
| Product Template | Next.js 14 + Supabase + Stripe | Covers 90% of micro SaaS patterns |
| Build Orchestration | Python | subprocess calls, file I/O, Claude API |
| Product Deployment | Vercel CLI | Auto-detects Next.js, 2-min deploys |
| Orchestration Layer | Single Python script per module | No framework, no agent SDK needed |

---

## 05 — Build Timeline

| Day | Focus | Deliverable | Tools |
|---|---|---|---|
| 1 | Scraper + Extractor | M1 + M2 working end-to-end | PRAW, Claude API |
| 2 | Ideation + First Run | M3 + manual full loop test | Claude API |
| 3 | Landing Page Builder | M4 + Tally embed + local preview | Claude API, HTML |
| 4 | Deploy + Traffic | M5 + Vercel live + Reddit post | Vercel CLI, Reddit |
| 5 | **Base Template** | Next.js + Supabase + Stripe boilerplate | Next.js, Supabase |
| 6 | Build Agent | M7 + template customisation via Claude | Claude API, Python |
| 7 | Deploy Agent + E2E | M8 + full dry run one idea to live product | Vercel CLI |

> **Day 5 is the most critical day.** The Build Agent's output quality is entirely dependent on how modular and clean the template is. Do not cut corners here.

---

## 06 — Definition of Done

The MVP is proven when this entire loop runs once successfully:

- [ ] Reddit scraper pulls 50+ relevant posts from target subreddits
- [ ] Pain extractor returns 10+ ranked pain points in JSON
- [ ] Idea generator produces 3 structured idea specs
- [ ] Landing page builder produces deployable HTML for each idea
- [ ] Pages live on Vercel with working Tally waitlist forms
- [ ] Reddit posts drive real traffic (not bots)
- [ ] Tracker reports visits + signups + conversion rate
- [ ] Build Agent modifies template and produces runnable Next.js code
- [ ] Deploy Agent pushes live to Vercel and returns a working URL
- [ ] Live product loads, auth works, core feature renders, Stripe checkout visible

---

## 07 — V2 Scope (After MVP Works)

> Do not build any of this until the full MVP loop has run at least once.

| Feature | Description |
|---|---|
| Full automation | Remove human checkpoints — fully autonomous loop |
| Multi-agent ideation | 3 agent personalities generating distinct ideas |
| A/B landing pages | 3 variants per idea, winner selected by conversion rate |
| Multi-channel traffic | Instagram carousels + Twitter/X posts alongside Reddit |
| Market research agent | Competitor analysis, pricing, gap analysis before ideation |
| Dashboard UI | Web interface to review ideas, approve pages, track signals |
| Claude Code integration | Replace subprocess with Claude Code API |
| Improvement loop | Post-launch feedback agent that suggests and ships updates |