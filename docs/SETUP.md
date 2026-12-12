# Fully unattended, zero-additional-cost setup

## Daily operation

GitHub Actions runs at 12:00 and 19:00 India Standard Time. Each run creates one original cartoon episode, renders six animated scenes, adds narration and original synthesized music, then publishes to YouTube Shorts and Instagram Reels when credentials are configured.

There is no Google Flow step, no daily clip download, no local computer requirement, no paid API and no paid hosting fallback.

## Visual scope

The renderer draws layered world-specific backgrounds (forest, meadow, underwater, winter, beach, space, city and sky), recurring shaded cartoon characters, animated limbs/body bob, floating props and subtitles. It renders movement frame-by-frame rather than only zooming a still image. This is stylized 2.5D motion graphics, not true generative 3D or text-to-video.

## 1. Optional Gemini API key

Local story templates produce videos without any AI key. To improve story variation, optionally add a Gemini Developer API key:

1. Open https://aistudio.google.com/apikey.
2. Create an API key on a model available on the free API tier.
3. Add it as repository Actions secret GEMINI_API_KEY.
4. Default model is gemini-3.8-flash. If it is unavailable to your account, set repository Actions variable GEMINI_MODEL to a currently available free text model.

A Google AI Pro subscription does not automatically supply Gemini Developer API credits. The API free tier has model and rate limits. If the key is missing, model unavailable, request fails or quota is exhausted, the job falls back to local story templates. It never switches to a paid model or provider.

Official pricing: https://ai.google.dev/gemini-api/docs/pricing

## 2. Enable YouTube publishing (one time)

1. In Google Cloud Console, create a project and enable YouTube Data API v3.
2. Configure OAuth consent and create an OAuth client.
3. Authorize your channel with scope https://www.googleapis.com/auth/youtube.upload and obtain an offline refresh token.
4. Add these repository Actions secrets:
   - GOOGLE_CLIENT_ID
   - GOOGLE_CLIENT_SECRET
   - YOUTUBE_REFRESH_TOKEN
5. Set Actions variable YOUTUBE_PRIVACY_STATUS to private for the first test. Change to public only after verifying an upload.

The uploader uses videos.insert with a resumable upload. YouTube currently documents a dedicated default upload quota bucket of 100 uploads per day; two scheduled uploads are within that default, subject to account/project restrictions.

Official guide: https://developers.google.com/youtube/v3/guides/uploading_a_video

## 3. Enable Instagram Reels publishing (one time)

Meta's documented Reel flow creates a media container with a publicly reachable video_url, polls until the container is FINISHED, then calls media_publish. To provide a URL without paying for hosting, this workflow temporarily uploads the MP4 to your own Google Drive, grants anyone:reader access, lets Meta fetch and process the video, then deletes the temporary Drive file after publishing. If Meta processing times out, the Drive file is retained for retry.

1. Use an Instagram Professional (Creator or Business) account.
2. Configure a Meta developer app with Instagram API and Facebook Login.
3. Link the Professional Instagram account to a Facebook Page.
4. Grant the required publishing permissions, typically instagram_basic, instagram_content_publish, pages_show_list and pages_read_engagement; complete App Review/permissions as required.
5. Add Actions secrets:
   - INSTAGRAM_USER_ID
   - INSTAGRAM_ACCESS_TOKEN (a Page access token with content-publishing permission)
6. In Google Cloud Console, enable Google Drive API.
7. Authorize a separate offline refresh token with scope https://www.googleapis.com/auth/drive.file.
8. Add that token as Actions secret DRIVE_REFRESH_TOKEN.
9. Use the same GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET. DRIVE_FOLDER_ID is optional; if absent, temporary files go in Drive root.
10. Set META_GRAPH_API_VERSION to a version supported by your Meta app (default v27.0; verify in Meta Developer Dashboard).

The YouTube and Drive refresh tokens are separate because their OAuth scopes differ.

Official references:
- https://developers.facebook.com/docs/instagram-platform/
- https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api

## 4. Enable automatic posting

Publishing is OFF by default. A second independent switch is required for each platform: ENABLE_YOUTUBE_PUBLISHING and ENABLE_INSTAGRAM_PUBLISHING. This lets you validate YouTube without unexpectedly posting an Instagram Reel.

1. Complete YouTube and Instagram credential setup.
2. Open repository Settings → Secrets and variables → Actions → Variables.
3. Add ENABLE_PUBLISHING with value true.
4. Keep YOUTUBE_PRIVACY_STATUS=private for the first live test.
5. Run Daily Cartoon Factory manually with demo unchecked.
6. Verify the upload results in output/.../publishing.json and on both platforms.
7. Set YOUTUBE_PRIVACY_STATUS=public only when ready.

To test one destination at a time, add only that platform's secrets. Missing credentials result in skipped, not a false success.

## 5. Schedule and safety

- 12:00 IST / 06:30 UTC: first episode.
- 19:00 IST / 13:30 UTC: second episode.
- GitHub scheduled workflows can start late; exact-minute posting is not guaranteed.
- automation/publish-ledger.json tracks successful platform IDs to avoid duplicate uploads when the same run is rerun. It stores no tokens.
- Artifacts are retained for three days for troubleshooting.
- A configured upload failure makes the workflow fail visibly. There is no paid fallback.

## 6. Zero-cost boundaries

No paid APIs, GPU, storage or fallback. Gemini is optional and only uses the free API tier. Instagram temporary hosting uses your own Google Drive quota; the MP4 is deleted after Meta finishes ingesting it. Ensure the Google account has enough Drive space. GitHub runner usage and all provider quotas remain subject to current limits and policies. Free providers cannot guarantee service level or exact cron start time.

## 7. Safe test

Use Actions → Validate and demo-render → Run workflow. It uses local story templates, needs no secrets and cannot publish. Download the artifact after completion.

For a full production render without posting, run Daily Cartoon Factory manually with demo unchecked while ENABLE_PUBLISHING is absent or false.
