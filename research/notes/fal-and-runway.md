# fal and Runway: prices

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

**Correction, later the same day.** fal's own pages for each model state the charge for clips without sound: $0.084 a second for [Kling 3.0 Standard](https://fal.ai/models/fal-ai/kling-video/v3/standard/image-to-video) and $0.112 for [Kling 3.0 Pro](https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video). Use those, not the $0.14 below.

**Pages read.** All seven loaded. Two fal pages were cut partway and the rest was model-summarized, so figures from the cut-off part are not verbatim. `runwayml.com/pricing` returned a 308 to `https://runway.com/pricing`, which I followed because it is the same pricing page. Source dates: fal's video-generators guide was updated 2026-09-08, and the Kling 3.0 vs 4.0 article was published 2026-11-03.

### fal

Key lines:
- https://fal.ai/pricing: "Model APIs are priced per output, per model, and drawn from prepaid credits."
- https://fal.ai/models/alibaba/wan-3.0/image-to-video: "For every second of video you generate, you will be charged $0.05 480p, $0.10 720p, or $0.20 1080p."
- https://fal.ai/learn/devs/kling-4-0-vs-kling-3-0: "Kling 4.0 is billed per second of output at $0.157 at 720p and $0.235 at 1080p."
- https://fal.ai/learn/tools/ai-video-generators: "On fal, 480p bills $0.05 per second, 768p $0.08, and 1080p $0.16." (MiniMax H3 Max)

Image-to-video, per second:
- **Wan 3.0** (`alibaba/wan-3.0/image-to-video`): 480p $0.05, 720p $0.10, 1080p $0.20 (model page). The pricing page lists a flat "$0.05 per seconds" for the same endpoint, which conflicts. The audio price split is not stated.
- **Kling 3.0**: the pricing page lists V3 Pro and V3 Standard image-to-video at "$0.14 per seconds" each. No Turbo tier is listed. The Kling article gives "$0.168 per second on Kling V3 Pro" at 1080p with audio, which conflicts with the pricing page. Its summarized remainder gives V3 Pro $0.112 audio off and $0.168 audio on. No 720p tier is listed.
- **Kling 4.0**: 720p $0.157, 1080p $0.235 (article). It is not on the pricing page. The article says API access is "coming soon," so it may not be callable yet.
- **Seedance 2.x**: billed per 1,000 tokens on the pricing page. Seedance 2.0 Fast image-to-video is $0.0112, 2.0 Mini is $0.007, and 2.5 is $0.0214. No standard 2.0, 2.5 Flash, or 2.6 image-to-video rate is listed. The article gives tokens = height × width × duration × 24 / 1024 (Seedance 2.5 section). For 720p 16:9 that is 108,000 tokens per 5 s, or $2.31 at the 2.5 rate. The article's "roughly $0.4730 per second" does not match its own $2.31 figure. Applying the same formula to 2.0 is my derivation, not fal's: about $0.242/s (Fast) and $0.151/s (Mini) at 720p 16:9.
- **LTX-2**: no "LTX-2" page was found. The article covers LTX-2.5, and it describes these as text-to-video prices. Pro is "$0.12 per second at 720p and $0.17 at 1080p." Fast is $0.09 at 720p and $0.13 at 1080p, "with audio included." No image-to-video price is stated.
- **MiniMax/Hailuo**: H3 Max image-to-video is "$0.05 per seconds" on the pricing page, with no resolution. H3 Max Turbo image-to-video is "$0.025 per seconds." The article's tiers are 480p $0.05, 768p $0.08, 1080p $0.16. 720p is not a tier. No non-H3 Hailuo page was found.

Image models (per image unless noted):
- Seedream V4.5 edit and text-to-image: $0.04 per image. Seedream 5.0 Pro: "$0.0675 per units," with the unit undefined.
- Nano Banana (original): $0.0398 per image. Nano Banana 2: $0.08. Nano Banana Pro: $0.15. Nano Banana 2.1: "$1 per units," undefined and inconsistent with the others.
- Z-Image: only Z Image Turbo, at $0.005 per megapixel.
- FLUX: schnell $0.003/MP, dev $0.025/MP, FLUX 2 $0.012/MP, FLUX 3 Image edit $0.048 per image.

Billing terms:
- Minimum deposit or top-up: not stated on any fal page read.
- Credit expiry: not stated.
- Failed requests: "You are not charged for server errors or for time spent waiting in the queue." Only server errors are covered, so other failures are not addressed.
- Free credits for new accounts: not stated.

### Runway API (Runway Dev)

