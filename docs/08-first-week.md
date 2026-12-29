# 8. First-week plan

The first prototype is already built: one command turns a script and a shot list into a labelled, captioned, narrated vertical film. This week turns it into a real channel.

**Two dates matter.** Higgsfield's current credit prices end January 3, so make the pilot's art before then. ElevenLabs' $1 first month ends January 12.

| Day | You | Claude or the code | Done when |
|---|---|---|---|
| 1 | Approve the four characters. Subscribe to ElevenLabs and record your voice | Paints the pilot's 20 pictures and 5 clips | Every shot matches its character sheet |
| 2 | Listen to the voice test and pick a winner | Renders the pilot with it | You would show it to a friend |
| 3 | Set up YouTube | One private upload | It plays, the AI label shows, and a second run uploads nothing |
| 4 | Set up the Facebook Page | One draft Reel | The same, and you know whether App Review is needed |
| 5 | Approve the script of episode 2 | Makes it with the same art | You know what an episode really costs |
| 6 | Move the uploader to the HP | Practise four failures | Each one ends with a clear reason and no duplicate |
| 7 | Choose a budget | New price quotes, new forecast | The next month is planned |

[Chapter 9](09-setup-checklist.md) has the account steps for days 1, 3 and 4.

All commands below run from the project folder, after this:

```bash
source pipeline/.venv/bin/activate
```

## Day 1: characters and voice

Look at [all four characters](../assets/library/characters/all-four.jpg) and [the three Krishna options](../assets/library/characters/krishna/options.jpg), then tell Claude yes, or what to change.

## Day 2: the voice test

```bash
katha voicetest ep001             # makes A.mp3, B.mp3 and C.mp3, shuffled
                                  # without the Higgsfield copy: add --voices mine stock
katha voicetest ep001 --reveal    # only after you have scored them
katha render ep001 --voice mine   # or whichever voice won
```

## Day 3: YouTube, privately

```bash
katha login youtube
katha approve ep001 --edits 0
katha publish ep001 --platform youtube          # prints it, sends nothing
katha publish ep001 --platform youtube --live   # a real upload, private
katha publish ep001 --platform youtube --live   # again: must not upload twice
```

`--live` also needs `KATHA_ALLOW_LIVE=yes, publish` in `.env`. Take it out again afterwards if you like.

## Day 4: Facebook, as a draft

The same commands, with `facebook` in place of `youtube`. Then open the Page while logged out and check that nothing is showing.

## Day 5: episode 2

"What if Karna switched sides?" needs no new characters. Ask Claude to write it from the [scene bank](../research/scenes.yaml), then compare `katha spend` with the [budget](06-budget.md).

## Day 6: the HP

**If it runs Linux:**

```bash
sudo apt install ffmpeg
curl -LsSf https://astral.sh/uv/install.sh | sh
# copy the project folder over, without pipeline/.venv and .python, then inside it:
cd pipeline
UV_PYTHON_INSTALL_DIR="$PWD/../.python" uv sync --python 3.12
.venv/bin/katha check ep001
.venv/bin/katha render ep001 --placeholders --workers 1
```

Start the daily timer, which looks for approved episodes at six every evening:

```bash
mkdir -p ~/.config/systemd/user
cp deploy/katha.service deploy/katha.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now katha.timer
loginctl enable-linger            # keeps it running when you are logged out
systemctl --user list-timers      # shows the next run
```

The timer expects the project in `~/Desktop/SideProjects/Automation`. If it lives elsewhere, change the two paths in `katha.service`. Copy the `state` folder too, because it holds the record of what was already uploaded. **Run the timer on one laptop only.**

**If it runs Windows:** install Ubuntu through [WSL](https://learn.microsoft.com/en-us/windows/wsl/install) and follow the same steps inside it. I have not tested this.

**Practise these four failures:**

| Do this | You should see |
|---|---|
| Turn off Wi-Fi, then run `katha work` | "the next run will try again", and the episode is still approved |
| Change one letter of the YouTube refresh token in `.env` | "Back to draft", with advice to sign in again. Fix the letter, then `katha retry ep001` |
| Close the laptop in the middle of an upload | The next run continues it |
| Create an empty file called `PAUSE` | "nothing done" |

## Day 7: choose a budget

Ask Claude for new Higgsfield quotes, put them in [prices.yaml](../config/prices.yaml), change the tries in [budget.py](../pipeline/tools/budget.py) to what episodes 1 and 2 really needed, and run it again.

## After the first week

1. The wide layout for six-minute episodes.
2. Writing and painting without a person present, through Higgsfield's command-line tool.
3. The Hindi dub.
4. Automatic thumbnails.
