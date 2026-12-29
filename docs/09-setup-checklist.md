# 9. Setup checklist

Everything the project needs from you, in order. Nothing here is needed to watch the test film.

**Keys go in the `.env` file and nowhere else.** Never paste one into a chat. To start: `cp .env.example .env && chmod 600 .env`

## Dates

| By | What | Why |
|---|---|---|
| December 31 | [Google AI Pro for students](https://gemini.google/students/), if you are a US college student aged 18+ | Free for a year. Set a reminder to cancel, because it renews at $19.99 a month |
| January 3 | Approve the characters | Higgsfield's sale prices end |
| January 12 | [ElevenLabs Starter](https://elevenlabs.io/pricing) | $1 for the first month, then $6 |

## 1. Decisions

- [ ] The four [character designs](../assets/library/characters/all-four.jpg)
- [ ] Which [Krishna](../assets/library/characters/krishna/options.jpg): A, B or C
- [ ] The Hindi line, which is my draft and needs a fluent reader: "पर अगर वह रथ से उतरता ही नहीं, तो?"
- [ ] The names of your YouTube channel and Facebook Page

## 2. Voice

**Recordings**, in a quiet room, with no music or effects added:

- [ ] One to two minutes of you telling any story, in the style you want for the show. Keep one mood throughout, because the copy learns your delivery as well as your voice.
- [ ] You reading the pilot, one file per line, saved as `episodes/ep001/audio/in-me/l01.wav` to `l08.wav`. The words are in [script.yaml](../episodes/ep001/script.yaml). This is for comparison only.

**ElevenLabs:**

- [ ] Subscribe to Starter. Leave Auto Top Up **off**.
- [ ] **Voices**, the plus icon, **Instant Voice Clone**. Upload the first recording and save it.
- [ ] **My Voices**, the three dots, **Copy voice ID**. Put it in `.env` as `ELEVENLABS_VOICE_MINE`.
- [ ] [Create an API key](https://elevenlabs.io/app/developers/api-keys) limited to Text to Speech, with a limit of 10,000 credits. Put it in `.env` as `ELEVENLABS_API_KEY`.
- [ ] Find three narrators you like in the Voice Library, and hear each read one line:
  `katha voicetest ep001 --audition ID1 ID2 ID3`
- [ ] Put the best one in `.env` as `ELEVENLABS_VOICE_STOCK`.

**Higgsfield copy of your voice:** Claude can make this with NSS credits. It means uploading your recording to Higgsfield, so Claude will ask you first.

## 3. YouTube

Use the Google account that owns the channel for every step.

- [ ] Create the channel.
- [ ] Create a project in [Google Cloud](https://console.cloud.google.com/).
- [ ] Turn on **YouTube Data API v3** in the [API Library](https://console.cloud.google.com/apis/library).
- [ ] Set the app up as **Personal** on [this page](https://console.cloud.google.com/auth/overview/personal). Personal apps need no review, and their sign-in [does not expire every seven days](https://support.google.com/cloud/answer/15549945).
- [ ] On the [Clients page](https://console.developers.google.com/auth/clients), create a client for a desktop app. Copy its ID and secret into `.env` straight away, because the secret is [shown only once](https://support.google.com/cloud/answer/15549257).
- [ ] Run `katha login youtube` and allow both permissions.

**If sign-in is refused:** Google does not say whether a Personal app may upload to YouTube, so this could happen. In that case make a second project, choose **External**, and press **Publish app**. You will see a warning about an unverified app, which is expected for your own script.

## 4. Facebook

Meta's setup pages would not open for me, so a few names below may differ on your screen.

- [ ] Create the Page.
- [ ] On [developers.facebook.com](https://developers.facebook.com/apps), create an app with the use case **Manage everything on your Page**.
- [ ] Add two permissions to it: `pages_manage_posts` and `pages_read_engagement`.
- [ ] Copy the App ID and App Secret from the app's basic settings into `.env`.
- [ ] In the [Graph API Explorer](https://developers.facebook.com/tools/explorer/), choose your app, tick those two permissions plus `pages_show_list`, and generate a user token.
- [ ] Run `katha login facebook` and paste the token. It is exchanged for a Page token that [does not expire](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived/).

## 5. The HP

- [ ] Copy [machine_check.py](../pipeline/tools/machine_check.py) to it and run `python3 machine_check.py`.
- [ ] Tell Claude what it prints, and whether the HP runs Windows or Linux.

## Already installed on this laptop

| What | Where | Size |
|---|---|---|
| Python 3.12 and packages | Inside the project | 751 MB |
| Free voice, word timing and depth models | Inside the project | 351 MB |
| ffmpeg and uv | Were already on the system | |

Nothing was installed outside the project folder. uv also keeps copies of what it downloads in its own cache, as it does for all your projects.
