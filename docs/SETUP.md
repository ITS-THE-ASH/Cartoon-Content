# Setup and activation

## 1. Add a Gemini API key

1. Open [Google AI Studio](https://aistudio.google.com/).
2. Create an API key.
3. In this repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Name the secret `GEMINI_API_KEY`.

The default model is `gemini-3.5-flash-lite`, which Google currently lists with free-tier text input/output. Free access is limited to eligible models and rate quotas; Google may change availability. If the model is unavailable to your project, check the AI Studio Rate Limits dashboard and do not switch on billing for this no-cost build.

Official pricing: https://ai.google.dev/gemini-api/docs/pricing

## 2. Run a cloud rendering test (no API key needed)

1. Open the repository's **Actions** tab.
2. Select **Daily Cartoon Factory**.
3. Select **Run workflow**.
4. Leave the `demo` input checked and run it.
5. Wait for the cloud job to finish.
6. Open the completed run and download the `cartoon-episode-...` artifact.

This test uses a built-in demo story, renders six scenes and creates a vertical MP4 on GitHub's hosted runner. It does not publish anything.

## 3. Turn on AI story generation

After the demo works:
1. Add the `GEMINI_API_KEY` secret described above.
2. Run **Daily Cartoon Factory** manually again.
3. Uncheck the `demo` input.
4. Download and inspect the MP4 artifact.

Scheduled runs use AI mode and need the Gemini key.

## 4. Enable YouTube uploads

1. In [Google Cloud Console](https://console.cloud.google.com/), create a project and enable **YouTube Data API v3**.
2. Configure OAuth consent and create an OAuth client.
3. Authorize the YouTube channel with the scope `https://www.googleapis.com/auth/youtube.upload` and obtain a refresh token with offline access.
4. Add these GitHub Actions secrets:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
5. Add secret `YOUTUBE_PRIVACY_STATUS` with value `private` for initial tests. Change it to `public` only after you verify the upload and your audience settings.

The uploader uses YouTube's resumable upload endpoint. Some new/unverified API projects may have restrictions on public uploads; follow Google's current API verification and audit requirements.

Official guide: https://developers.google.com/youtube/data/guides/uploading_a_video

## 5. Enable Instagram Reels uploads

1. Use an Instagram Professional account (Creator or Business).
2. Configure a Meta developer app with the supported **Facebook Login for Business** flow for resumable direct-file upload.
3. Link the Instagram Professional account to the required Facebook Page and grant the app current content-publishing permissions.
4. Add repository Actions secrets:
   - `INSTAGRAM_USER_ID`
   - `INSTAGRAM_ACCESS_TOKEN`
5. If required, set repository Actions variable `META_GRAPH_API_VERSION` to a currently supported Graph API version. The default is `v26.0`; verify that version in Meta's current documentation.

The Instagram adapter requests a resumable Reel container, uploads the MP4 bytes directly to Meta's upload URI, checks processing status, then publishes the container. This avoids paid video hosting. Meta's resumable upload support depends on the app's login configuration and permissions; the ordinary video_url publishing flow has different requirements.

Official references:
- https://developers.facebook.com/docs/instagram-platform/
- https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api

## 6. Enable posting

Publishing is OFF unless you explicitly enable it.

1. First complete a demo render and inspect the video.
2. Configure and test your platform credentials.
3. Open **Settings → Secrets and variables → Actions → Variables**.
4. Add variable `ENABLE_PUBLISHING` = `true`.
5. For your first YouTube upload, keep `YOUTUBE_PRIVACY_STATUS=private`.
6. Trigger one manual non-demo run and verify the result in YouTube and Instagram.
7. After validation, set YouTube privacy to `public` if you want immediate public posting.

To stop uploads, set `ENABLE_PUBLISHING` to `false` or remove the variable.

## 7. Output specification

- 720 × 1280 vertical video
- 24 frames per second
- 24 seconds nominal runtime
- Six illustrated scenes
- Fixed recurring designs for Milo and Luna
- Camera zoom/pan movement between scenes
- eSpeak narration and a procedurally synthesized original music bed

**This is 2.5D illustrated animation, not full 3D character animation or text-to-video generation.** The characters are drawn as procedural vector-style art and moved by scene composition and camera effects. Free, unattended, hosted generative image/video services with guaranteed daily capacity are not assumed.

## 8. Free-tier limits and reliability

- No paid APIs, hosting, storage, or automatic paid fallback.
- Gemini free-tier eligibility and quotas may vary by model/project and change over time. A quota error stops that run.
- GitHub Actions standard hosted runners are free for public repositories under current GitHub policy. Scheduled runs can be delayed or skipped under GitHub's scheduling rules.
- Instagram and YouTube require account setup, tokens, permissions and continued API access.
- Artifacts are retained for three days and are not permanent storage.
- Two daily runs are best-effort automation, not a guaranteed service-level commitment.
