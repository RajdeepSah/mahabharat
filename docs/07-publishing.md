# 7. Publishing to YouTube and Facebook

Rules were checked on 28 December 2026. Raw notes: [YouTube uploads](../research/notes/youtube-api.md), [YouTube policy](../research/notes/youtube-policy.md), [Facebook](../research/notes/facebook-api.md).

## Where it stands

The uploader is written for both platforms and passes its tests against a pretend YouTube and a pretend Facebook on this laptop. **It has never touched a real account.** The first real upload is yours to start, and it will be private.

## What gets sent

| | YouTube | Facebook Reel |
|---|---|---|
| First state | Private | Draft |
| AI label | `containsSyntheticMedia: true` | `is_ai_generated: true` |
| Made for kids | No. YouTube counts ["animated content that appeals to everyone"](https://support.google.com/youtube/answer/9528076?hl=en) as general audience | Not asked |
| Paid promotion | No. This must be [stated since November 16](https://developers.google.com/youtube/data/revision_history) | Not asked |
| Description | Book sections used, what we changed, and which lines are our fiction | The same |
| Length | A vertical video [up to 3 minutes](https://support.google.com/youtube/answer/15424877?hl=en) becomes a Short | [3 to 90 seconds](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) |
| Limit | [100 uploads a day](https://developers.google.com/youtube/v3/determine_quota_cost) | [30 a day](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) |

To see it all without sending anything: `katha publish ep001 --platform youtube`

## Do we have to say it is AI?

- **YouTube** requires a label on AI scenes that look real, and [exempts clearly unrealistic or animated ones](https://support.google.com/youtube/answer/14328491?hl=en). Ours are painted but lifelike, so I label every video. YouTube says a label alone "won't limit a video's audience or impact its eligibility to earn money".
- **An AI copy of your own voice** needs no label on YouTube.
- **Facebook** also exempts animation. It removes unlabelled realistic AI video from [recommendations](https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/), so labelling is the safer mistake.

## From local files to hands-off

| Stage | What happens | Move on when |
|---|---|---|
| 1. Local | Films are made and checked here. Nothing leaves the laptop | You like the pilot |
| 2. Dry run | The exact upload is printed, not sent | It looks right to you |
| 3. Private test | One real upload to each platform, private or draft | It plays, the labels show, and running it again uploads nothing |
| 4. Approve each | You approve each episode. The timer uploads it privately, and you press Publish | 10 approvals in a row with no edits |
| 5. Hands-off | Each episode sits private for 24 hours, then goes public by itself | |

You are at stage 1. `katha status` shows your streak, and one edited episode sets it back to zero.

**One thing to know about stage 5.** Its switch is `unattended: true` in [publish.yaml](../config/publish.yaml). Once it is on, episodes you approve yourself also go public after 24 hours, so leave it off until you mean it.

## Three locks before anything is sent

1. The platform is set to `live` in [publish.yaml](../config/publish.yaml), or you add `--live` to the command.
2. `.env` contains `KATHA_ALLOW_LIVE=yes, publish`.
3. You approved this exact file. If one byte changes, the approval no longer counts.

A file named `PAUSE` in the project folder stops everything, whatever the locks say.

## When something goes wrong

| Problem | What the code does | What you do |
|---|---|---|
| Internet drops mid-upload | Continues from the last byte received, on the next run | Nothing |
| Laptop dies mid-upload | Waits 15 minutes, then asks the platform what it already has | Nothing |
| Upload finished, but the reply was lost | YouTube: finds the video on your channel by a code in its description. Facebook: looks up the saved video number | Nothing |
| Platform is down | Tries on three separate runs, then returns the episode to draft | `katha retry ep001` later |
| Login expired | Returns the episode to draft and says which login | `katha login youtube`, then `katha retry ep001` |
| The film failed a check | Stays a draft with the reason | Fix it and render again |
| Same episode run twice | Sees the record and does nothing | Nothing |
| The film changed after approval | Refuses | Approve the new file |

`katha status` shows the reason for anything that stopped.

## Money can't run away

- A job is checked against the price list, the episode limit and the month limit **before** it starts.
- An unknown or expired price means no job. All Higgsfield prices on file expire on January 3.
- The same shot gets three tries at most.
- If a job fails and we cannot tell whether we were charged, it is counted as charged.
- Uploading is free on both platforms.
- On your side, leave **Auto Top Up** off in ElevenLabs, and give its key a 10,000-character limit.

## What only a real test can answer

| Question | Why it is open | How we find out |
|---|---|---|
| Does your own Facebook Page need Meta's App Review? | [One page](https://developers.facebook.com/docs/graph-api/overview/access-levels/) says an app used only by its own team does not. [Another](https://developers.facebook.com/docs/video-api/overview/) says every permission does | Upload one draft Reel |
| Can the public see posts from an app still in development? | [Meta says](https://developers.facebook.com/documentation/development/build-and-test/app-modes) test posts are visible only to the app's team | Publish one, then look while logged out |
| Can a YouTube upload be scheduled in the same step? | The page describes it for edits, not clearly for uploads | One private upload with a time set |
| Do long Facebook videos have an AI label in the API? | None is documented | Until we know, the description says it |

## Not built yet

- Thumbnails are made, but you add them by hand. YouTube has [accepted them for Shorts through its API](https://developers.google.com/youtube/data/revision_history) since November 3.
- Six-minute videos on Facebook use a different upload route from Reels.

## Staying on the right side of YouTube's rules

YouTube will not pay for ["AI-generated content made with generic or unoriginal templates"](https://support.google.com/youtube/answer/1311392?hl=en). It does allow a series with the same characters when "each video has a distinct storyline". For this show that means:

- your own voice or a fixed narrator, and a real opinion in each "what if?"
- no two episodes with the same shape and ending
- never publishing just to fill a schedule
