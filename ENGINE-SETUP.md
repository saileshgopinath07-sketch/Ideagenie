# Ideagenie RSS collector — Stage 1

## Purpose

This free-first collector creates a review inbox at data/signals.json. It does not automatically publish business opportunities and does not invent investment estimates, supplier lists or projected returns.

## Configured sources

The current configuration contains 14 public RSS/Atom URLs from:
- Press Information Bureau (PIB)
- Reserve Bank of India (RBI)
- Securities and Exchange Board of India (SEBI)
- Income Tax Department
- ET Government

The feed list is explicit in data/feeds.json. Coverage is not the whole internet. A website without a public feed will not be collected by this pipeline.

## Schedule

The GitHub Actions workflow is configured for best-effort polling every two hours and also supports manual dispatch. GitHub can delay or drop scheduled executions during high load. The schedule is not real-time.

## What the collector does

- Fetches only the URLs configured in data/feeds.json.
- Parses RSS and Atom using Python's standard library.
- Keeps the publisher, title, direct source URL, short summary, publication date and collection timestamp.
- Deduplicates entries by canonical source URL.
- Tags likely industries using explicit keyword rules.
- Assigns a heuristic triage score. The score is not an AI validation or quality score.
- Marks each item needs_review.
- Keeps a bounded inbox of up to 600 records.

## What it does not do

- It does not scrape Instagram, YouTube, private groups, paywalled websites or arbitrary webpages.
- It does not transcribe videos or podcasts.
- It does not validate whether a product is absent in India.
- It does not check Indian competitors, import data, customer willingness to pay, tenders, licences or economics.
- It does not promote raw items to the validated opportunity feed.

## First-time setup

1. In repository Settings → Pages, set the source to GitHub Actions.
2. In the Actions tab, ensure Actions/workflows are enabled.
3. Run the workflow manually once.
4. Check the workflow log for feed success/failure counts.
5. Confirm the website deploy step succeeds and open the Pages URL from the deployment summary.
6. Future schedule runs update the inbox and redeploy the site when GitHub runs them.

No paid API, external database or secret key is required for Stage 1.

## Next research stages

Stage 2 — Review and validation: open the original source, corroborate primary evidence, compare announcement date with event date, map current Indian suppliers and competitors, check import/tender/regulatory evidence, and identify a real customer problem. Human review is required before publication.

Stage 3 — Opportunity dossier: build a structured case with customer evidence, quotations, capex, working capital, machinery, approvals, operations, competition, revenue assumptions, risks and confidence levels. Published numbers, estimates, assumptions and unknowns must remain separate.

## Responsible access

Respect publisher terms, copyright, robots rules and reasonable request rates. Do not bypass login, paywalls, access controls or anti-bot protections. This collector stores brief headlines/summaries and links to the publisher's original content.
