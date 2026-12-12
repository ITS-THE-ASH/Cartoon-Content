"""Story generation with a deterministic offline fallback.

A free Gemini API key can improve story variety, but is never required for
scheduled video production. Quota/model/network failures fall back locally.
"""
import copy
import hashlib
import json
import logging
import os

log = logging.getLogger(__name__)
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

STORIES = [
    {
        "title": "The Moonlight Lantern",
        "description": "Milo and Luna help a little firefly find its way home.",
        "scenes": [
            ("forest", "At twilight, Milo and Luna discover a tiny firefly beside an old tree.", "Look! Its little light is getting dim.", "firefly"),
            ("forest", "The firefly explains that it has lost the glowing lantern that guides its family.", "We can help you find it!", "lantern"),
            ("forest", "The friends follow sparkling clues past mushrooms and silver leaves.", "The sparkles are leading us deeper into the woods.", "sparkles"),
            ("meadow", "A warm golden glow flickers near a field of sleepy flowers.", "There it is, tucked beneath the bluebells!", "lantern"),
            ("meadow", "Luna lifts the lantern while Milo calls the firefly family with a gentle wave.", "Your family can see you now!", "lantern"),
            ("meadow", "The fireflies fill the evening sky with a beautiful trail of light.", "Helping someone makes the whole night brighter.", "fireflies"),
        ],
    },
    {
        "title": "The Little Cloud's Big Wish",
        "description": "Two friends help a shy cloud bring rain to a thirsty garden.",
        "scenes": [
            ("meadow", "Milo and Luna meet a tiny cloud floating low above a dry garden.", "I wish I could make a real raindrop.", "cloud"),
            ("meadow", "They show the cloud the drooping flowers and thirsty seedlings.", "The garden could use a gentle shower.", "flower"),
            ("sky", "The cloud takes a deep breath and gathers its soft silver edges.", "You can do it, little cloud!", "cloud"),
            ("meadow", "A few sparkling raindrops fall onto the dusty leaves.", "I made rain!", "raindrops"),
            ("meadow", "The flowers lift their heads and a rainbow appears above the garden.", "Look at all the colours!", "rainbow"),
            ("meadow", "The little cloud smiles and floats on, proud of its small good deed.", "Even a little help can make a big difference.", "rainbow"),
        ],
    },
    {
        "title": "The Coral Crown",
        "description": "Milo and Luna return a lost shell crown to a kind sea turtle.",
        "scenes": [
            ("underwater", "Milo and Luna explore a bright coral reef with colourful fish.", "Something shiny is resting in the sand.", "shell"),
            ("underwater", "They find a beautiful crown made of shells and pearly stones.", "I wonder who it belongs to.", "crown"),
            ("underwater", "A gentle sea turtle swims over and tells them about the missing crown.", "I have been looking everywhere for it!", "turtle"),
            ("underwater", "The friends follow a trail of bubbles past coral arches.", "The reef is full of clues.", "bubbles"),
            ("underwater", "They place the crown carefully on a flat rock beside the turtle.", "My crown! Thank you, friends!", "crown"),
            ("underwater", "The reef glows as the fish make a cheerful circle around them.", "Kindness travels through every ocean.", "fish"),
        ],
    },
    {
        "title": "A Star for the Snowman",
        "description": "A snowy evening becomes magical when two friends find a special star.",
        "scenes": [
            ("winter", "Milo and Luna build a cheerful snowman in a quiet snowy village.", "Our snowman needs one final decoration.", "snowman"),
            ("winter", "A little golden star slips from the sky and lands in a snowdrift.", "Did you see that sparkle?", "star"),
            ("winter", "The friends search between pine trees and soft snowy hills.", "The tiny footprints stop here.", "footprints"),
            ("winter", "They discover the star nestled beside a frozen pond.", "It must have fallen from the winter sky.", "star"),
            ("winter", "Together they place the star on the snowman's hat.", "Now you shine like the night sky!", "snowman"),
            ("winter", "The star twinkles and the whole village glows softly in the snow.", "The best decorations are the memories we make.", "star"),
        ],
    },
    {
        "title": "The Kite Above the Sea",
        "description": "A colourful kite reminds two friends that teamwork can lift us higher.",
        "scenes": [
            ("beach", "Milo and Luna arrive at a sunny beach with a bright kite.", "The wind is perfect for flying today.", "kite"),
            ("beach", "The kite tumbles gently onto the sand when the breeze stops.", "Maybe it needs a little patience.", "kite"),
            ("beach", "Milo holds the string while Luna watches the changing sea breeze.", "Ready when you are!", "shells"),
            ("beach", "A fresh breeze arrives and the kite begins to dance upward.", "It is working! Keep going together!", "kite"),
            ("beach", "The kite sails high above the waves, its ribbons fluttering in the sun.", "Look how far our teamwork has taken it!", "kite"),
            ("beach", "The friends sit by the shore and watch the kite trace colourful loops.", "Some things are easier when we do them together.", "sunset"),
        ],
    },
    {
        "title": "The Tiny Planet Garden",
        "description": "A small seed brings colour to a quiet corner of the universe.",
        "scenes": [
            ("space", "Milo and Luna land on a tiny purple planet covered in silver dust.", "It is beautiful, but it looks a little lonely.", "rocket"),
            ("space", "They discover a single bright seed beside a smooth moon rock.", "Maybe something wonderful can grow here.", "seed"),
            ("space", "Luna makes a little garden bed while Milo sprinkles stardust around it.", "A little care is all a seed needs.", "seed"),
            ("space", "A glowing sprout rises from the soft purple soil.", "It is growing!", "sprout"),
            ("space", "The sprout opens into a flower with petals like tiny planets.", "I have never seen a flower like this!", "flower"),
            ("space", "The flower lights the tiny planet as the friends wave to distant stars.", "Every place can bloom with a little kindness.", "flower"),
        ],
    },
    {
        "title": "The Clockwork Bird",
        "description": "A gentle little bird learns that friendship matters more than perfection.",
        "scenes": [
            ("city", "Milo and Luna hear a quiet ticking sound near an old town clock.", "There is a little bird sitting on the steps.", "bird"),
            ("city", "They discover that the bird is a tiny clockwork toy with a stuck wing.", "We can help you feel better.", "bird"),
            ("city", "Luna holds the bird gently while Milo finds a soft cloth and a little key.", "Let's turn it slowly and carefully.", "key"),
            ("city", "The wing begins to move and the bird gives a happy little chirp.", "You are ready to try again!", "bird"),
            ("city", "The bird flutters around the town square, making everyone smile.", "You do not have to be perfect to make someone happy.", "bird"),
            ("city", "The friends watch the bird perch beside the clock as the bells ring.", "A little kindness can start a lovely day.", "clock"),
        ],
    },
    {
        "title": "The Rainbow Bridge",
        "description": "Two friends help forest animals cross a sparkling stream safely.",
        "scenes": [
            ("forest", "After a gentle rain, Milo and Luna find a sparkling stream in the forest.", "The little animals cannot cross the water.", "stream"),
            ("forest", "They spot smooth stepping stones along the edge of the stream.", "We can make a safe little path.", "stones"),
            ("forest", "Milo and Luna carefully arrange the stones close together.", "One step at a time.", "stones"),
            ("forest", "A tiny rabbit hops across while the friends cheer softly.", "You made it!", "rabbit"),
            ("forest", "More forest friends cross the stream and gather beneath a rainbow.", "Everyone has a way across now.", "rainbow"),
            ("forest", "The friends wave as the animals share a cheerful forest picnic.", "Working together makes a path for everyone.", "picnic"),
        ],
    },
]

