# YouTube: uploading by code

Raw notes, gathered 28 Dec 2026. Quotes come from the linked pages. If these disagree with the [docs](../../docs/), the docs are newer.

**1. Quota and default allocation**
- videos.insert costs 1 unit per call: "Each call costs 1 quota." (https://developers.google.com/youtube/v3/determine_quota_cost)
- It has its own bucket: "The `search.list` and `videos.insert` methods have their own quota buckets." Default is 100 per day. (https://developers.google.com/youtube/v3/determine_quota_cost)
- Same figures on the insert page: a "dedicated Video Uploads quota bucket (`1` unit per call, with default limits of `100` uploads per day and `100` per minute per project)." (https://developers.google.com/youtube/v3/docs/videos/insert)
- All other methods share 10,000 units per day: "10,000 units per day combined for all other endpoints." (https://developers.google.com/youtube/data/guides/quota_and_compliance_audits)
- Reset: "Daily quotas reset at midnight Pacific Time (PT)." (https://developers.google.com/youtube/v3/determine_quota_cost)
- Change history: on December 4, 2025 the upload cost went "from approximately 1600 units to approximately 100 units." (https://developers.google.com/youtube/data/revision_history)
- On June 1, 2026, videos.insert and search.list were split into their own buckets, and other methods stayed in the existing one. (https://developers.google.com/youtube/data/revision_history)
- Extra quota: the audit page says you "must first complete an audit" to request quota above the default. The June 1, 2026 entry points to the Quota Extension Form. (https://developers.google.com/youtube/data/guides/quota_and_compliance_audits, https://developers.google.com/youtube/data/revision_history)

**2. Private lock on unverified projects**
- The lock is gone. Current wording: uploads from unverified projects "aren't restricted to private viewing mode." (https://developers.google.com/youtube/data/guides/quota_and_compliance_audits)
- The November 2, 2026 entry says these videos "are no longer restricted to private viewing mode" and reverses the July 28, 2020 policy. (https://developers.google.com/youtube/data/revision_history)
- The 2020 policy applied to projects created after 28 July 2020 and said "To lift this restriction, each project must undergo an audit." That is historical now. (https://developers.google.com/youtube/data/revision_history)
- The audit is now described only as the route to more quota, not to lift a privacy lock. (https://developers.google.com/youtube/data/guides/quota_and_compliance_audits)
- Whether a video locked under the 2020 policy can be made public by hand: the pages I read do not say.
- Default privacy: "omitted `status.privacyStatus` defaults to `public`." (https://developers.google.com/youtube/v3/docs/videos/insert). The November 2, 2026 entry adds that "Certain uploads might default to `private` based on creator account settings." (https://developers.google.com/youtube/data/revision_history)

**3. status fields**
- **privacyStatus**: values `public`, `unlisted`, `private`. Defaults to `public` on insert. (https://developers.google.com/youtube/data/reference/rest/v3/videos)
- **publishAt**: ISO 8601 scheduled publish time. "It can be set only if the video's privacy status is `private` and the video has never been published." Scheduling a past time "publishes the video immediately." (https://developers.google.com/youtube/data/reference/rest/v3/videos)
- publishAt on insert: the explicit rule "you must also set `status.privacyStatus` to `private`" is stated for videos.update. The field text does not explicitly confirm insert support, so test it. (https://developers.google.com/youtube/data/reference/rest/v3/videos)
- **selfDeclaredMadeForKids**: in videos.insert or videos.update, "allows the channel owner to designate the video as child-directed." No default is stated. (https://developers.google.com/youtube/data/reference/rest/v3/videos)
- **containsSyntheticMedia**: "allows the channel owner to disclose that a video contains realistic Altered or Synthetic (A/S) content." Settable on insert and update. Not returned by videos.list. (https://developers.google.com/youtube/data/reference/rest/v3/videos)
- containsSyntheticMedia was added October 30, 2024. No 2025 or 2026 AI-disclosure change appears. (https://developers.google.com/youtube/data/revision_history)
- Other status fields: uploadStatus, failureReason, rejectionReason (output only); license (`youtube` or `creativeCommon`); embeddable and publicStatsViewable (default true on upload); madeForKids (output only). (https://developers.google.com/youtube/data/reference/rest/v3/videos)
- paidProductPlacementDetails.hasPaidProductPlacement no longer defaults to false. Set it explicitly on insert, or the video is not declared free of paid placement. (https://developers.google.com/youtube/data/revision_history, November 16, 2026 entry)

**videos.insert (other constraints)**
- Requires a media upload. Metadata-only requests "fail with `400 badRequest`." (https://developers.google.com/youtube/v3/docs/videos/insert)
- Max file size 256 GiB. Accepted MIME types: `video/*` and `application/octet-stream`. (https://developers.google.com/youtube/v3/docs/videos/insert)
- notifySubscribers defaults to true. (https://developers.google.com/youtube/v3/docs/videos/insert)
- brandPartner part is accepted on insert, from July 7, 2026. (https://developers.google.com/youtube/data/revision_history)
- Shorts-specific upload rules: none found on these pages.

**4. thumbnails.set**
- Quota: 50 units. (https://developers.google.com/youtube/v3/determine_quota_cost)
- Max size 50 MiB. "2 MiB for `Movies` category videos; minimum 4 bytes." Larger than 50 MiB returns 413 `uploadTooLarge`. (https://developers.google.com/youtube/v3/docs/thumbnails/set)
- The 50 MiB limit came from a September 14, 2026 change, up from 2 MB. (https://developers.google.com/youtube/data/revision_history)
- Accepted MIME types: `image/jpeg`, `image/png`, `application/octet-stream`. Body must be raw binary, not JSON. (https://developers.google.com/youtube/v3/docs/thumbnails/set)
- Account requirement: none stated beyond OAuth scopes (youtube, youtubepartner, youtube.force-ssl, or youtube.upload). (https://developers.google.com/youtube/v3/docs/thumbnails/set)
- Shorts: "call this method only after the video finishes processing (when `processingDetails.processingStatus` is `succeeded`)." (https://developers.google.com/youtube/v3/docs/thumbnails/set)
- Shorts custom thumbnails were added November 3, 2026, along with a `shortsAspectRatio` property. (https://developers.google.com/youtube/data/revision_history)
- Rate limit: an `uploadRateLimitExceeded` error applies when a channel uploads too many thumbnails in 24 hours (June 28, 2023 entry). (https://developers.google.com/youtube/data/revision_history)

**5. captions.insert**
- Quota: 400 units per call. (https://developers.google.com/youtube/v3/determine_quota_cost)
- Arithmetic: 400 units from the 10,000 pool is about 25 caption inserts per day, if the shared pool is used. (inference)
- The `sync` parameter was deprecated and stopped April 12, 2024, so timing information is required. (https://developers.google.com/youtube/data/revision_history)
- Track name max 150 characters. (https://developers.google.com/youtube/data/revision_history)

**6. Refresh tokens**
- 7-day rule: "a publishing status of "Testing" is issued a refresh token expiring in 7 days," unless the only scopes are name, email, and profile. (https://developers.google.com/identity/protocols/oauth2)
- YouTube upload scopes are not profile-only, so the exception should not apply. (inference, from the scopes on the videos.insert page)
- Other expiry or invalidation causes listed:
  - The user revoked app access.
  - The token "has not been used for six months."
  - Password changed while the token has Gmail scopes.
  - The account exceeded its maximum number of live refresh tokens.
  - Time-based access granted by the user expired.
  - An admin restricted the services (error `admin_policy_enforced`).
  - GCP session control policy (`invalid_grant`).
  (https://developers.google.com/identity/protocols/oauth2)
- Limit of 100 refresh tokens per account per client ID. Creating a new one "automatically invalidates the oldest refresh token without warning." (https://developers.google.com/identity/protocols/oauth2)

**7. 2025 and 2026 revisions (verbatim text)**
- Relevant to uploading or quota:
  - Dec 4, 2025: upload cost changed to about 100 units.
  - June 1, 2026: granular buckets for videos.insert and search.list.
  - July 7, 2026: brandPartner part on videos.insert.
  - Sept 14, 2026: thumbnail max raised to 50 MB.
  - Oct 15, 2026: selfDeclaredMadeForKids is only updated if specified in the request.
  - Nov 2, 2026: private lock on unverified projects reversed.
  - Nov 3, 2026: thumbnails.set supports Shorts thumbnails.
  - Nov 16, 2026: hasPaidProductPlacement no longer defaults to false.
- Metrics only (not upload behavior): March 26, 2025 (Shorts view counting from March 31, 2025), August 27, 2026 (view counting from first frame), November 16, 2026 (co-views in public counts).
- No 2025 or 2026 entry changes AI disclosure. The last A/S entry is October 30, 2024.

URLs read:
- https://developers.google.com/youtube/v3/docs/videos/insert
- https://developers.google.com/youtube/data/guides/quota_and_compliance_audits
- https://developers.google.com/youtube/v3/determine_quota_cost
- https://developers.google.com/youtube/data/revision_history (verbatim text through about July 2020; 2025–2026 fully covered)
- https://developers.google.com/youtube/data/reference/rest/v3/videos (status section verbatim)
- https://developers.google.com/youtube/v3/docs/thumbnails/set
- https://developers.google.com/identity/protocols/oauth2

## Thumbnails on Shorts

The official YouTube Data API reference supports custom thumbnails for Shorts through `thumbnails.set`, with a few caveats.

- **Shorts are supported:** The method's documentation says it uploads a custom thumbnail and applies it to a video, including YouTube Shorts.
- **Timing matters:** For Shorts, the docs advise waiting until processing finishes. Call this method only after the video has finished processing (when processingDetails.processingStatus is succeeded). If called before video processing is complete, the custom thumbnail might not be applied to the Short.
- **Shorts image format:** Shorts thumbnails are cropped rather than letterboxed. Custom thumbnail images are center-cropped to a 9:16 portrait aspect ratio, up to 2160px wide and 3840px tall. The resource exposes that version as the Shorts aspect ratio (9:16) version of the thumbnail image, available for YouTube Shorts that have a custom thumbnail set.
- **File size conflict:** The current English reference lists a maximum file size of 50MB. An older Chinese-language page, last updated in April 2024, lists maximum file size: 2MB. I couldn't confirm which applies now, so check the live English page before relying on either number.
- **Quota and rate limits:** A call has a quota cost of approximately 50 units. Uploads can also be throttled. One error case is that the channel has uploaded too many thumbnails recently.
- **Authorization:** The method requires the youtubepartner scope in the docs I saw, and a 403 error is returned when the authenticated user doesn't have permissions to upload and set custom video thumbnails.

I didn't find anything specific to 2026, so the most recent changes may not be reflected in these results.

Pages found:

- [developers.google.com](https://developers.google.com/youtube/data/reference/rest/v3/thumbnails/set?hl=en)
- [developers.google.com](https://developers.google.com/youtube/data/reference/rest/v3/thumbnails/set)
- [developers.google.com](https://developers.google.com/youtube/v3/docs/thumbnails/set?hl=tr)
- [developers.google.com](https://developers.google.com/youtube/v3/docs/thumbnails/set?hl=de)
- [developers.google.com](https://developers.google.com/youtube/data/reference/rest/v3/thumbnails?hl=en)
- [developers.google.com](https://developers.google.com/youtube/v3/docs/thumbnails/set?authuser=6)
- [developers.google.cn](https://developers.google.cn/youtube/v3/docs/thumbnails/set?authuser=1)
- [developers.google.cn](https://developers.google.cn/youtube/v3/docs/thumbnails/set)
- [developers.google.cn](https://developers.google.cn/youtube/v3/docs/thumbnails/set?authuser=2)
- [developers.google.cn](https://developers.google.cn/youtube/v3/docs/thumbnails/set?hl=en)
- [developers.google.com](https://developers.google.com/youtube/data/reference/rest/v3/thumbnails/set?hl=ja)
- [developers.google.com](https://developers.google.com/youtube/v3/docs/thumbnails/set?hl=ja)
