# Ideagenie — evidence-led business opportunity intelligence

**Initial research snapshot:** 23 December 2026  
**Curated records:** 19 opportunities/signals across 14 industry categories  
**Primary market:** India; global developments are screened for relevance to India.

Ideagenie separates a real-world development from a viable business opportunity. A product launch, government scheme, company investment or tender is a signal—not proof of a profitable market gap.

## What's included

- Mobile-first progressive web app with the approved navy/gold visual style.
- Vertical feed on mobile, industry navigation, keyword search, status filters and saved items.
- 19 curated research records in four small card-data files, plus four matching dossier files containing the expanded research fields.
- Source links, dates, evidence status, India-gap caveats, feasibility and competition notes for each record.
- A separate raw Signal inbox that does not automatically promote unreviewed news into the opportunity feed.
- Python RSS collector using only the standard library.
- GitHub Actions workflow for best-effort two-hour collection and GitHub Pages deployment.

## Run locally

Use a local web server because the app loads JSON with fetch:

    python3 -m http.server 8000

Then open http://localhost:8000.

## Publish the website

1. Open repository Settings → Pages.
2. Under Build and deployment, choose GitHub Actions as the source.
3. Open Actions and enable workflows if GitHub prompts.
4. Run Ideagenie public-source signal collection manually once to test.
5. After a successful Pages deployment, the website URL will be shown in the workflow deployment summary. For a project site it is normally https://saileshgopinath07-sketch.github.io/Ideagenie/.

The repository must remain public for the free public-repository Pages/Actions route. GitHub usage limits and policy can change; no paid third-party services or paid APIs are configured here.

## Collection scope — read this

The collector currently reads only the 14 public RSS/Atom URLs listed in data/feeds.json (PIB, RBI, SEBI, Income Tax Department and ET Government). It does not monitor all websites, Instagram, YouTube, podcasts, private groups, paywalled sources or any source that has no permitted public feed.

The schedule is a best-effort two-hour poll. GitHub may delay scheduled runs; it is not literal real-time monitoring and may not run exactly on the hour. The first run must be checked in the Actions tab.

## How new signals are handled

1. Fetch a public RSS/Atom feed.
2. Retain the headline, publisher, source URL, publication date and short feed summary.
3. Deduplicate by canonical source URL.
4. Add tentative industry labels and a transparent keyword-based triage score.
5. Mark the item needs_review and store it in data/signals.json.

The triage score is a heuristic, not an AI quality score. RSS collection does not independently validate a market gap, competitor capacity, buyer demand, permits, pricing or unit economics. The collector never auto-publishes a raw signal as an opportunity.

## Research standard

For any new published opportunity, check original sources first, compare the publication date with the date the underlying event occurred, corroborate key claims, identify Indian competitors and test the actual customer gap. Distinguish official figures, company claims, third-party estimates, assumptions and unknowns. An announced project value, purchase order, subsidy ceiling or consumer security deposit is not a new entrant's factory capex.

Before investment, verify quotations, regulatory applicability, buyer interest, supply contracts and site-specific costs. Nothing on the site is a guarantee of return or a substitute for professional diligence.

## Files

- index.html, styles.css, app.js: mobile-first PWA.
- data-loader.js: loads and combines the four opportunity JSON batches.
- data/opportunities-01.json to -04.json: initial curated research snapshot.
- data/feeds.json: explicitly configured public RSS/Atom feeds.
- data/signals.json: raw signal inbox, updated by Actions.
- scripts/collect_signals.py: feed collector.
- .github/workflows/collect-signals.yml: scheduled run and Pages deployment.
- ENGINE-SETUP.md: setup and limitations.

## Privacy and responsible collection

No user data, passwords, tokens or API keys are required by this public site. Do not commit secrets. Respect publisher terms, access controls, robots rules, rate limits and copyright. Do not bypass login, paywalls or anti-bot restrictions.
