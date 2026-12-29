# 6. Monthly budget

For six-minute episodes. Checked 28 December 2026. Every subscription is at its normal price, after first-month offers end.

**One exception:** Higgsfield's credit prices are on sale until January 3, and it does not say what they will be afterwards. That affects only the rows that use Higgsfield credits. If credits cost 30% more, for example, Plus would cover three episodes instead of four.

| Setup | 4 episodes a month | 8 episodes a month | What you get |
|---|---|---|---|
| Near-zero | **$2** | **$2** | Moving paintings only, free voice, pictures from your ChatGPT plan |
| Hybrid, while NSS credits last | **$8** | **$24** | The same as below, without the Higgsfield bill. The credits there now last about six episodes |
| **Hybrid, paying per clip** | **$60** | **$128** | 8 AI video shots per episode, half the art reused, ElevenLabs voice |
| Hybrid, on a monthly plan | $67 | $153 | The same |
| Mostly AI, on a monthly plan | $258 | $532 | 85% AI video |

**My pick: hybrid.** Use the NSS credits first, then pay per clip. Mostly-AI costs about four times as much, and most of that money buys movement in shots that hold still anyway.

You can change any number and run it again: `python3 pipeline/tools/budget.py`

## Plan or pay per clip?

This is the Higgsfield part of the hybrid setup only: pictures, clips, music and effects.

| Episodes a month | Monthly plan | Pay per clip | Yearly plan, per month |
|---|---|---|---|
| 1 | $59 | **$13** | $30 |
| 2 | $59 | **$26** | $30 |
| 4 | $59 | $52 | **$30** |
| 5 | $129 | $65 | **$45** |
| 8 | $129 | $104 | **$45** |

- **Paying per clip beats a monthly plan at every number of episodes here**, and it costs nothing in a month you skip. At four episodes the saving is small.
- **A yearly plan is cheapest if you keep going**, but you pay $360 or $540 on day one. It pays for itself after about 28 or 42 episodes, so decide after a few steady months.
- **Where the prices come from.** Kling 3.0 without sound costs $0.112 a second on both [fal](https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video) and [Higgsfield's API](https://higgsfield.ai/blog/higgsfield-api), and pictures cost $0.04 on [fal](https://fal.ai/pricing). I found no per-use price for music and effects, so I valued them at the Plus rate.
- **It could be cheaper still.** fal's [Standard tier](https://fal.ai/models/fal-ai/kling-video/v3/standard/image-to-video) at $0.084 a second would bring four episodes down to $43. Make one clip on each tier and compare them before choosing.

## What is in one hybrid episode

| Item | Amount | Credits |
|---|---|---|
| Shots | 48, half of them reusing a picture | |
| New pictures | 24, at 1.6 tries each | 58 |
| AI clips | 8 of 5 seconds, at 2 tries each | 160 |
| Music and effects | | 50 |
| **Total** | | **268** |
| Voice | 5,200 characters, with 40% recorded again | 7,300 characters |

The tries are my assumption, not a measurement. The pilot will replace them with real numbers.

## The other costs

| Cost | Amount | Notes |
|---|---|---|
| Electricity | About $2 a month | Five hours of laptop time per episode, plus the HP left on, at [18 cents per kWh](https://www.eia.gov/outlooks/steo/) |
| Hosting | $0 | Everything runs at home |
| Storage | $0 | I estimate 0.6 GB to keep per episode, so about 55 GB after a year of 8 a month. This laptop has over 600 GB free |
| Backup | $0 | The 5 TB in the student Google offer while it lasts, or an external drive if you own one |

## Deposits and expiry

| Service | Smallest payment | What happens to unused money |
|---|---|---|
| Higgsfield API | [$5](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api) | Expires after one year |
| Higgsfield plan | One month | Credits vanish at the end of each month |
| ElevenLabs Starter | $6 | Credits carry over for up to two months while you stay subscribed |
| fal | Not stated on the pages I read | Not stated |
| Runway API | Not stated. Credits cost $0.01 each | Not stated |

## When promotions end

| Service | First month | Then |
|---|---|---|
| ElevenLabs Starter | $1, until January 12 | $6 |
| ElevenLabs Creator | $11 | $22 |
| Higgsfield Plus | $47 | $59 |
| Higgsfield Ultra | $79 | $129 |
| Google AI Pro for students | Free for a year | $19.99 a month, charged automatically |
| Higgsfield credit prices | Sale until January 3 | Unknown. The code refuses the old prices after that date and asks for new ones |

## What I would pay for, in order

1. **ElevenLabs Starter, $6.** The voice is in every second of every episode, so it improves the show more than anything else you can buy.
2. **Nothing else while the NSS credits last.** The 1,991 there now cover the pilot and about six long episodes. Team credits do not roll over, so ask the owner when they reset.
3. **A small deposit on fal,** only when those credits run out. Test first that its pictures match your character sheets, because the sheets were made with a newer picture model than the one priced here.
4. **A yearly Higgsfield plan,** only after a few steady months.

## What I would skip

| Skip | Why |
|---|---|
| Higgsfield Starter, $19 | The worst price per credit, over 40% more than Plus |
| Any "Unlimited" plan | [Automation is banned on it](https://higgsfield.ai/pricing.md) |
| A Runway plan | Its credits [do not work in code](https://dev.runwayml.com/pricing) |
| n8n cloud, Make, Zapier | They cannot make the film |
| Seedance 2.6 at 1080p as the default | Eight times the price of Kling 3.0 Turbo |
| Cloud servers with graphics cards | Nothing here needs one |

## Do not count on income yet

From February 1, 2027, new YouTube partners need [1,000 subscribers, plus 8,000 watch hours in a year or 20 million Shorts views in 90 days](https://support.google.com/youtube/answer/12843009?hl=en). Facebook's programme is [invite-only](https://creators.facebook.com/tools/facebook-content-monetization). Plan as if the channel earns nothing in its first year.

## Spent so far

| | Used | Limit |
|---|---|---|
| Higgsfield credits | 9 | 600 for the pilot |
| ElevenLabs characters | 0 | 10,000 for the pilot |
| Your money | $0 | |

`katha spend` shows every job.
