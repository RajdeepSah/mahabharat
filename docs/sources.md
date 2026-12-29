# Sources

The facts that decisions rest on. Everything was checked on 28 December 2026. "Conflict" means two sources disagree, and says which one the plan uses. Full quotes are in [research/notes](../research/notes/).

## YouTube

| Fact | Source | Conflict |
|---|---|---|
| Uploads from unreviewed apps are no longer locked to private, since November 2, 2026 | [Revision history](https://developers.google.com/youtube/data/revision_history) | Many older guides still say they are |
| 100 uploads a day, separate from the 10,000 units for everything else | [Quota costs](https://developers.google.com/youtube/v3/determine_quota_cost) | |
| A missing privacy setting means public | [videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert) | |
| Paid promotion must be stated since November 16, 2026 | [Revision history](https://developers.google.com/youtube/data/revision_history) | |
| Thumbnails work for Shorts since November 3, 2026, once the video is processed | [thumbnails.set](https://developers.google.com/youtube/v3/docs/thumbnails/set) | |
| Sign-ins end after 7 days while an app is in Testing | [Google sign-in](https://developers.google.com/identity/protocols/oauth2) | |
| Personal apps need no review, and that 7-day limit does not apply | [App audience](https://support.google.com/cloud/answer/15549945) | It does not say whether they may upload to YouTube |
| Realistic AI scenes need a label. Animation and a copy of your own voice do not | [AI disclosure](https://support.google.com/youtube/answer/14328491?hl=en) | |
| A label alone does not reduce reach or earnings | [AI disclosure](https://support.google.com/youtube/answer/14328491?hl=en) | |
| Mass-produced, templated AI stories are not paid. A series with distinct stories can be | [Monetisation rules](https://support.google.com/youtube/answer/1311392?hl=en) | |
| From February 1, 2027: 1,000 subscribers, plus 8,000 hours or 20 million Shorts views | [Programme changes](https://support.google.com/youtube/answer/12843009?hl=en) | |
| Vertical videos up to 3 minutes are Shorts | [Three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en) | |
| Animation for everyone is not "made for kids" | [Audience](https://support.google.com/youtube/answer/9528076?hl=en) | |

## Facebook

| Fact | Source | Conflict |
|---|---|---|
| Reels through the API: 3 to 90 seconds, 30 a day, with an AI label | [Reels publishing](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) | |
| An app used only by its own team needs no App Review | [Access levels](https://developers.facebook.com/docs/graph-api/overview/access-levels/) | The [Video API overview](https://developers.facebook.com/docs/video-api/overview/) says all permissions need it. A draft upload will settle it |
| Posts from an app in development are visible only to its team | [App modes](https://developers.facebook.com/documentation/development/build-and-test/app-modes) | |
| Long-lived Page tokens do not expire | [Long-lived tokens](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived/) | |
| Unlabelled realistic AI video is dropped from recommendations | [AI labels](https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/) | |
| Earning is by invitation | [Content Monetization](https://creators.facebook.com/tools/facebook-content-monetization) | |
| Keep text out of the top 14%, bottom 35% and side 6% | Several third-party guides | I could not find the numbers on Meta's own pages. The film follows them anyway |

## Making pictures and video

| Fact | Source | Conflict |
|---|---|---|
| Higgsfield plan prices | [Price list](https://higgsfield.ai/pricing.md) | It gives Team as 2 to 9 seats in one place and 3 to 15 in another |
| The connector uses the same credits as the website | [Connector help](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp) | |
| The API is billed apart, from $5, and the balance lasts a year | [API help](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api) | |
| Kling 3.0 on the API from $0.112 a second | [API blog](https://higgsfield.ai/blog/higgsfield-api) | It is a starting price, and may be higher at 1080p |
| Automation is banned on Unlimited access | [Price list](https://higgsfield.ai/pricing.md) | It says nothing about automation with normal credits |
| Credit prices for our own jobs | [Quotes](../research/notes/higgsfield-quotes.md) | Taken during a sale that ends January 3 |
| fal charges $0.084 a second for Kling 3.0 Standard and $0.112 for Pro, without sound | [Standard](https://fal.ai/models/fal-ai/kling-video/v3/standard/image-to-video), [Pro](https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video) | Its [price list](https://fal.ai/pricing) shows more. See [chapter 4](04-tools-and-costs.md#where-official-pages-contradict-each-other) |
| Runway API costs $0.01 a credit, and web credits do not work in it | [Runway API](https://docs.dev.runwayml.com/guides/pricing/), [Runway FAQ](https://dev.runwayml.com/pricing) | |
| Consistency falls from 7.99 to 5.78 without character sheets, and to 0.55 without a first frame | [Research paper](https://arxiv.org/html/2512.16954v1) | One small study with four characters |

## Voice

| Fact | Source | Conflict |
|---|---|---|
| Starter: $6 a month, $1 for the first, commercial use, voice copying | [Pricing](https://elevenlabs.io/pricing) | |
| Starter includes 30,000 characters | [Pricing](https://elevenlabs.io/pricing) | The [API page](https://elevenlabs.io/pricing/api) says 75,000. The budget uses 30,000 |
| New plans stop when credits run out, unless you turn on Auto Top Up | [Pay as you go](https://elevenlabs.io/docs/overview/administration/pay-as-you-go) | |
| v4 has two settings and reads phonetic spelling | [v4 guide](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4) | |

## Subscriptions and student offers

| Fact | Source | Conflict |
|---|---|---|
| `claude -p` uses your plan's limits | [Claude help](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) | |
| Plans are meant for "ordinary, individual usage" | [Claude Code terms](https://code.claude.com/docs/en/legal-and-compliance) | Scheduled personal jobs are not mentioned |
| Codex and pictures share one ChatGPT Plus allowance | [ChatGPT help](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits) | |
| Google AI Pro is free for a year if claimed by December 31, 2026 | [Google](https://gemini.google/students/) | |
| Azure student credit is for education and non-commercial work | [Azure](https://azure.microsoft.com/en-us/free/students) | |

## Everything else

| Fact | Source | Conflict |
|---|---|---|
| The HP 14-ep2000 has an Intel N150 and no graphics card | [Notebookcheck](https://www.notebookcheck.net/HP-14-ep2000.1185994.0.html) | HP's own page was not found. Memory size unknown |
| US home electricity: about 18 cents per kWh | [EIA](https://www.eia.gov/outlooks/steo/) | |
| n8n, Make and Zapier prices | [n8n](https://n8n.io/pricing/), [Make](https://www.make.com/en/pricing), [Zapier](https://zapier.com/blog/zapier-pricing/) | Make's pages give $9, $11 and $12 for the same plan |
| JioHotstar's AI Mahabharat drew millions of views, and ridicule for modern furniture | [Business Today](https://www.businesstoday.in/trending/entertainment/story/ikea-us-time-bhi-raha-hoga-netizens-on-ai-mahabharat-series-with-modern-props-in-ancient-setting-500640-2025-11-03) | |
| The translation is in the public domain in the US | [Project Gutenberg](https://www.gutenberg.org/ebooks/15475) | Not checked for other countries |
