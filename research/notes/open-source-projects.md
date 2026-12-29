# Existing projects and one research paper

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

**1. Pixo roundup: https://pixo.video/blog/open-source-ai-video-pipelines**

The page gives owner/repo, stars and a one-line description for each project, but it does not state licences or per-project paid services. The article is written by Pixo, which sells a hosted competing product, so treat its judgments as a competitor's view. The star counts are from 2026-09-04.

I picked the 10 most relevant to consistent characters across episodes. OpenMontage is included for breadth, though the page doesn't say it handles characters.

- **Toonflow**, HBAI-Ltd/Toonflow-app, 15.1k stars. Novels to animated short dramas, using a ScriptAgent and ProductionAgent on an infinite canvas. (https://pixo.video/blog/open-source-ai-video-pipelines)
- **huobao-drama**, chatfire-AI/huobao-drama, 14.8k. "One sentence to finished short drama," end to end. (same URL)
- **ViMax**, HKUDS/ViMax, 12.3k. Director, screenwriter and producer agents (HKU), with idea-, script- and novel-to-video workflows. (same URL)
- **ArcReel**, ArcReel/ArcReel, 4.3k. Novel to assets, storyboard, video and editor drafts, with cost tracking. Covered in section 2. (same URL)
- **Jellyfish**, Forget-C/Jellyfish, 6.3k. Script to structured storyboard to cross-shot consistency to final cut. This is the only one the page explicitly ties to cross-shot consistency. (same URL)
- **lumenx**, alibaba/lumenx, 1.2k. Novel to short animated drama, full chain. (same URL)
- **shuohao-skills**, eternityspring/shuohao-skills, 2.7k. Short-drama skill set covering characters, outline, scenes, script and storyboard. Runs inside a coding agent. (same URL)
- **drama-skills**, zenstory-ai/drama-skills, 1.6k. Full-chain short-drama skills with an independent review step. (same URL)
- **aimangastudio**, morsoli/aimangastudio, 1.5k. AI manga/comic-drama production covering script, storyboard and character style. (same URL)
- **OpenMontage**, calesthio/OpenMontage, 56.1k. 12 production pipelines, 100+ tools and 700+ agent skill files, with the coding assistant as orchestrator. (same URL)

Costs and warnings the article gives:
- Self-hosted pipelines are free, but real costs are model API spend, "typically several dollars to tens of dollars per finished minute, dominated by retries." (https://pixo.video/blog/open-source-ai-video-pipelines)
- Skills-based tools need your own keys for every model, and "the retry loops agents love can multiply that bill quickly." (same URL)
- Self-hosting while juggling "3–5 model API accounts is a hidden tax." (same URL)
- "One-click output is watchable, not publishable. Cross-shot character consistency, audio sync, and narrative pacing are exactly where full automation breaks." (same URL)
- Many of these repos "will not survive a year," and some once-leading projects have gone quiet. (same URL)

**2. ArcReel: https://themenonlab.blog/blog/arcreel-story-to-video-multi-agent-pipeline**

This is a third-party blog post dated 2026-07-28. It is not an official source.
- Built on the Claude Agent SDK, with a main agent that delegates to subagents. Subagents cover character and clue analysis, narration splitting, drama-script normalisation, episode scripts and asset generation. (https://themenonlab.blog/blog/arcreel-story-to-video-multi-agent-pipeline)
- Stages, in order: novel parsing into a character/relationship/timeline graph; character design reference images, generated first; episode planning; script generation with review loops; storyboard images that reference the character designs; video synthesis; FFmpeg composition with subtitles. (same URL)
- It asks for user approval between phases. (same URL)
- It has three content modes: narration, drama, and ad/short. (same URL)
- Licence: AGPL-3.0, stated in the cost section. (same URL)
- GitHub: github.com/ArcReel/ArcReel. The Pixo page gives the same owner and repo. (same URL, and https://pixo.video/blog/open-source-ai-video-pipelines)
- Model providers, which the post says you choose and configure:
  - Image: Gemini (Nano Banana 2), Grok, OpenAI (GPT Image 2), Vidu, MiniMax, Kling, or custom OpenAI-compatible endpoints.
  - Video: Veo 3.1, Seedance 2.0, Grok, Sora 2, Vidu Q3, and others.
  - Text: Gemini 3.1 Pro, GPT-5.5, Grok 4.20, Qwen.
  - The post does not say which of these are mandatory. (same URL)
- Setup: Docker Compose from the `deploy` folder, UI at localhost:1241, Python 3.12+, React 19 frontend, FastAPI backend. No local GPU is needed. (same URL)
- It has cost estimates before generation and tracks estimated versus actual cost per project, episode and shot. (same URL)

**3. Paper: https://arxiv.org/html/2512.16954v1 ("Lights, Camera, Consistency", arXiv 2512.16954v1)**


Method:
- An LLM writes a JSON blueprint containing an art style, character sheets, and a scene breakdown. (https://arxiv.org/html/2512.16954v1)
- A text-to-image model makes character reference images, which the paper calls "Asset-First." (same URL)
- For each scene, an image-to-image model makes a seed frame. It is conditioned on the scene text, the character references, and, where the LLM decides it applies, the previous scene's last frame. The paper calls this the "Temporal Bridge." (same URL)
- An image-to-video model (the paper cites Veo) animates each seed frame into a clip of about 8 seconds at 24 fps. The clips are then concatenated, with audio added. (same URL)
- No LoRA or fine-tuning is used. The paper names the LLM (Gemini 2.5) but does not name the text-to-image or image-to-image models. (same URL)

Measured results:
- Character consistency on the paper's own 0–10 metric: the full pipeline scored 7.99. Removing the character-reference stage dropped it to 5.78. Removing the seed frame dropped it to 0.55. (https://arxiv.org/html/2512.16954v1, Table 1 and Section 5.1)
- The paper's Table 1 reports only four named characters (Finn, Felica, Brutus, Chad). The paper does not report sample sizes, variance or significance tests for this comparison. Its evaluation uses 39 prompts, all Indian-themed. (same URL, Sections 4.1 and 5.1)
- The paper says script adherence was weaker than prompt adherence: 3.49 versus 4.47, on a 1–5 scale. (same URL, Section 5.3)
- The paper's own limitations: errors compound across stages, and the video model controls the final motion and gait. (same URL, Section 7)