- Price: "Credits can be purchased for $0.01 per credit in the developer portal for a project." (https://docs.dev.runwayml.com/guides/pricing/). The Dev page says "1 credit = $0.01" (https://dev.runwayml.com/pricing).
- Minimum purchase: not stated on either Dev page.
- Failed generations: "If an error on our side fails a generation, you get its credits back automatically." (https://dev.runwayml.com/pricing) This covers only errors on Runway's side. User-side failures are not addressed.
- Credit expiry and free credits: not stated.

Credits per second (docs; the Dev page matches where both list a model):
- Gen-4.5: 12. Gen-4 Turbo: 5 (no resolution stated). Act Two: 5 (not image-to-video).
- Wan 3.0: 480p 5, 720p 10, 1080p 20. Wan 3.0 Prime: 6.8, 14, 28.
- Kling 4.0: 720p 15.7, 1080p 23.5, 4K 54.9. Kling 4.0 Flash: 720p 9.4. The 20% promotion ended 2026-11-30 UTC, and list rates apply from 2026-12-01.
- Kling 3.0 Pro: 12 without audio, 17 with. Standard: 9 / 13. 4K: 43. O3 Standard 13, O3 Pro 17.
- Seedance 2.5: 480p 20, 720p 30, 1080p 68, 4K 110. 2.5 Flash: 480p 13, 720p 20. 2.0: 480p 14, 720p 30, 1080p 40, 4K 150. 2.0 Fast: 480p 11, 720p 24. 2.0 Mini: 480p 7, 720p 15.
- MiniMax H3 Max: 480p 5, 768p 8. Hailuo 3 Highspeed: 480p 4, 768p 6. Hailuo 3 Lite: 480p 3, 768p 4. The docs' `hailuo3` is 768p 10 plus 2 per start frame.
- Gemini Omni 1.2 Flash: 360p 2, 720p 7, 1080p 10, 4K 21, plus 1 credit per keyframe.
- Grok Imagine 1.5: 480p 10, 720p 16, 1080p 29, plus 1 per image reference including the start frame. 1.5 Lite: 480p 2, 720p 3, 1080p 14, plus 1 for the start frame.
- Veo 3.1: 40 with audio, 20 without. Veo 3.1 Fast: 15 / 10.
- Others: HappyWan 5 / 10 / 20 (480p/720p/1080p). PixVerse V7 3.552 / 7.104 / 14.208. Kling 4.5 Preview 6.6 (480p) and 24.6 (1080p). Happy Horse 1.0 15 (720p) and 30 (1080p).

### Runway consumer plans (https://runway.com/pricing, "Last updated: 2026-12-28")

- **Free**: $0; 125 one-time credits that do not expire.
- **Standard**: $15/mo monthly, or $12/mo annual ("billed $144/yr"). 625 credits/mo. No rollover.
- **Pro**: $35/mo monthly, or $28/mo annual ("billed $336/yr"). 2,250 credits/mo. No rollover. Top-up credits are available.
- **Max**: $95/mo monthly, or $76/mo annual ("billed $912/yr"). 9,500 credits/mo. "Roll over unused credits for 1 month."
- Per-credit cost (my arithmetic): Standard $0.024 monthly / $0.0192 annual. Pro $0.0156 / $0.0124. Max $0.010 / $0.008. The API rate is $0.01.
- Consumer top-up minimum: "The minimum purchase is 1,000 credits." Purchased credits never expire (https://runway.com/pricing).
- API access: no consumer plan lists it. The Dev FAQ says "Runway web app plans and credits are separate from Runway Dev credits, and neither carries over to the other." (https://dev.runwayml.com/pricing) Treat consumer plans as not including API access.

### Cheapest three per service, 5-second image-to-video

Arithmetic is per-second price × 5, or credits × $0.01.

**fal**
1. MiniMax H3 Max: 768p $0.08 × 5 = **$0.40**. 1080p $0.16 × 5 = **$0.80**. No 720p tier, so 768p is used.
2. LTX-2.5 Fast (text-to-video pricing; image-to-video not stated): 720p $0.09 × 5 = **$0.45**. 1080p $0.13 × 5 = **$0.65**.
3. Wan 3.0: 720p $0.10 × 5 = **$0.50**. 1080p $0.20 × 5 = **$1.00**.

Cheaper flat-rate entries with no resolution stated, so no 720p or 1080p figure: PixVerse V6 image-to-video $0.005/s ($0.025 per 5 s), Grok Imagine Video 1.5 image-to-video $0.01/s ($0.05), H3 Max Turbo image-to-video $0.025/s ($0.125).

**Runway**
1. Gemini Omni 1.2 Flash: 720p 7 × 5 = 35 + 1 keyframe = 36 cr = **$0.36**. 1080p 10 × 5 = 50 + 1 = 51 cr = **$0.51**.
2. Grok Imagine 1.5 Lite: 720p 3 × 5 = 15 + 1 = 16 cr = **$0.16**. 1080p 14 × 5 = 70 + 1 = 71 cr = **$0.71**.
3. Wan 3.0: 720p 10 × 5 = 50 cr = **$0.50**. 1080p 20 × 5 = 100 cr = **$1.00**.

Alternate: H3 Max at 768p is 8 × 5 = 40 cr = $0.40 (no 1080p).

Cross-check with Kling 4.0, which is not in either top three: fal 720p 5 × $0.157 = $0.785, and Runway 5 × 15.7 = 78.5, rounded up to 79 cr = $0.79. fal 1080p 5 × $0.235 = $1.175, and Runway 118 cr = $1.18.

### Caveats
- fal's pricing page and fal's model and article pages disagree on Wan 3.0 (flat $0.05 vs. tiers) and on Kling 3.0 ($0.14 vs. $0.168). I have reported both.
- The Kling 3.0 audio-off and voice-control rates come from the summarized part of the article, not verbatim text.
- The Gemini Omni, Grok, and Runway-only entries do not appear on any fal page I read, so there is no fal comparison for them.
