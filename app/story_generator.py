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
    {
        "title": "The Rooftop Garden",
        "description": "Milo and Luna turn an empty rooftop into a cheerful home for butterflies.",
        "scenes": [
            ("city", "Milo and Luna discover a quiet rooftop above the busy town.", "This place could use a little colour.", "seed"),
            ("city", "They find empty pots and a packet of tiny flower seeds.", "Let's make a garden up here.", "flower"),
            ("city", "The friends fill the pots with soil and plant the seeds carefully.", "A little water, and now we wait.", "watering"),
            ("city", "Small green leaves appear as the sun warms the rooftop.", "Look! Our garden is waking up.", "sprout"),
            ("city", "Bright flowers open and butterflies visit from nearby trees.", "We made a tiny garden in the sky.", "butterfly"),
            ("city", "The rooftop becomes a peaceful place for neighbours and butterflies.", "A little green space can make a whole town smile.", "flower"),
        ],
    },
    {
        "title": "The Friendly Lighthouse",
        "description": "Two friends help a little boat find the glowing lighthouse on a misty evening.",
        "scenes": [
            ("beach", "Milo and Luna walk along the shore as a soft mist rolls over the sea.", "The lighthouse looks very far away today.", "lighthouse"),
            ("beach", "They notice a small toy boat bobbing gently near the sand.", "It must have drifted away from someone.", "boat"),
            ("beach", "The friends place the boat in a safe tide pool and look toward the lighthouse.", "Its bright light can guide us.", "lighthouse"),
            ("beach", "The lighthouse beam sweeps slowly across the sparkling water.", "There is the path through the mist.", "light"),
            ("beach", "They spot the boat's owner waiting by a little seaside bench.", "We found your boat!", "boat"),
            ("beach", "The friends watch the lighthouse glow as the evening sky turns peach.", "Helping each other makes every journey safer.", "sunset"),
        ],
    },
    {
        "title": "The Missing Music Note",
        "description": "Milo and Luna help a tiny town band find the last note for its happy song.",
        "scenes": [
            ("city", "Milo and Luna hear a cheerful tune coming from the town square.", "One little note seems to be missing.", "music"),
            ("city", "A small music note-shaped charm rolls behind a flower stand.", "Maybe this is the note they need.", "music"),
            ("city", "They follow its glittering trail past the clock tower.", "The sound is getting closer.", "music"),
            ("city", "The charm is resting beside a friendly street musician.", "I wondered where my lucky charm went.", "music"),
            ("city", "The musician plays a gentle melody and the missing note rings clearly.", "Now the song is complete!", "music"),
            ("city", "Everyone claps softly as the friends dance in the sunny square.", "Every little part can make a song special.", "music"),
        ],
    },
    {
        "title": "The Dancing Snowflakes",
        "description": "A shy snowflake learns to enjoy its own special dance.",
        "scenes": [
            ("winter", "Milo and Luna watch soft snow fall over a quiet pine forest.", "That one snowflake is floating all by itself.", "snowflake"),
            ("winter", "A shy snowflake lands on Luna's mitten and sparkles.", "Hello, little snowflake.", "snowflake"),
            ("winter", "A gentle breeze lifts it into a slow, swirling dance.", "You can dance in your own way.", "snowflake"),
            ("winter", "The snowflake twirls between pine branches and glistening icicles.", "Look how beautifully it moves!", "icicle"),
            ("winter", "More snowflakes join in, each turning in a different pattern.", "Everyone has a special dance.", "snowflake"),
            ("winter", "The forest shines beneath a blanket of sparkling snow.", "Being yourself makes the world more beautiful.", "snowflake"),
        ],
    },
    {
        "title": "The Lost Balloon",
        "description": "Milo and Luna help a colourful balloon return to a little birthday picnic.",
        "scenes": [
            ("meadow", "Milo and Luna spot a bright red balloon caught beside a garden gate.", "Someone must be missing this balloon.", "balloon"),
            ("meadow", "They gently free the ribbon from a low branch.", "Hold it carefully so it does not float away.", "balloon"),
            ("meadow", "The friends follow a trail of tiny paper stars through the meadow.", "The picnic must be nearby.", "stars"),
            ("meadow", "They find a birthday picnic beneath a big shady tree.", "We found where the balloon belongs!", "picnic"),
            ("meadow", "A happy child takes the balloon and smiles at the friends.", "Thank you for bringing it back.", "balloon"),
            ("meadow", "The friends join the picnic as balloons bob in the warm sunshine.", "A small kindness can make a birthday brighter.", "balloon"),
        ],
    },
    {
        "title": "The Secret of the Old Clock",
        "description": "Two friends discover that a quiet clock tower keeps the town's memories.",
        "scenes": [
            ("city", "Milo and Luna hear a gentle chime from an old clock tower.", "I wonder what makes that sound so special.", "clock"),
            ("city", "They find a little door with painted stars beside the clock.", "There may be a story hidden here.", "key"),
            ("city", "Inside, they discover drawings and keepsakes from town celebrations.", "These are memories from long ago.", "book"),
            ("city", "A tiny bell moves as the clock begins its next bright chime.", "The clock is sharing another moment.", "bell"),
            ("city", "The friends add a drawing of their own happy day.", "Now our memory belongs here too.", "book"),
            ("city", "The clock rings over the sunny town square as neighbours wave.", "Every day can become a lovely memory.", "clock"),
        ],
    },
    {
        "title": "The Moon Rabbit's Postcard",
        "description": "Milo and Luna help a little space traveller deliver a postcard across the stars.",
        "scenes": [
            ("space", "Milo and Luna see a small glowing postcard drifting near their rocket.", "It has a tiny moon stamp.", "postcard"),
            ("space", "A friendly moon rabbit explains that the postcard belongs on a nearby moon.", "I promised to send it to my cousin.", "rocket"),
            ("space", "The friends follow a trail of twinkling stars between colourful planets.", "The little moon is just ahead.", "star"),
            ("space", "They land beside a silver crater where a small mailbox glows.", "We found the moon mailbox!", "mailbox"),
            ("space", "The rabbit places the postcard inside and waves toward the stars.", "I hope it brings a smile.", "postcard"),
            ("space", "The friends watch the mailbox sparkle beneath a beautiful galaxy.", "A kind message can travel a very long way.", "star"),
        ],
    },
    {
        "title": "The Shell That Sang",
        "description": "Two friends find a musical shell and return it to the reef's gentle turtle.",
        "scenes": [
            ("underwater", "Milo and Luna hear a soft humming sound beneath a coral arch.", "It sounds like a tiny song.", "shell"),
            ("underwater", "They discover a pearly shell that hums when the current passes.", "I think this shell is special.", "shell"),
            ("underwater", "A little fish explains that the shell belongs to an old sea turtle.", "The turtle misses its favourite song.", "fish"),
            ("underwater", "The friends follow bubbles through a garden of swaying sea plants.", "Let's bring the song back home.", "bubbles"),
            ("underwater", "They give the shell to the turtle, who smiles at its familiar melody.", "I remember this lovely sound!", "shell"),
            ("underwater", "Colourful fish swirl around the friends as the reef glows softly.", "A shared song makes everyone feel welcome.", "fish"),
        ],
    },

]


