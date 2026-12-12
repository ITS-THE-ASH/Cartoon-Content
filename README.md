# Cartoon Content Factory

A cloud-hosted cartoon Shorts/Reels project. The original procedural renderer is retained for technical tests, but it is not approved for public posting.

## New series: Leo & Rio's Adventures

- Character reference and continuity rules: `series/leo_rio/character_bible.md`
- Pilot episode: `series/leo_rio/episodes/001_the_little_red_kite.json`
- Structured episode validation: `app/series_blueprint.py`

The pilot uses six visually specified scenes, a single recurring child character (Leo), and a recurring scarlet macaw (Rio). Every scene defines camera placement, motion, required visible objects, dialogue, narration and sound effects. The visual requirements are explicit so a future generative provider can be checked against the script rather than accepting unrelated images.

## Production status

**Automatic schedule and publishing are paused.** The existing GitHub CPU renderer creates illustrated 2.5D motion graphics; it does not create the reference-matched cinematic AI scenes shown in the user's park sample. We will not publish its output as Leo & Rio episodes.

The next production step is integration of a reference-image-aware image/video generation provider. Google Flow credits are available through its consumer interface, but the Gemini Developer API's current pricing lists video generation (Veo 3.1) as paid, with no free API tier. A Flow subscription does not automatically make unattended API video generation free. See the official [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) and [Google Flow](https://labs.google/fx/tools/flow).

## Audio and technical validation

The repository includes the Kokoro neural TTS path and scene-length pacing. Python unit tests run on pushes. Demo-render validation is separate from social publishing.

## Safety gates

- Publishing remains disabled until three complete Leo & Rio episodes are reviewed and approved.
- Never enable the YouTube/Instagram publishing switches from the old workflow for unreviewed renders.
- Preserve the character reference and scene requirements for every episode.
