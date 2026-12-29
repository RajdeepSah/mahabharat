# 3. Workflow

**The rule: AI proposes, code measures, you approve.** AI does the parts that need taste. Code does anything with a right answer, such as timing, money, labels and uploads.

## From book to upload

| # | Step | Who decides | How | State |
|---|---|---|---|---|
| 1 | Split the book into sections | Code | `katha book index` | Built: 1,222 sections |
| 2 | Find strong scenes | AI suggests, code checks the quotes | `katha scenes` | Built: 12 scenes |
| 3 | Pick one | **You** | | |
| 4 | Write the script | AI writes, code checks every source | `script.yaml`, `katha check` | Built |
| 5 | Plan the shots | AI | `shots.yaml`, `katha check` | Built |
| 6 | Design new characters | AI paints, **you approve** | Higgsfield | Done for the pilot |
| 7 | Write the picture prompts | Code joins shot, style and character rules | `katha prompts ep001` | Built |
| 8 | Paint the pictures | AI paints and compares with the sheet, code limits attempts | Higgsfield | Waits for your approval |
| 9 | Make AI clips for chosen shots | AI, within the spending limit | Higgsfield | Waits for your approval |
| 10 | Move the camera on still pictures | Code | `katha render` | Built |
| 11 | Narrate | AI voice, code times every word | `--voice` | Built. ElevenLabs is tested only against a stand-in server |
| 12 | Music and effects | AI or library, code mixes | | A free built-in score works now |
| 13 | Captions | Code | | Built |
| 14 | Edit, label, level the sound | Code | | Built |
| 15 | Check the film | Code runs six checks, AI and you look at one frame per shot | | Built |
| 16 | Thumbnail | Code, from a picture you choose | `katha thumb` | Built. Uploading it is by hand for now |
| 17 | Approve | **You**, until the streak rule below is met | `katha approve` | Built |
| 18 | Upload | Code | `katha publish` | Dry run works. Never used on a real account |

Steps 2, 4, 5, 8 and 9 run inside a Claude Code session today. Running them unattended needs the [Higgsfield command-line tool](https://github.com/higgsfield-ai/cli) and `claude -p`, which come after episode 2.

## The low-cost version

A painting becomes a moving shot on your own computer, for nothing:

1. A free local model works out how far away each part of the picture is.
2. The camera moves, and near things slide faster than far things. It looks like depth, not like a slideshow.
3. Dust, mist, embers and firelight are drawn on top.
4. A second camera move on the same painting gives you another shot. The pilot gets 22 shots out of 20 pictures this way.

**Spend AI video only on shots where the movement is the point:**

| Use AI video for | Use a moving painting for |
|---|---|
| A face that changes while we watch | A face that holds still |
| Animals, running, turning wheels | Landscapes, halls, skies |
| The first three seconds | Objects: a crown, a throne |
| The crack into fiction | Silhouettes and visions |

In the pilot that is 5 shots of 22. If a clip never comes out right, its first picture takes over automatically and the film still renders.

## Making an episode

```bash
cd pipeline && source .venv/bin/activate

katha check ep001                      # sources, labels, continuity, wording
katha prompts ep001                    # exactly what to ask for, and with which sheets
katha render ep001 --placeholders      # judge timing and sound before paying for art
katha render ep001 --voice mine        # the real thing, then six automatic checks
katha thumb ep001 s01.png
katha approve ep001 --edits 0
katha publish ep001 --platform youtube # dry run: shows what would be sent
```

## What the code refuses to do

- Buy anything with an unknown or expired price, a fourth attempt at the same shot, or anything past the monthly limit.
- Render fiction without its tag, or an epic line whose quote is not in the book.
- Accept a prompt that contains a character's name or breaks a "never" rule.
- Upload a film that failed a check, changed after approval, or was already uploaded.
- Do anything at all while a file named `PAUSE` is in the project folder.