def _local_story(settings: dict, episode_id: str) -> dict:
    digest = hashlib.sha256(episode_id.encode("utf-8")).digest()
    index = int.from_bytes(digest[8:12], "big") % len(STORIES)
    story = copy.deepcopy(STORIES[index])
    scenes = []
    for i, (world, narration, dialogue, prop) in enumerate(story["scenes"]):
        scenes.append({
            "world": world, "narration": narration, "dialogue": dialogue,
            "visual": narration, "prop": prop,
            "action": ["discover", "look", "walk", "help", "celebrate", "wave"][i],
            "mood": ["curious", "hopeful", "determined", "surprised", "happy", "warm"][i],
        })
    story["scenes"] = scenes
    story["characters"] = ["milo", "luna"]
    story["episode_id"] = episode_id
    story["generation"] = "local-fallback"
    return story

def generate_story(settings: dict, episode_id: str) -> dict:
    """Use optional free Gemini text, then always fall back to local templates."""
    if os.getenv("DEMO_MODE", "false").lower() == "true":
        log.info("Demo mode: using offline story templates")
        return _local_story(settings, episode_id)
    key = os.getenv("GEMINI_API_KEY")
    if key:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=key)
            prompt = f"""
Create an original, highly visual 25-35 second children's cartoon story for ages 4-9.
Return ONLY JSON: {{"title":"...","description":"...","scenes":[{{"world":"forest|meadow|underwater|winter|beach|space|city|sky","narration":"...","dialogue":"...","visual":"...","prop":"...","action":"...","mood":"..."}}]}}
Exactly {settings['scenes']} connected scenes with a warm, clear ending.
Recurring characters: {json.dumps(settings['recurring_characters'])}
No copyrighted characters, brands, existing franchises, lyrics, or studio imitation.
Give every scene a distinct physical action and a clear setting. Episode key: {episode_id}.
"""
            response = client.models.generate_content(
                model=MODEL, contents=prompt,
                config=types.GenerateContentConfig(temperature=0.9, response_mime_type="application/json"))
            story = json.loads((response.text or "").strip())
            scenes = story.get("scenes")
            if not isinstance(scenes, list) or len(scenes) != settings["scenes"]:
                raise ValueError("Gemini returned an invalid scene count")
            for scene in scenes:
                if not isinstance(scene.get("narration"), str):
                    raise ValueError("Scene narration missing")
                scene.setdefault("world", "meadow")
                scene.setdefault("dialogue", "")
                scene.setdefault("visual", scene["narration"])
                scene.setdefault("prop", "sparkles")
                scene.setdefault("action", "explore")
                scene.setdefault("mood", "happy")
            story["characters"] = ["milo", "luna"]
            story["episode_id"] = episode_id
            story["generation"] = "gemini-free-api"
            return story
        except Exception as exc:
            log.warning("Gemini unavailable (%s); using local story templates", exc)
    else:
        log.info("GEMINI_API_KEY not configured; using local story templates")
    return _local_story(settings, episode_id)
