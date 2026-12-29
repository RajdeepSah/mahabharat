# 5. What to build, what to reuse

## Short answer

Build one small Python program and start it with the timer that is already in Linux. Do not add n8n, Make or Zapier.

The hard part of this project is not connecting services. It is making the film: timing cuts to words, moving the camera, labelling fiction, and never paying or uploading twice. No automation tool does that for you, so the code has to exist either way.

## Python, TypeScript, n8n, Make or Zapier

| | Price | Can it make the film on your laptop? | Verdict |
|---|---|---|---|
| **Python** | $0 | Yes. The free voice, word timing and depth models all run in it directly | **Use this** |
| TypeScript | $0 | Partly. [Remotion](https://github.com/remotion-dev/remotion) is excellent for moving text and graphics, but the free AI models would still need Python next to it | Good second choice if you prefer it |
| n8n on your laptop | [$0](https://n8n.io/pricing/) | Only by calling the same Python program | Skip. It is one more server to keep running |
| n8n cloud | [€20 a month](https://n8n.io/pricing/), paid yearly | No. It cannot see files on your laptop | Skip |
| Make | [Free for 1,000 actions a month](https://www.make.com/en/pricing), then about $9 to $12 | No | Skip |
| Zapier | [Free for 100 tasks a month](https://zapier.com/blog/zapier-pricing/), two steps each. $29.99 a month for more, or $19.99 paid yearly | No | Skip |

**When I would change my mind:** if other people need to approve episodes from their phones, n8n on the laptop is a quick way to send them a message with two buttons.

## Projects that already do something similar

I read their descriptions and licences. I did not install any of them.

| Project | What it does | Licence | Use for us |
|---|---|---|---|
| [ArcReel](https://github.com/ArcReel/ArcReel) | Novel to characters, storyboard, then video. Tracks cost. The closest match | AGPL-3.0 | Study only. Copying its code could oblige you to publish yours |
| [Toonflow](https://github.com/HBAI-Ltd/Toonflow-app) | Novel to short animated drama, in TypeScript | MIT | Free to borrow from |
| [ViMax](https://github.com/HKUDS/ViMax) | Director, writer and producer agents | MIT | Free to borrow from |
| [Jellyfish](https://github.com/Forget-C/Jellyfish) | Script to storyboard to video, focused on consistency between shots | Apache-2.0 | Free to borrow from |
| [AIComicBuilder](https://github.com/LingyiChen-AI/AIComicBuilder) | Script to animated comic | Apache-2.0 | Free to borrow from. Last update April 2026 |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | A coding assistant that runs video production | AGPL-3.0 | Study only |
| [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | Topic to stock-footage short | MIT | Wrong format. It has no characters |
| [ShortGPT](https://github.com/RayVentura/ShortGPT) | Automated shorts | MIT | No updates since February 2025 |

**Why not just use one?** None of them checks a story against its source, labels fiction, or keeps one upload record per platform. Those three things are what make this channel trustworthy. A [review of these tools](https://pixo.video/blog/open-source-ai-video-pipelines), written by a company that sells a competing service, says one-click results are "watchable, not publishable" and that the bill is "dominated by retries". The second point matches the [budget](06-budget.md).

## What we reused and what we wrote

| Reused, free | For |
|---|---|
| [ffmpeg](https://ffmpeg.org/) | Cutting, joining, captions, loudness |
| [Kokoro](https://github.com/hexgrad/kokoro) | The free narrator |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | When each word is spoken |
| [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2), small | How far away each part of a picture is. Only the small version is free for commercial use |
| SQLite, OpenCV, Pillow | Records, camera moves, text |
| [Ganguli's translation](https://www.gutenberg.org/ebooks/15475) | The story |

| Written for this project | Why nothing existing fits |
|---|---|
| Source checking and fiction labels | Specific to this show |
| Cuts tied to spoken words | So any narrator can be swapped in |
| The gold-to-teal crack | It is the show's signature |
| Spending limits and the upload record | They protect your money and your channel |

That is about 3,100 lines of program and 1,000 lines of tests. No code was copied from the projects above. The order of work, character sheets before pictures before video, is the one idea I took from ArcReel and a [research paper](https://arxiv.org/html/2512.16954v1).

**Still to write:** the wide layout for six-minute episodes, the unattended writing and picture steps, automatic thumbnail upload, and Facebook's separate route for videos longer than 90 seconds.

## Your HP

The HP 14-ep2000 is [listed with an Intel N150](https://www.notebookcheck.net/HP-14-ep2000.1185994.0.html), a small low-power processor, with no separate graphics card. I found no reliable memory size, because it varies by model.

I have no access to it. This session runs on your Acer Nitro, so every speed in these documents comes from the Nitro.

**To find out what the HP can do,** copy [machine_check.py](../pipeline/tools/machine_check.py) to it and run:

```bash
python3 machine_check.py
```

It takes about a minute, sends nothing anywhere, and estimates how long a film would take.

| Job | Which laptop |
|---|---|
| Uploading on a schedule | HP. It is light work and cheap to leave on |
| Rendering | Either. The HP will be slower, so use `--workers 1` there. That way the largest process needed only 1.4 GB of memory on the Nitro |
| AI video | Neither. That happens on Higgsfield's computers |

## Why there is no Blender

Character sheets already keep faces and clothes the same, and nothing in the pilot needs the same room from many angles. Building a 3D war camp first would delay the pilot without improving it. Add it if an episode keeps returning to one place and the pictures of that place disagree with each other.