# Additional offline stories keep production varied when the optional free API is unavailable.
STORIES.extend([
    {
        "title":"The Rooftop Garden","description":"Milo and Luna turn an empty rooftop into a home for butterflies.","scenes":[
            ("city","Milo and Luna discover a quiet rooftop above the busy town.","This place could use a little colour.","seed"),
            ("city","They find empty pots and a packet of tiny flower seeds.","Let's make a garden up here.","flower"),
            ("city","The friends fill the pots with soil and plant the seeds carefully.","A little water, and now we wait.","watering"),
            ("city","Small green leaves appear as the sun warms the rooftop.","Look! Our garden is waking up.","sprout"),
            ("city","Bright flowers open and butterflies visit from nearby trees.","We made a tiny garden in the sky.","butterfly"),
            ("city","The rooftop becomes a peaceful place for neighbours and butterflies.","A little green space can make a whole town smile.","flower")
        ]
    },
    {
        "title":"The Friendly Lighthouse","description":"Two friends help a little boat find its way home.","scenes":[
            ("beach","Milo and Luna walk along the shore as a soft mist rolls over the sea.","The lighthouse looks very far away today.","lighthouse"),
            ("beach","They notice a small toy boat bobbing gently near the sand.","It must have drifted away from someone.","boat"),
            ("beach","The friends place the boat in a safe tide pool and look toward the lighthouse.","Its bright light can guide us.","lighthouse"),
            ("beach","The lighthouse beam sweeps slowly across the sparkling water.","There is the path through the mist.","light"),
            ("beach","They spot the boat's owner waiting by a little seaside bench.","We found your boat!","boat"),
            ("beach","The friends watch the lighthouse glow as the evening sky turns peach.","Helping each other makes every journey safer.","sunset")
        ]
    },
    {
        "title":"The Missing Music Note","description":"Milo and Luna help a tiny town band finish its happy song.","scenes":[
            ("city","Milo and Luna hear a cheerful tune coming from the town square.","One little note seems to be missing.","music"),
            ("city","A small music note-shaped charm rolls behind a flower stand.","Maybe this is the note they need.","music"),
            ("city","They follow its glittering trail past the clock tower.","The sound is getting closer.","music"),
            ("city","The charm rests beside a friendly street musician.","I wondered where my lucky charm went.","music"),
            ("city","The musician plays a gentle melody and the missing note rings clearly.","Now the song is complete!","music"),
            ("city","Everyone claps softly as the friends dance in the sunny square.","Every little part can make a song special.","music")
        ]
    },
    {
        "title":"The Dancing Snowflakes","description":"A shy snowflake learns to enjoy its own special dance.","scenes":[
            ("winter","Milo and Luna watch soft snow fall over a quiet pine forest.","That one snowflake is floating all by itself.","snowflake"),
            ("winter","A shy snowflake lands on Luna's mitten and sparkles.","Hello, little snowflake.","snowflake"),
            ("winter","A gentle breeze lifts it into a slow, swirling dance.","You can dance in your own way.","snowflake"),
            ("winter","The snowflake twirls between pine branches and glistening icicles.","Look how beautifully it moves!","icicle"),
            ("winter","More snowflakes join in, each turning in a different pattern.","Everyone has a special dance.","snowflake"),
            ("winter","The forest shines beneath a blanket of sparkling snow.","Being yourself makes the world more beautiful.","snowflake")
        ]
    },
    {
        "title":"The Lost Balloon","description":"Milo and Luna help a colourful balloon return to a birthday picnic.","scenes":[
            ("meadow","Milo and Luna spot a bright red balloon caught beside a garden gate.","Someone must be missing this balloon.","balloon"),
            ("meadow","They gently free the ribbon from a low branch.","Hold it carefully so it does not float away.","balloon"),
            ("meadow","The friends follow a trail of tiny paper stars through the meadow.","The picnic must be nearby.","stars"),
            ("meadow","They find a birthday picnic beneath a big shady tree.","We found where the balloon belongs!","picnic"),
            ("meadow","A happy child takes the balloon and smiles at the friends.","Thank you for bringing it back.","balloon"),
            ("meadow","The friends join the picnic as balloons bob in the warm sunshine.","A small kindness can make a birthday brighter.","balloon")
        ]
    },
    {
        "title":"The Secret of the Old Clock","description":"Two friends discover that a quiet clock tower keeps the town's memories.","scenes":[
            ("city","Milo and Luna hear a gentle chime from an old clock tower.","I wonder what makes that sound so special.","clock"),
            ("city","They find a little door with painted stars beside the clock.","There may be a story hidden here.","key"),
            ("city","Inside, they discover drawings and keepsakes from town celebrations.","These are memories from long ago.","book"),
            ("city","A tiny bell moves as the clock begins its next bright chime.","The clock is sharing another moment.","bell"),
            ("city","The friends add a drawing of their own happy day.","Now our memory belongs here too.","book"),
            ("city","The clock rings over the sunny town square as neighbours wave.","Every day can become a lovely memory.","clock")
        ]
    },
    {
        "title":"The Moon Rabbit's Postcard","description":"Milo and Luna help a space traveller deliver a postcard across the stars.","scenes":[
            ("space","Milo and Luna see a small glowing postcard drifting near their rocket.","It has a tiny moon stamp.","postcard"),
            ("space","A friendly moon rabbit explains that the postcard belongs on a nearby moon.","I promised to send it to my cousin.","rocket"),
            ("space","The friends follow a trail of twinkling stars between colourful planets.","The little moon is just ahead.","star"),
            ("space","They land beside a silver crater where a small mailbox glows.","We found the moon mailbox!","mailbox"),
            ("space","The rabbit places the postcard inside and waves toward the stars.","I hope it brings a smile.","postcard"),
            ("space","The friends watch the mailbox sparkle beneath a beautiful galaxy.","A kind message can travel a very long way.","star")
        ]
    },
    {
        "title":"The Shell That Sang","description":"Two friends find a musical shell and return it to a gentle sea turtle.","scenes":[
            ("underwater","Milo and Luna hear a soft humming sound beneath a coral arch.","It sounds like a tiny song.","shell"),
            ("underwater","They discover a pearly shell that hums when the current passes.","I think this shell is special.","shell"),
            ("underwater","A little fish explains that the shell belongs to an old sea turtle.","The turtle misses its favourite song.","fish"),
            ("underwater","The friends follow bubbles through a garden of swaying sea plants.","Let's bring the song back home.","bubbles"),
            ("underwater","They give the shell to the turtle, who smiles at its familiar melody.","I remember this lovely sound!","shell"),
            ("underwater","Colourful fish swirl around the friends as the reef glows softly.","A shared song makes everyone feel welcome.","fish")
        ]
    }
])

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
