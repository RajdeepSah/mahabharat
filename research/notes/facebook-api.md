# Facebook: publishing by code

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

**Fetch status:** All 8 URLs were read. Page 8 timed out once and succeeded on one retry. Page 6 was truncated, so its four permission entries come from a model-extracted summary, not verbatim text. Pages 1 to 7 have no "last updated" date. Page 8 says "UPDATED DEC 2, 2026." Page 4 is the only other dated item: it cites a Feb 1, 2023 blog post, and page 7 shows "Latest Graph API Version: v27.0."

**1. Reels publishing flow**
- Start: `POST /{page-id}/video_reels` on graph.facebook.com with `upload_phase=start`. Returns `video_id` and `upload_url`. (https://developers.facebook.com/documentation/video-api/guides/reels-publishing)
- Upload: send the file to `rupload.facebook.com/video-upload/{video-id}` with `Authorization: OAuth {token}`, `offset`, and `file_size`. Hosted files work via `file_url`, but fbcdn URLs are rejected. (same URL)
- Status: `GET /{video-id}?fields=status`. `video_status` values include `processing`, `ready`, `upload_complete`, `expired`, `upload_failed`, `error`. `publishing_phase.publish_status` values are `draft`, `scheduled`, `published`, `error`. (same URL)
- Publish: `POST /{page-id}/video_reels` with `video_id`, `upload_phase`, and `video_state` (enum "DRAFT, SCHEDULED, PUBLISHED", listed as required). (same URL)
- `scheduled_publish_time`: "must be greater than 10 minutes from the current time and within 29 days," and `video_state` must be `SCHEDULED`. (same URL)
- Doc inconsistency: the parameter table lists `upload_phase` as enum `{start,finish}`, but also says "To publish this should be `complete`." (same URL)
- Rate limit: "Reels API is limited to 30 API-published posts within a 24-hour moving period," enforced on `POST /{page_id}/video_reels`. (same URL)
- Permissions: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, from a user who can perform `CREATE_CONTENT`. (same URL)
- Privacy: "Publishing to a Page has implicit public scope, and only the 'Public' option should be available." (same URL)

**2. Reel limits**
- Duration: "3 to 90 seconds." The maximum is 90 seconds, not longer. A Reel published as a story "can not exceed 60 seconds." (https://developers.facebook.com/documentation/video-api/guides/reels-publishing)
- Resolution: minimum 540 x 960; recommended 1080 x 1920. (same URL)
- Aspect ratio: table says "9 x 16." Error 1363040 says ratios must be "between 16x9 and 9x16," which is ambiguous. (same URL)
- Frame rate: 24 to 60 fps. (same URL)
- Other specs: .mp4 recommended; H.264/H.265 (VP9, AV1 also supported); AAC, 48kHz, 128kbps+. (same URL)
- 24-hour limit: 30 API-published posts per 24-hour moving period. (same URL)

**3. Posting a 6-minute 16:9 video to a Page**
- A 6-minute 16:9 video does not meet the Reels spec (3 to 90 seconds, 9x16). It needs the regular video endpoint. (https://developers.facebook.com/docs/video-api/guides/publishing/ and the Reels page above)
- Publish: `POST /<PAGE_ID>/videos` with `access_token`, `title`, `description`, and `fbuploader_video_file_chunk=<UPLOADED_FILE_HANDLE>`. (publishing guide, same URL)
- Upload (Resumable Upload API, same URL):
  - `POST /<APP_ID>/uploads` with `file_name`, `file_length`, and `file_type` (`video/mp4`), using a user token. Returns `upload:<UPLOAD_SESSION_ID>`.
  - `POST /upload:<UPLOAD_SESSION_ID>` with `file_offset: 0` and an `Authorization: OAuth` header. Returns handle `h`.
- Host: the publish example uses graph-video.facebook.com, but the overview says "The `graph-video.facebook.com` host for video uploads has been deprecated." Use graph.facebook.com. (https://developers.facebook.com/docs/video-api/overview/)
- Permissions: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`. (publishing guide, same URL)
- The pages I read give no length limit for regular videos. I cannot state one.

**4. App Review, Business Verification, access levels, Development mode**
- Standard Access: "Permissions with Standard Access can only be requested from app users who have a role on the requesting app." (https://developers.facebook.com/docs/graph-api/overview/access-levels/)
- "All Business, Consumer, and Gaming apps are automatically approved for Standard Access for all permissions and features." (same URL)
- "If your app will only be used by people who have a role on it, the permissions and features your app requires will only need Standard Access." (same URL)
- Advanced Access: "Business Verification is required to get Advanced Access. In some cases additional App Review ... might be required." (same URL)
- The permissions page says Business Verification "is required for all apps making requests for Advanced Access." (https://developers.facebook.com/docs/permissions)
- Conflict: the Video API overview says "All permissions require App Review." (https://developers.facebook.com/docs/video-api/overview/)
- My reading, not stated in the docs: for your own app used only by you as a role user, Standard Access appears to suffice, so App Review and Business Verification may not be needed. Confirm in the App Dashboard.
- Development mode: "Any data generated while an app is in Development mode, such as test posts, can only be seen by role users." Such data becomes visible to non-role users once the app is switched to Live. (https://developers.facebook.com/documentation/development/build-and-test/app-modes)
- The app-modes page does not explicitly say how this applies to a Reel posted to a Page. Test with a logged-out viewer.

**5. Long-lived tokens**
- Short-lived user and Page tokens expire "in hours." (https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived/)
- Long-lived user token: `GET /oauth/access_token?grant_type=fb_exchange_token&client_id=...&client_secret=...&fb_exchange_token=...`. "A long-lived token generally lasts about 60 days." Sample `expires_in` is 5183944 seconds. (same URL)
- "You can not use an expired token to request a long-lived token." Make the call from the server only. (same URL)
- Long-lived Page token: `GET /{app-scoped-user-id}/accounts` with the long-lived user token. The person needs a role on the Page. (same URL)
- Page token expiry: "Long-lived Page access token do not have an expiration date and only expire or are invalidated under certain conditions." The linked conditions page was not fetched. (same URL)

**6. AI disclosure parameter in the API**
- Yes, on the Reels publish call: `is_ai_generated` (boolean). "Set to `true` to disclose that the reel was created or edited using AI. Defaults to `false`." (https://developers.facebook.com/documentation/video-api/guides/reels-publishing)
- The regular video publishing guide (https://developers.facebook.com/docs/video-api/guides/publishing/) and the Video API overview (https://developers.facebook.com/docs/video-api/overview/) do not mention such a parameter. I did not verify it for `/videos`.

**7. Meta AI disclosure rule** (https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/, "UPDATED DEC 2, 2026")
- Must disclose: "We require people to disclose when they post organic content containing a photorealistic image or video, or realistic-sounding audio, that was digitally created or materially edited using AI."
- Exempt: non-photorealistic content, "such as cartoons, digital art, animations, or content with obvious creative effects." Also "Content with only minor AI-assisted edits does not require disclosure."
- Account rule: accounts that regularly feature an AI-generated person must apply the "AI-generated Page" label.
- Penalty: no fine or monetary penalty is stated. Undisclosed content "becomes ineligible for recommendations." Repeat failures "may face additional consequences to their account."
- The page does not say whether the API `is_ai_generated` flag counts as disclosure.

## Safe zones for text

I couldn't reach Meta's own help page directly. The results are mostly third-party guides, and they disagree on some details.

**The 14% / 35% / 6% figures:** Several guides give these margins for Reels: roughly 14% at the top, 35% at the bottom, and 6% on each side. One says keep clear of top 14%, bottom 35%, sides 6% (UI/CTA areas). Another, citing Meta's Reels ad specs, asks you to leave at least 14% of the top, 35% of the bottom and 6% of each side free of text, logos and other key elements.

**Meta's official wording:** One guide says Meta's Business Help Centre states the rule in words: for 9:16 ads in Stories, Reels and Feed, keep the top, bottom and sides free of key elements. It doesn't print pixel or percentage margins. That conflicts with the percentage figures above, so I can't confirm from these results that Meta's page itself publishes 14/35/6.

**Disclaimers:** Several sources say ads with a disclaimer need more room. One notes that Reels ads with disclaimers should keep the bottom 40% clear.

**Conflicting update claim:** One source says that in March 2026, Meta consolidated all four into a single 9:16 safe zone, built around the tightest placement, Reels. The update also reframes the margins as percentages, top 14%, bottom 20 to 35%, and sides 6%. I couldn't verify this against Meta's announcement, and it conflicts with the 35% bottom figure elsewhere.

**Pixel equivalents:** For a 1080 × 1920 canvas, one guide converts the margins to roughly 270 pixels at the top, 672 pixels at the bottom and about 65 pixels on each side.

**Why it matters:** One source explains that on taller screens Meta may zoom the creative to fill the display, which can crop anything outside the safe zone, or show it at 9:16 on a black background.

To confirm the exact numbers, check Meta's Business Help Centre safe-zone article and its Reels ad specifications directly, since the third-party sources don't agree on every detail.

Pages found:

- [thumbnail safe zones 30](https://coda.io/@uglyads/brian-mccreadie/thumbnail-safe-zones-30)
- [social safe zones](https://www.tella.com/docs/help/editing/social-safe-zones)
- [Asset 20 8 2](https://www.lilachbullock.com/instagram-reels-safe-zone/)
- [maketecheasier.com](https://maketecheasier.com/?p=712041)
- [What Is Safe Zone on Instagram?](https://maketecheasier.com/instagram-story-reel-safe-zone)
- [Asset 20 8 2](https://www.lilachbullock.com/?p=174621)
- [Instagram Reel Safe Zone: The Ultimate Guide to Perfect Placement](https://dreamina.capcut.com/ai-video/instagram-reel-safe-zone)
- [safe zone](https://kapwing.com/video-editor/instagram/safe-zone)
- [instagram reels safe zone](https://www.sirency.com/blog/instagram-reels-safe-zone)
- [Strike Social Blog Cover (Updated) - Safe Zone Templates for TikTok, YouTube Shorts, and I](https://strikesocial.com/?p=264470)
- [Instagram Guides & Fixes](https://zeely.ai/blog/master-instagram-safe-zones/)
- [Safe zones](https://confect.io/ad-glossary/safe-zones)
