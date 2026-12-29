# Free tests, with real results

Run on 28 December 2026 on an Acer Nitro AN515-46: Ryzen 7 6800H, 14.8 GB of memory, Linux. The graphics card was not used. **The HP has not been tested.**

## Making the film

| Test | Result |
|---|---|
| Whole 71-second pilot with stand-in pictures, nothing saved from before, 4 shots at a time | 127 seconds |
| The same with 1 shot at a time, as the HP should run it | 138 seconds. The largest process used 1.4 GB of memory |
| Narration with Kokoro | 62.6 seconds of speech in 19.8 seconds, using at most 992 MB of memory |
| Measuring depth in a picture | 1.8 seconds each |
| Hearing the words back with faster-whisper | 98% of words found. Captions typically 0.01 seconds off, and 0.26 seconds at worst for 95 in 100 |

The finished film passed all six automatic checks: 1080 x 1920 at 24 frames a second, 71.3 seconds, loudness of -14.1 LUFS, no black gaps, 22 shots labelled with 2 of them fiction, and captions in sync.

## Uploading, against pretend platforms

I wrote a small stand-in for YouTube and Facebook that can cut the line, lose replies and end a sign-in. Then I ran the real `katha work` command against it.

| What I did | What happened |
|---|---|
| No internet | Both uploads waited. The episode stayed approved |
| Sign-in ended | Back to draft, with the command to fix it |
| Line cut after 9 MB of 25 MB | The next run sent the rest. The copy was identical to the original |
| Ran it a third time | Nothing was sent. One video and one Reel in total |
| Added a `PAUSE` file | Nothing was done |

## Setting up from nothing

I copied the project to an empty folder and followed the commands in [chapter 8](../../docs/08-first-week.md). It installed, passed all its tests, and rendered the film.

## Not tested

- Any real account: YouTube, Facebook, ElevenLabs.
- The HP, and Windows.
- The timer. Its two files pass Linux's own checker, but I did not install it.
- AI video on this laptop.
