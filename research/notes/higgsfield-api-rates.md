# Higgsfield: API rate table

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

Both pages loaded (HTTP 200). Neither page mentions a Dec 14, 2026 to Jan 3, 2027 "generation price discount." Page 1 has a Christmas sale ending Jan 1, 2027, 00:00 UTC.

### Page 1: API pricing (https://open.higgsfield.ai/pricing)

Only 10 of 45 models are shown ("1 – 10 of 45 shown"). Prices are per second; "from" is as the page states it. Sale prices are the current prices.

| Model | Resolution shown | Regular $/s | Sale $/s |
|---|---|---|---|
| Happy Wan | 480p | from 0.050 | from 0.023 (55% off) |
| Happy Wan Prime | 480p | from 0.068 | from 0.031 (55% off) |
| Seedance 2.6 | 720p | 0.265 | 0.185 (30% off) |
| Seedance 2.6 Flash | up to 1080p (no per-resolution price) | from 0.120 | from 0.084 (30% off) |
| Muse Video 2.0 | 720p | 0.080 | 0.040 (50% off) |
| Genjutsu | up to 1080p | from 0.154 | from 0.108 (30% off) |
| Genjutsu Light | up to 1080p | from 0.074 | from 0.052 (30% off) |
| Kling 4.5 Preview | 480p | from 0.049 | from 0.034 (30% off) |
| Seedance 2.5 | 480p | from 0.118 | from 0.082 (30% off) |
| Seedance 2.5 video edit/extend | 480p | 0.139 | 0.097 |
| Seedance 2.0 | 480p | 0.080 | 0.056 (30% off) |

Sources: the card and table on https://open.higgsfield.ai/pricing, and the 480p and 720p figures in its "Compare prices" section.

- **Not listed on the fetched page:** Kling 3.0, Kling 3.0 Turbo, Kling 4.0, Kling 4.0 Flash, Seedance 2.5 Flash, Wan 3.0, MiniMax H3, Grok Imagine Video 1.5 Lite, MAGI-2, LTX. They may be among the 35 models on the paginated views, which I could not read.
- **Image prices:** none. The page has an "Image" filter, but its image models did not appear in the content I read. Seedream 5.5, Nano Banana 2, Nano Banana 3, GPT Image 2.6 and Soul Cinema have no price on this page as read.
- **Speech, music, or sound effect rates:** none stated.
- **Sale:** "Up to 55 % off all models" and "Christmas sale ends January 1, 00:00 UTC." It gives 55% off Happy Wan, 50% off Muse 2.0, 30% off Seedance 2.6 and "every other API model."
- **Staleness:** the comparison table says "Comparison is based on prices as of 16 September, 2026."

### Page 2: Website plans (https://higgsfield.ai/pricing.md, "Last updated: 2026-12-28")

- **Credit packs:** no pack sizes or prices are stated. The FAQ only says "buy credit packs" and "Purchased credits are added instantly." Top-ups get a discount on paid plans ("Credit top-ups with discount"), but no percentage is given.
- **Subscription plans (USD, US pricing):**
  - Starter: 270 credits, $19/mo billed annually.
  - Plus: 1,200 credits, $30/mo annual or $47 first month then $59/mo.
  - Ultra: 3,000 credits, $45/mo annual or $79 first month then $129/mo.
  - Ultra: 6,000 credits, $80/mo annual or $150 first month then $250/mo.
  - Ultra: 9,000 credits, $119/mo annual or $225 first month then $375/mo.
  - Team and Scale business seats are also listed.
- **Sales or discounts on generations:** none. The page has no sale, promotion, or generation-price discount, and no Dec 14 to Jan 3 window.
- **Automation rules (Unlimited access):** the FAQ says Unlimited is for "personal, human use only" and that "automation tools, credential sharing, or reselling access are strictly prohibited." It adds that "Any signs of automation, scripting, or non-human activity can result in a temporary pause of your unlimited access for manual review." Unlimited generations run in the standard queue, while credit-based generations always run in the priority queue.
- **Where Unlimited works:** on the web and via MCP (Claude, ChatGPT), but not in the CLI, Canvas, or Supercomputer.
- **Paid credits and automation:** the page does not address automation with normal paid credits. The automation restriction is written only for Unlimited access. It also does not say whether the API (open.higgsfield.ai) is covered by these rules.

### Caveats

- The model names differ between the two pages. The plan page uses "Kling 4.5", "Seedream 5.0 Pro" and "Nano Banana 3", not the names you asked about.
