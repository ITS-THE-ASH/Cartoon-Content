# Cartoon Content Factory

Cloud-first starter for producing two original illustrated 2.5D cartoon story videos daily, with optional direct publishing to YouTube Shorts and Instagram Reels.

## Scope

- Gemini API writes the story and episode metadata.
- Pillow draws original, consistent characters and cartoon settings programmatically.
- FFmpeg adds gentle camera motion and combines the scenes into a vertical MP4.
- eSpeak NG provides a basic synthetic English voice on the GitHub-hosted runner.
- YouTube uploads use the official Data API and OAuth refresh-token flow.
- Instagram Reels uploads use Meta's resumable upload workflow where supported by the app's login configuration.
- Publishing is disabled by default and requires explicit repository configuration.

**Visual quality note:** this is illustrated 2.5D motion graphics, not true 3D character animation, generative video, or a Pixar-quality animation engine. Programmatic cartoon artwork is used so the workflow does not depend on a free AI image-generation quota.

## Setup

Follow [docs/SETUP.md](docs/SETUP.md). Start with the manual demo run before adding API credentials.

## Schedule

Runs daily at 06:30 UTC and 13:30 UTC (12:00 and 19:00 India Standard Time). GitHub may delay scheduled workflow starts. Run availability and fair-use policies are controlled by GitHub.

## Secrets

Required for AI story generation:
- `GEMINI_API_KEY`

YouTube publishing:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`
- optional `YOUTUBE_PRIVACY_STATUS` (defaults to `private`)

Instagram publishing:
- `INSTAGRAM_USER_ID`
- `INSTAGRAM_ACCESS_TOKEN`
- repository variable `META_GRAPH_API_VERSION` (defaults to `v26.0`; check Meta's current supported version)

Enable publishing only after credentials are tested by setting repository Actions variable `ENABLE_PUBLISHING=true`.

## No paid fallbacks

The workflow does not call paid APIs or paid hosting. Gemini requests use the available free tier only; if the free quota is exhausted, that run stops. GitHub-hosted runner policies and provider quotas can change. This is best-effort automation, not a guaranteed uptime service.

## Keep credentials private

Never commit API keys, tokens, OAuth files or downloaded credential JSON files. Store secrets only in GitHub Actions Secrets.

## License

MIT
