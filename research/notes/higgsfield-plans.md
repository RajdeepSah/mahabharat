# Higgsfield: plans, credits, connector and API

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

## Source status

- **https://higgsfield.ai/pricing**: Loaded (HTTP 200), but the plan cards are images, so the text has no prices. I used its markdown version, **https://higgsfield.ai/pricing.md** (dated "Last updated: 2026-12-28"), as the main price source. It is the most current page.
- **Blog pages (items 2, 3, 6)**: dated Oct–Dec 2026. Where they disagree with pricing.md, I flag it below.
- **https://higgsfield.ai/mcp**: Loaded, but it has no pricing or credit rules. MCP facts come from the help center page **https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp**, which item 5 links to.
- **Not found on any fetched page**: credit pack prices, a sale end date, Wan 2.5 Speak API pricing, and whether scheduled or unattended MCP runs are supported.

## 1. Plans (US dollars, from pricing.md)

- **Free**: $0, no monthly credits, commercial use "No" (https://higgsfield.ai/blog/higgsfield-pricing-explained).
- **Starter**: 270 credits; $19/mo monthly and annual ("$19/mo, billed $228 yearly") (https://higgsfield.ai/pricing.md).
- **Plus**: 1,200 credits; monthly $47 first month then $59/mo; annual $30/mo, billed $360/yr, list $59/mo (https://higgsfield.ai/pricing.md).
- **Ultra 3,000**: monthly $79 first month then $129/mo; annual $45/mo, billed $540/yr, list $129/mo (https://higgsfield.ai/pricing.md).
- **Ultra 6,000**: monthly $150 first month then $250/mo; annual $80/mo, billed $960/yr, list $258/mo (https://higgsfield.ai/pricing.md).
- **Ultra 9,000**: monthly $225 first month then $375/mo; annual $119/mo, billed $1,428/yr, list $387/mo (https://higgsfield.ai/pricing.md).
- **Promotional vs normal**: the first-month prices and the "billed annually" prices are the discounted ones. The "list price" figures are normal. Pricing.md labels these "Best prices right now" with no end date.
- **Expiry and rollover**: "Subscription credits do not roll over and expire at the end of each credit cycle" (https://higgsfield.ai/pricing.md). Monthly plans refresh on the billing date; annual plans refresh every 30 days (https://higgsfield.ai/blog/higgsfield-pricing-explained).

## 2. Team plan

- **Team**: 2–9 seats, 1,000 credits per seat per month. Monthly $55/seat (list $79). Annual $45/seat, billed $539.98/yr (list $79) (https://higgsfield.ai/pricing.md).
- **Conflict**: pricing.md's FAQ says Team is "Minimum 3, up to 15 members." Its table and the team blog say 2–9.
- **Scale**: 5–15 seats, 2,500 credits per seat. Monthly $119.99/seat (list $215). Annual $80/seat, billed $960.02/yr (https://higgsfield.ai/pricing.md).
- **Pooling**: "Shared credit pool" (https://higgsfield.ai/pricing.md). The team blog says "Shared workspace pool" (https://higgsfield.ai/blog/ai-video-team-plans-compared).
- **Who can buy credits**: pricing.md says "You can manually refill credits in the Team section of your account" and mentions auto top-up. It does not say which role can buy. "Delegated top-up access" is "Not included" on Team and listed only for Enterprise (https://higgsfield.ai/pricing.md).
- **Member usage**: On Team, "Admin spend control" is "Not included." Scale lets an administrator "pause a member's credit spending" (https://higgsfield.ai/blog/ai-video-team-plans-compared; https://higgsfield.ai/pricing.md). Auto-Refill is set up per member on Team and Scale (https://higgsfield.ai/blog/higgsfield-pricing-explained).
- **Bonus credits**: Team gets 400 one-time bonus credits per seat from seat 3, valid 30 days. Scale gets 1,250 per seat from seat 6, valid 30 days (https://higgsfield.ai/pricing.md).
- **Parallel jobs**: Team up to 16 video and 16 image; Scale up to 20 video and 24 image (https://higgsfield.ai/pricing.md).
- **Team plan list-price example**: five seats cost $395/mo at list (https://higgsfield.ai/blog/ai-video-team-plans-compared).

## 3. Credit packs and dollars per credit

- **Pack prices**: not stated on any fetched page. Pricing.md says "buy credit packs" but gives no price or size.
- **Pack expiry**: "Credits from Credit Packs and Auto-Refill expire 90 days after purchase" (https://higgsfield.ai/blog/higgsfield-pricing-explained).
- **Effective $ per credit (my calculation from the prices above)**:
  - Starter: $0.070
  - Plus: monthly $0.049 (the blog states ≈$0.049); annual $0.025
  - Ultra 3,000: monthly $0.043; annual $0.015
  - Ultra 6,000 and 9,000: monthly about $0.042; annual about $0.013
  - Team: monthly $0.055; annual $0.045
  - Scale: monthly $0.048; annual $0.032

## 4. MCP connector

- **Same credits**: "MCP uses the same account as the website: the same credits at the same rates, and your generations land in the same Assets" (https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp).
- **Extra charge**: none stated beyond credits. "Generations deduct plan credits at the same cost as on the website" (https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions).
- **No API key**: "MCP connects through OAuth authorization, so you don't need an API key" (https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp).
- **Unlimited and free generations**: work via MCP in Claude, Cowork and ChatGPT. Not in Claude Code, CLI, Canvas or Supercomputer (https://higgsfield.ai/pricing.md). A free generation is used only when you ask for one (help center).
- **Conflict**: the blog says "Unlimited models and Free Generations work only on higgsfield.ai" (https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions). The newer pricing.md and help center say they also work via MCP in Claude and ChatGPT.
- **Model differences**: "Most of them. Some, such as Mangaka and Face Swap, work only on the website" (help center, same URL).
- **Story-related tools via MCP**: Anime Studio, Short Drama, Faceless Studio, Isekai, Genjutsu (help center, same URL).
- **Unattended or scheduled runs**: not stated on the MCP or help center pages. The blog says "Supercomputer can run scheduled batches on the same credits" (https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions).
- **Automation rules**: "Fair Use: This feature is designed for personal, human use only - automation tools, credential sharing, or reselling access are strictly prohibited" applies to Unlimited access (https://higgsfield.ai/pricing.md). The help center says MCP "falls under the Developer Terms" and you are "responsible for anything an agent generates through your account."
- **Parallel jobs**: Starter up to 2 videos; Plus up to 6 (https://higgsfield.ai/pricing.md). Ultra is "Unlimited paid parallel generations" in pricing.md, but the blog table says 8 video jobs (https://higgsfield.ai/blog/higgsfield-pricing-explained). These conflict.

## 5. Developer API

- **Billing**: separate product. "A subscription on higgsfield.ai and the API are two separate products with separate billing." Plan credits cannot move to the API balance (https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api).
- **Minimum top-up**: $5 (same help center page).
- **Balance expiry**: "Funds expire one year after they are added to the balance" (same page; also https://higgsfield.ai/blog/higgsfield-api).
- **Video prices, per second (starting rates, "Rates vary with resolution and audio")** (https://higgsfield.ai/blog/higgsfield-api):
  - Kling 2.5: $0.042/sec
  - Kling 2.6: $0.07/sec
  - Kling 3.0: $0.112/sec
  - Kling 4.0 Text to Video, 720p: $0.1257/sec (https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions)
  - Seedance 2.5: $0.0738/sec
  - Seedance 2.0: $0.9332/sec. This is far above Seedance 2.5 and I could not verify it.
  - Wan 3.0: $0.20/sec. No Wan 2.5 Speak or other Wan API price was found.
  - Other listed rates: PixVerse 6 $0.115/sec; MiniMax H3 $0.13/sec; LTX 2.5 Pro $0.17/sec; DoP $0.125 per generation.
- **Image prices**: Marketing Studio Image $0.0059/image; Soul 2 and Soul Cinema $0.0032/image (https://higgsfield.ai/blog/higgsfield-api).
- **Full rate list**: the blog points to open.higgsfield.ai/pricing, which I did not fetch.
- **Failed generations**: "You're only charged for generations that finish successfully. If a request fails, its cost returns to your balance automatically" (https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api).
- **Rate limits**: concurrency only, by funds added in the last 28 days: 2 below $25, 10 from $25, 20 from $100, 40 from $1,000 (https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions). Conflict: the API blog and help center say creating a key "unlocks 20 concurrent requests." No per-minute request limit is stated.
- **Output storage**: kept at least 7 days after creation (https://higgsfield.ai/blog/higgsfield-api).

## 6. Website credit costs (for comparison)

- Kling 4.0, 8s, 720p: 20 credits (https://higgsfield.ai/blog/ai-video-api-pricing-vs-subscriptions)
- Seedance 2.5, 5s: 35 credits at 720p, 80 at 1080p (https://higgsfield.ai/blog/higgsfield-pricing-explained)
- Seedance 2.0, 5s: 30 at 720p, 60 at 1080p (same page)
- Wan 2.5 Speak, 5s: 6 at 480p, 20 at 1080p (same page)
- Spending rules: failed generations are "usually returned automatically"; completed ones are not returned (https://higgsfield.ai/blog/higgsfield-pricing-explained).

## 7. Commercial use

- **Free**: No (https://higgsfield.ai/blog/higgsfield-pricing-explained).
- **Starter, Plus, Ultra**: Yes (same page). "Paid plans include commercial use."
- **Team and Scale**: paid plans, so commercial use should apply. The blog does not restate it for these plans. Indemnification is "Not included" on Team and Scale (https://higgsfield.ai/pricing.md).
- **API**: Yes. "Under the Higgsfield Terms of Use you hold the rights to use your generated content" (https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api).
- **MCP**: uses the same account, so I infer the same rights. No source says so directly.

## 8. Sales and discounts

- The only discounts found are in pricing.md's "Best prices right now" block: the first-month prices and the annual prices listed above (https://higgsfield.ai/pricing.md).
- **End date**: not stated on any fetched page.
- **Normal prices**: the list prices are given alongside each discounted price (see sections 1 and 2).
- The fetched pricing page text had no prices, so I cannot confirm the banner shown on the live site.
