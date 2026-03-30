---
name: landing-page-generator
description: Generate and deploy landing pages for micro-SaaS products using the create_landing_page deployment tool.
---

# Landing Page Generator (Micro-SaaS)

This skill generates and deploys beautiful, dark-themed landing pages for micro-SaaS products.

Use this skill when the user asks to:
- create a landing page for a SaaS product
- deploy a landing page for a micro-SaaS
- generate a product landing page with pricing
- build a landing page for a software tool

## Required Inputs

The landing page deployment requires the following inputs:

- `companyName` — the name of the SaaS product (e.g. ShipFast, MailPilot)
- `heroText` — the headline / tagline text for the hero section
- `pricing` — comma-separated prices for Starter, Pro, Enterprise tiers (e.g. "9,29,79")

## What Gets Customized (via CLI)

| Placeholder | Description | Example |
|---|---|---|
| `{{COMPANY_NAME}}` | Product name — appears in navbar, hero, CTA, footer | ShipFast |
| `{{HERO_TEXT}}` | Main headline in the hero section | Launch your SaaS in days, not months |
| `{{PRICE_STARTER}}` | Starter tier price | 9 |
| `{{PRICE_PRO}}` | Pro tier price | 29 |
| `{{PRICE_ENTERPRISE}}` | Enterprise tier price | 79 |

## What Stays Constant (baked into template)

- Feature cards (6 SaaS features: API, Dashboard, Integrations, Security, AI Automation, Support)
- How It Works section (3 steps)
- Testimonials (3 cards)
- FAQ (5 items)
- Social proof bar
- Footer structure and links
- All styling and design

## Workflow

When the user requests a landing page:

1. Extract the required parameters from the user's request:
   - companyName
   - heroText
   - pricing (comma-separated)

2. Validate that all required inputs exist.
   - If any are missing, ask the user for the missing fields.

3. Run the deployment tool:

```bash
node script.js "CompanyName" "Hero tagline text" "price1,price2,price3"
```

## Example Usage

User request:
"Create a landing page for ShipFast with tagline 'Launch your SaaS in days, not months' and pricing 9, 29, 79"

Tool call:
```bash
node script.js "ShipFast" "Launch your SaaS in days, not months" "9,29,79"
```

This will:
1. Copy the template into a `shipfast/` folder
2. Replace all placeholders with the provided values
3. Deploy to Vercel (production)
4. Push to a private GitHub repo

Return in chat:
Deployment URL
