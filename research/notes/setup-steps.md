# Setup steps, as the official pages describe them

Raw notes, gathered 28 Dec 2026. Used for [the setup checklist](../../docs/09-setup-checklist.md).

## Google sign-in for YouTube

- Google has three kinds of audience for an app: "External", "Internal" and "Personal". ([Manage App Audience](https://support.google.com/cloud/answer/15549945))
- **Personal** limits sign-in "exclusively to the single Google Account that created the application". It is started from [its own page](https://console.cloud.google.com/auth/overview/personal) and cannot be changed to another kind later. (same page)
- Personal apps "are not subject to the OAuth user cap or 7-day test user token expiration" and "do not require OAuth app verification". (same page)
- They also do not show the warning screen for unverified apps. ([Unverified apps](https://support.google.com/cloud/answer/7454865))
- In "Testing", sign-ins "will expire seven days from the time of consent". (Manage App Audience)
- **Not stated anywhere I read:** whether a Personal app may use YouTube's upload permission, or upload to a Brand Account channel. The first sign-in will show it.
- A client's secret is shown in full "only once, at the time of its creation". ([Manage OAuth Clients](https://support.google.com/cloud/answer/15549257))
- Turn on the YouTube Data API in the [API Library](https://console.cloud.google.com/apis/library). ([Getting started](https://developers.google.com/youtube/v3/getting-started))

## ElevenLabs

- Voice: **Voices**, the plus icon, **Instant Voice Clone**, upload or record, confirm consent, **Save voice**. ([guide](https://elevenlabs.io/docs/product-guides/voices/voice-cloning/instant-voice-cloning))
- One to two minutes is recommended, and more than three is advised against. MP3 at 192 kbps is recommended. (same page)
- Voice ID: **My Voices**, the three dots, **Copy voice ID**. ([guide](https://elevenlabs.io/docs/product-guides/voices/voice-library))
- API key: [elevenlabs.io/app/developers/api-keys](https://elevenlabs.io/app/developers/api-keys). A key can have a scope restriction and a credit quota. ([authentication](https://elevenlabs.io/docs/api-reference/authentication))
- The exact labels of those two settings are not given.

## Meta

- Meta's own setup pages could not be opened on 28 Dec 2026, so these points come from search results that quote them.
- The use case is called "Manage everything on your Page". It adds `business_management`, `pages_show_list` and `public_profile` by itself. ([Pages use case](https://developers.facebook.com/documentation/development/create-an-app/pages-use-case))
- `pages_manage_posts` and `pages_read_engagement` are optional there, so they must be added by hand. (same page)
- Access tokens come from the Graph API Explorer. ([Create an app for the Pages API](https://developers.facebook.com/documentation/pages-api/create-an-app))
