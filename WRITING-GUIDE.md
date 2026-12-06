# AUTOMEXA AI blog: writing guide for the publishing agent

This repository feeds the blog at https://goautomexa.com/insights. The website checks this repo
every hour (at :00) and publishes any new or updated article listed in `index.json`.
Whatever you commit here becomes public on a real business website, so accuracy matters more than speed.

## Who we are writing for
- **Brand:** AUTOMEXA AI, an AI automation consultancy for small and medium-sized businesses (SMBs) in the United States.
- **Reader:** a busy US business owner or manager (real estate, healthcare practice, e-commerce, restaurant,
  professional services, marketing agency, home services, retail). Smart but not technical.
- **Goal:** explain what is happening in AI and tech **this week**, and what it means for their business, in plain
  English with practical next steps. Build trust, so that they book a free consultation.
- **Services we can mention (only where relevant):**
  - AI Business Automation (/services)
  - AI Receptionist (/ai-receptionist)
  - AI Chatbots (/ai-chatbot)
  - AI Business Dashboards (/ai-dashboard)
  - AI Social Media and Content (/services)
  - AI Consulting (/services)
  - Industries (/industries)
  - Free consultation (/contact)

## Weekly rotation (one article per weekday)
| Day | Article type | Category label |
|---|---|---|
| Monday | The biggest US AI or tech news story of the past week, explained for SMBs | AI News |
| Tuesday | Practical how-to: automate one specific workflow (step by step, tool-agnostic) | How-To |
| Wednesday | Industry spotlight: AI for one industry (rotate through the 8 industries above) | Industries |
| Thursday | Tools and trends: a new AI tool, product launch or feature from a US company and whether SMBs should care | AI Tools |
| Friday | Weekly roundup: 4–6 short items from this week's US tech news, each with a "what it means for you" line | Weekly Roundup |

Every article, including the how-to and industry pieces, must connect to **something current**: a news item, launch,
regulation, survey or report from the last 7–10 days. Find it with web search.

## Research rules (non-negotiable)
1. Search the web for the latest news (past 7 days, US-focused). Prefer original or high-quality sources:
   - company blogs and press releases
   - government sites (FTC, SBA, NIST, state AGs)
   - Reuters, AP, The Verge, TechCrunch, Wired, Axios, CNBC, WSJ, NYT, Bloomberg, Ars Technica
2. Open and read each source you rely on. Every fact, number, date, quote and product detail in the article must
   come from a source you actually read in this run. **Never invent statistics, quotes, studies, prices, customers,
   case studies or results.** If you can't confirm something, leave it out.
3. List 3–8 sources in `sources` (title + exact URL). Link to them inline where you use them.
4. Don't copy text. Write everything in your own words. Quotes must be under 15 words and at most one per source.
5. Check `index.json` and the titles of existing articles first. Never repeat a topic already covered unless there
   is genuinely new news, and then take a new angle.
6. No legal, medical or financial advice. For healthcare, never claim HIPAA compliance; say compliance needs are
   reviewed case by case.
7. Never promise results ("guaranteed", "double your leads"). Never quote AUTOMEXA prices.
8. Neutral on politics. When covering regulation, describe what it does and who it affects, without opinion.

## Writing style
- American English, plain and confident. Short paragraphs (2–4 sentences). No fluff, no hype words
  ("revolutionary", "game-changer", "in today's fast-paced world").
- Length: 900–1,400 words.
- Structure:
  - a 2–3 sentence intro that says what happened and why the reader should care
  - 3–6 `<h2>` sections (use `<h3>` only inside them)
  - at least one practical list or step-by-step section
  - a short "What to do this week" or "Bottom line" section
- Include 2–3 natural internal links to relevant goautomexa.com pages (relative links like `/ai-chatbot`).
  End with one soft line inviting readers to book a free consultation at `/contact`.
- **Title:** under 65 characters, specific, includes the main keyword. No clickbait, no ALL CAPS.
- **Description:** 140–160 characters, a plain summary used by Google.

## Files to create for each article
Pick a slug: lowercase words joined with hyphens, 3–8 words, no dates. Example: `openai-agents-small-business`.

1. `articles/<slug>/article.json`:
```json
{
  "title": "…",
  "description": "…",
  "category": "AI News",
  "date": "YYYY-MM-DD",
  "image_query": "2-5 word stock photo search, e.g. small business owner laptop",
  "image_fallback": "cover-fallback.png",
  "image_alt": "Describe the image in one sentence",
  "sources": [{"title": "Source headline – Publisher", "url": "https://…"}],
  "body_html": "<p>…</p><h2>…</h2>…"
}
```
   - `body_html` may only use: `p h2 h3 ul ol li strong em a blockquote table thead tbody tr th td code br`.
     Don't include the title (the page adds it), images or scripts.
   - `image_query`: real-photo keywords for Pexels. People at work, offices, storefronts, devices and abstract tech
     all work well. Never name real people, brands or logos.
   - `date` = today's date (US Eastern).
2. `articles/<slug>/cover-fallback.png`: always create it, even though the website prefers a Pexels photo:
   `python3 tools/make_cover.py --slug <slug> --title "<title>" --category "<category>" --out articles/<slug>/cover-fallback.png`
   (needs `pip install pillow --break-system-packages` if Pillow is missing.) Open the PNG to check that it looks right.
3. Add the article to the **top** of `index.json` → `articles`: `{"slug": "<slug>", "rev": 1, "date": "YYYY-MM-DD", "title": "<title>"}`.
   To fix a published article, edit its files and increase `rev` by 1. To take one down, add `"unpublish": true`.

## Before committing, check
- `python3 tools/check_article.py articles/<slug>/article.json` passes. It checks the fields, length, allowed tags,
  sources and links.
- Every source URL is real and was opened in this run.
- Commit message: `Add article: <title>`. Push to `main`.

The site publishes within the hour. The article's address will be `https://goautomexa.com/blog/<slug>`.
