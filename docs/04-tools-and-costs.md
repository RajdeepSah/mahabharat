# 4. Tools and real costs

Prices were checked on 28 December 2026. Higgsfield's credit prices are on sale until January 3. The rest are normal prices. Raw notes with every link are in [research/notes](../research/notes/).

## Short answer

- **Pictures and AI clips:** Higgsfield, through the connector you already have. The NSS credits cover the pilot many times over.
- **Voice:** ElevenLabs Starter, $6 a month, if it wins the listening test. Kokoro is free and already works.
- **When the NSS credits run out:** pay per clip on fal. It costs less than a monthly Higgsfield plan at one to eight episodes, and nothing in a month you skip. [Chapter 6](06-budget.md) has the sums.
- **Not on your own machine:** AI video. Neither laptop is suited to it.

## Higgsfield: four doors to the same models

| | Website | Connector in Claude | Command-line tool | API |
|---|---|---|---|---|
| Pays with | Plan credits | The same credits | The same credits | Separate dollars, [$5 minimum](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api) |
| Runs with nobody there | No | Only inside a Claude session | Yes | Yes |
| Best for | Browsing styles | The pilot: Claude sees each result and judges it | Scheduled runs | Extra capacity, or having no subscription |
| Watch out for | "Unlimited" plans [ban automation](https://higgsfield.ai/pricing.md) | | Needs Node and one sign-in | Money expires after a year. Results are only guaranteed for 7 days, so download them |

| Plan | Credits a month | First month | Normal price | If paid yearly |
|---|---|---|---|---|
| Starter | 270 | $19 | $19 | $19 |
| Plus | 1,200 | $47 | $59 | $30 |
| Ultra | 3,000 | $79 | $129 | $45 |
| Ultra | 6,000 | $150 | $250 | $80 |
| Ultra | 9,000 | $225 | $375 | $119 |

Source: [Higgsfield's price list](https://higgsfield.ai/pricing.md). Monthly credits do not roll over, and extra packs expire after 90 days. As a member of the NSS team you can spend its credits but not buy more.

## One five-second clip, on every service

| Where | Model | Size | Cost |
|---|---|---|---|
| fal, Runway API | MiniMax H3 Max | 768p | $0.40 |
| fal | Kling 3.0 Standard | 1080p | $0.42 |
| Runway API | Kling 3.0 Standard | not stated | $0.45 |
| **Higgsfield Plus** | **Kling 3.0 Turbo** | **1080p** | **10 credits, $0.49** |
| Runway API | Gemini Omni 1.2 Flash | 1080p | $0.51 |
| fal, Higgsfield API | Kling 3.0 Pro on fal, Kling 3.0 on Higgsfield | 1080p on fal | $0.56 |
| Higgsfield Plus | Wan 3.0 | 1080p | 15 credits, $0.74 |
| fal | MiniMax H3 Max | 1080p | $0.80 |
| Higgsfield Plus | Kling 4.0 | 1080p | 18.75 credits, $0.92 |
| fal, Runway API | Wan 3.0 | 1080p | $1.00 |
| fal, Runway API | Kling 4.0 | 1080p | $1.18 |
| Higgsfield Plus | Seedance 2.6 | 1080p | 80 credits, $3.93 |

These are silent clips, because we add our own sound. For the same model, the shops charge almost the same. A Higgsfield plan is about a quarter cheaper at this week's sale prices, and only if you use every credit. Between models at the same size, the gap is eight times. **So the bill depends on which model you pick and how many takes you throw away, not on the shop.**

Sources: [fal prices](https://fal.ai/pricing), [fal's model guide](https://fal.ai/learn/tools/ai-video-generators), [Runway API prices](https://docs.dev.runwayml.com/guides/pricing/), and [quotes for our own jobs](../research/notes/higgsfield-quotes.md).

| | Higgsfield | fal | Runway |
|---|---|---|---|
| Monthly plan needed | No, but it is how the connector works | No | No |
| Plan credits work in code | Yes, through the command-line tool | | [No, the API is billed separately](https://dev.runwayml.com/pricing) |
| Pictures, voice and music too | Yes | Yes | Partly |
| My verdict | **Use it now.** Connected, and already paid for | **Next choice,** once the NSS credits end | Skip. Nothing we need that the others lack |

## What runs free on your own computer

Tested on the Acer Nitro this session runs on, using only its processor:

| Job | Tool | Result |
|---|---|---|
| Narration | Kokoro | 62.6 s of speech in 19.8 s |
| Finding when each word is spoken | faster-whisper | 98% of words heard, typically 0.01 s off |
| Turning a painting into a moving shot | Depth Anything V2 | 1.8 s per picture |
| The whole film | ffmpeg and our code | 71 s film in 127 s, starting from nothing |
| AI video | LTX-2 | **Not tested.** [Others report](../research/notes/local-tools.md) it running on an 8 GB laptop card with 64 GB of memory. This one has 14.8 GB |

The HP has not been tested, because I have no access to it. [Chapter 5](05-build-vs-buy.md#your-hp) says how to check it.

## Free voice or paid voice

| | Kokoro | ElevenLabs Starter |
|---|---|---|
| Price | $0 | $6 a month, [$1 for the first](https://elevenlabs.io/pricing) until January 12 |
| Allowance | No limit | 30,000 characters, about four 6-minute episodes with retakes |
| Your own voice | No | Yes, from 1 to 2 minutes of recording |
| Sanskrit names | Good after I wrote a sound list | Reads the same sound list. Not heard yet |
| Direction such as "low, urgent" | No | Yes |
| Hindi | Included, not tested | Included, in 90+ languages |
| Selling videos made with it | Allowed | Allowed on Starter, not on Free |
| Surprise bills | None | None, as long as Auto Top Up stays off |

## What Claude and ChatGPT already cover

| | Included in what you pay | Billed separately |
|---|---|---|
| **Claude** | Claude Code, script writing, checking pictures, driving the Higgsfield connector. [`claude -p` uses the same plan limits](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan) when you are signed in | Anything using an API key. Extra usage past your limits is off until you turn it on |
| **ChatGPT Plus** | Codex, and making pictures. [Both share one allowance](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits), and a picture uses 3 to 5 times as much as a normal message | The OpenAI API |

Anthropic's rules describe ["ordinary, individual usage"](https://code.claude.com/docs/en/legal-and-compliance). They do not mention personal scheduled jobs either way, so keep unattended Claude runs small.

## Student offers

| Offer | What you get | Verdict |
|---|---|---|
| [Google AI Pro](https://gemini.google/students/) | One year free for US college students aged 18+, with 5 TB of storage. **Sign up by December 31, 2026.** Needs a card and renews at $19.99 a month | Take it if you qualify, and set a reminder to cancel |
| [GitHub Student Pack](https://education.github.com/pack) | A free domain name, Heroku credit, Azure credit | Useful for a website. Contains no AI video or image credits |
| [Azure for Students](https://azure.microsoft.com/en-us/free/students) | $100, no card, and half a million characters of speech a month. Full-time university students only | Do not use it for this channel. The terms are for education and non-commercial work |
| Runway | [No student discount listed](https://runway.com/pricing) | |

None of these appear in the [budget](06-budget.md). They are extras, not a plan.

## Where official pages contradict each other

| Topic | One page says | Another says | What I used |
|---|---|---|---|
| ElevenLabs Starter allowance | [30,000](https://elevenlabs.io/pricing) | [75,000](https://elevenlabs.io/pricing/api) | 30,000 |
| Higgsfield Team size | 2 to 9 seats | 3 to 15 members | Does not affect us |
| fal, Kling 3.0 per second | [$0.13 to $0.17](https://fal.ai/pricing) in the price list | $0.084 for [Standard](https://fal.ai/models/fal-ai/kling-video/v3/standard/image-to-video) and $0.112 for [Pro](https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video) without sound, on the model pages | The model pages, because they state the actual charge |
| fal, Wan 3.0 per second | [flat $0.05](https://fal.ai/pricing) | [$0.05, $0.10 or $0.20 by size](https://fal.ai/models/alibaba/wan-3.0/image-to-video) | By size |
| Make, Core plan | $12 | $9 to $11 | $9 to $12 |
