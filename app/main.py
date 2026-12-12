"""One unattended scheduled run creates one unique episode and publishes it."""
import json
import logging
import os
from pathlib import Path
from datetime import datetime, timezone
from .story_generator import generate_story
from .video_editor import render_video
from .publisher import publish_both

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def main():
    settings = json.loads(Path("config/settings.json").read_text(encoding="utf-8"))
    run_id = os.getenv("GITHUB_RUN_ID", "local")
    # The stable run ID prevents duplicate uploads when the same GitHub run is rerun.
    episode_id = run_id
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = f"output/episode_{episode_id}_{stamp}"
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    story = generate_story(settings, episode_id)
    Path(output_dir, "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(output_dir, "generation.txt").write_text(
        f"Story source: {story.get('generation', 'unknown')}\nEpisode: {episode_id}\n", encoding="utf-8")
    video = render_video(story, output_dir, settings.get("duration_seconds", 30), settings.get("fps", 24))
    logging.info("Rendered and validated %s", video)
    results = publish_both(video, story, episode_id)
    Path(output_dir, "publishing.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    logging.info("Publish results: %s", results)
    if any(x.get("status") == "error" for x in results):
        raise RuntimeError("One or more platform uploads failed. See publishing.json in the artifact.")

if __name__ == "__main__":
    main()
