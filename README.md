# Katha

Short films from the Mahabharata. Each one retells a real scene, then asks "what if?", and always shows which part is which.

## Start here

1. **Watch the [test film](episodes/ep001/renders/ep001-en-standin-placeholder.mp4)** (71 seconds). The timing, voice, captions, sound and labels are real. The pictures are free stand-ins, waiting for the painted ones.
2. **Look at the [four characters](assets/library/characters/all-four.jpg)** and the [three Krishna options](assets/library/characters/krishna/options.jpg). I recommend B.
3. **Say yes, or what to change.** The pilot's pictures are made only after that.

## Where things stand

| Part | State |
|---|---|
| Story, script and shot list for episode 1 | Done, with every quote checked against the book |
| Program that makes the film | Works |
| Character designs | **Waiting for you** |
| Painted pictures and AI clips for the pilot | After you approve |
| Voice test: yours against ElevenLabs | Ready. Needs your recording and a key |
| Uploading to YouTube and Facebook | Works against pretend platforms. Never used on a real account |
| Wide layout for six-minute episodes | Not built |
| Running with nobody there | Uploading: ready. Writing and painting: not built |

Spent: 9 of the 600 Higgsfield credits set aside for the pilot, and none of your money.

## The recommended stack

| Job | Use |
|---|---|
| Writing and checking | Claude, on the plan you have |
| Pictures and AI clips | Higgsfield with the NSS credits, then fal, paying per clip |
| Movement for most shots | Our own code and ffmpeg, free |
| Voice | ElevenLabs Starter at $6 a month if it wins the test. Kokoro, free, if not |
| Running it all | One Python program, a small database file, and Linux's own timer |
| Skip | n8n, Make, Zapier, Runway, Blender for now |

Expect about **$8 a month** for four episodes while the NSS credits last, and about **$60** after that.

## Read next

| | |
|---|---|
| [1. Format and pilot](docs/01-format-and-pilot.md) | The show, the pilot, and the ideas behind it |
| [2. Story bible](docs/02-story-bible.md) | How faces, clothes, voices and facts stay the same |
| [3. Workflow](docs/03-workflow.md) | From book to upload, and who decides what |
| [4. Tools and costs](docs/04-tools-and-costs.md) | Higgsfield, fal, Runway, local tools, voices, student offers |
| [5. Build or reuse](docs/05-build-vs-buy.md) | Python against n8n and others, existing projects, your HP |
| [6. Budget](docs/06-budget.md) | Three setups at four and eight episodes a month |
| [7. Publishing](docs/07-publishing.md) | Labels, permissions, failures, and going hands-off |
| [8. First week](docs/08-first-week.md) | Day by day, with commands |
| [9. Setup checklist](docs/09-setup-checklist.md) | Accounts, keys, recordings and deadlines |
| [Sources](docs/sources.md) | Where each fact comes from, and where sources disagree |

## Commands

```bash
source pipeline/.venv/bin/activate

katha check ep001                        # are the quotes, labels and story facts right?
katha render ep001 --placeholders        # make the film with stand-in pictures
katha scenes                             # the 12 best scenes, ranked
katha book find karna radha              # search the epic
katha spend                              # every credit used
katha status                             # episodes, uploads, and anything that failed
katha publish ep001 --platform youtube   # show what would be uploaded, send nothing
```

An empty file called `PAUSE` in this folder stops all spending and uploading.

## Folders

```
docs/                 the nine chapters above, and the sources
research/             the evidence: notes by topic, the scene bank, the epic itself
config/               settings: characters, look, voices, prices, limits, publishing
assets/library/       reusable art, music, sounds and fonts
episodes/ep001/       one episode: script, shots, pictures, audio, finished films
pipeline/             the program, its tests and its tools
state/                the record of what was spent and uploaded. Back this up
```
