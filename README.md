# Cartoon Content Factory

A fully cloud-hosted workflow for two unattended cartoon Shorts/Reels per day.

## What each run does

1. Uses the Gemini Developer API free tier for a story when an optional key is configured.
2. Falls back to built-in original story templates when the key is missing, the free quota is exhausted, the model is unavailable, or the API is offline.
3. Renders six distinct environment scenes with recurring shaded character rigs and frame-by-frame 2.5D movement.
4. Adds generated narration, original synthesized background music, and on-screen subtitles.
5. Produces a 720×1280 H.264 vertical MP4.
6. Publishes to YouTube and Instagram when the official account credentials are configured and publishing is enabled.

No Google Flow use, no daily file handling, no local PC, no paid APIs and no paid hosting fallback. Instagram's video source is temporarily stored in your own Google Drive and removed after Meta finishes processing it.

## Visual scope

This is illustrated 2.5D motion graphics, not true 3D character animation or generative text-to-video. The renderer is designed to work on free cloud CPU runners and can continue when Gemini is unavailable.

## Setup

Read docs/SETUP.md. Publishing stays OFF until ENABLE_PUBLISHING=true and the individual ENABLE_YOUTUBE_PUBLISHING / ENABLE_INSTAGRAM_PUBLISHING switches are configured.

## Schedule

12:00 and 19:00 India Standard Time. GitHub scheduled workflows can start late and provider quotas/policies can change.
