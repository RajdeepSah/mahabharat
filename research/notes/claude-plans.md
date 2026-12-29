# Claude: what the subscription covers

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

**Summary:** Subscription sign-in is the path that draws from plan limits, and an API key is only needed for building products or for the monthly API credits. Scheduled personal use is not explicitly addressed. Overage can charge your card if you enable usage credits, and the default is to stop only if they are off.

**1. Do `claude -p` and Agent SDK draw from subscription limits?**
- Yes, when signed in with your plan: "when you're signed in with your Claude plan, the Claude Agent SDK and `claude -p` still draw from your subscription limits." (https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan)
- Date-stamped changes on that page:
  - "**Update October 7, 2026:**" Max, Ultra and Team plans got monthly API credits. These cover `claude -p` only when run with an API key from a linked Console organization. "Nothing changes for your plan." (same URL)
  - "**Update June 15, 2026:** We've paused the previously-announced changes to Claude Agent SDK usage. For now, nothing has changed." The page gives no date for resuming them. (same URL)
- The page is stamped "October 30, 2026", which is the latest date it shows. Today is 2026-12-28, so check it again before relying on it.

**2. Is scheduled, unattended personal use allowed with a subscription, or is an API key required?**
- Subscription OAuth is "intended exclusively for purchasers of Claude Free, Pro, Max, Ultra, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications." (https://code.claude.com/docs/en/legal-and-compliance)
- Developers building products should use an API key: "should use API key authentication through Claude Console or a supported cloud provider." (same URL)
- Restrictions target third parties: "Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users." (same URL)
- The page also says: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK." (same URL)
- It does not mention cron, scheduled jobs or unattended runs. Your case (your own account, your own laptop, no other users) falls outside the third-party restrictions, but the page does not explicitly approve it. The closest standard is "ordinary, individual usage."
- An API key is only required if you want the API credits or a metered setup. The page says customers may provision their own keys "for use by the customer's own authorized users" when billed to the key owner. (same URL)

**3. Which plans include monthly API credits, how much, and what they cover?**
- Max: $100 USD/month. Ultra: $200 USD/month. Team: $20 per Standard seat and $100 per Premium seat, pooled and capped at $500. Free, Pro and Enterprise are not eligible. (https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers)
- Covers "Claude API, Claude Managed Agents, the Claude Agent SDK, and playground." Does not cover "Claude Code, extra usage in the Claude apps," or cloud platforms. (same URL)
- Credits are spent only through a linked Console organization. "Unused credits expire at the end of each billing cycle... and don't roll over." (same URL)
- The credits "don't change your usage limits in Claude or Claude Code." (same URL)
- Pricing page: Max "$100 a month in API credits to build on the Claude Platform," Ultra "$200 a month in API credits." (https://claude.com/pricing)

**4. Current monthly prices (https://claude.com/pricing)**
- Free: "$0", "Free for everyone."
- Pro: "$17 Per month with annual subscription discount ($200 billed up front). $20 if billed monthly."
- Max: "$100 Per month."
- Ultra: "$200 Per month."
- Team: Standard seat "$20 Per seat / month if billed annually. $25 if billed monthly." Premium seat "$100 ... annually. $125 if billed monthly."
- Enterprise: "US$20/seat/month + tax, billed annually, 20 seat minimum," plus usage at API rates.
- The page says "Price and plans are subject to change at Anthropic's discretion." The pricing page was cut off at the end of the fetch. The plan prices above were all visible before the cut.

**5. What happens at limits? Can it charge money, and how is that controlled?**
- Default: with usage credits off, you are limited to your plan's included usage. The help article says, "Instead of being blocked when you reach one of your plan's limits, you can switch to consumption-based pricing at standard API rates." That is the opt-in path. (https://support.claude.com/en/articles/12429409-manage-usage-credits-for-paid-claude-plans)
- Usage credits are opt-in. Enable them in "Settings > Usage" and set a spend cap with "Adjust limit" or "Set to unlimited." Auto-reload is also optional. (same URL)
- Usage credits apply to Claude Code terminal use: "Usage credits apply to both Claude conversations and Claude Code terminal usage." This article does not name `claude -p` or the Agent SDK specifically. (same URL)
- Usage credits are "charged separately from your paid Claude subscription and appear as additional charges on your bill." They are non-refundable. Purchases from December 7, 2026 onward expire after 12 months. (same URL)
- The Console API credits (question 3) run out with no charge to the plan. "API requests stop until your next monthly API credits arrive." Purchased credits or auto-reload would still charge. (https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers)

**Not found:** The pages do not say whether scheduled or cron runs are approved as unattended use. Two items were not checked: the Team and Enterprise usage-credit article and the Consumer Credit Terms linked from the pages.
