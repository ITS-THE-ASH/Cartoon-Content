"""Generate original vertical cartoon illustrations without external image APIs."""
import hashlib
import random
from PIL import Image, ImageDraw, ImageFont
from .character_engine import draw_character

W, H = 720, 1280

def _font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

def _rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))

def _wrap(draw, text, font, max_width):
    lines, current = [], ""
    for word in str(text).split():
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] > max_width and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines

def render_scene(scene: dict, index: int, story: dict, output_path: str):
    seed = int(hashlib.sha256((story["title"] + str(index)).encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    visual = str(scene.get("visual", "A cheerful adventure"))
    lower = visual.lower()

    if any(k in lower for k in ("underwater", "ocean", "sea", "fish")):
        sky, hill, ground, accent = "#62C8DE", "#328EA6", "#176D91", "#F5D66D"
    elif any(k in lower for k in ("space", "moon", "planet", "star", "rocket")):
        sky, hill, ground, accent = "#24295B", "#414A83", "#292F69", "#FFE58A"
    elif any(k in lower for k in ("snow", "ice", "winter")):
        sky, hill, ground, accent = "#B9E4F5", "#8DC5DA", "#E9F6FA", "#F3D56A"
    elif any(k in lower for k in ("beach", "sand", "island")):
        sky, hill, ground, accent = "#8EDCF2", "#65C78E", "#E5C27D", "#FFE58A"
    elif any(k in lower for k in ("city", "town", "street", "house")):
        sky, hill, ground, accent = "#A7D9F0", "#9BB4C8", "#78B57E", "#FFD36A"
    else:
        sky, hill, ground, accent = "#9ADAF1", "#77C98A", "#4DAE69", "#FFE58A"

    top, bottom = _rgb(sky), _rgb(ground)
    img = Image.new("RGB", (W, H), sky)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        colour = tuple(int(top[c]*(1-t) + bottom[c]*t) for c in range(3))
        d.line((0, y, W, y), fill=colour)

    d.ellipse((515, 95, 632, 212), fill=accent)
    for x, y in ((75, 220), (370, 290), (580, 355)):
        d.ellipse((x, y, x+132, y+46), fill="#F7FCFF")
        d.ellipse((x+32, y-24, x+103, y+53), fill="#F7FCFF")
    d.ellipse((-180, 690, 470, 1075), fill=hill)
    d.ellipse((270, 685, 900, 1090), fill=hill)
    d.rectangle((0, 900, W, H), fill=ground)
    path_colour = "#D9E8ED" if ground == "#E9F6FA" else "#E6C58A"
    d.ellipse((100, 1010, 635, 1380), fill=path_colour)

    for _ in range(32):
        x, y = rng.randint(15, 700), rng.randint(870, 1190)
        colour = rng.choice(("#F9E27D", "#FFFFFF", "#F7A5B5", "#A7DDF0"))
        d.ellipse((x-5, y-5, x+5, y+5), fill=colour)

    d.rounded_rectangle((32, 34, 688, 210), radius=30, fill="#FFFFFF", outline="#EAF7FC", width=3)
    d.text((58, 55), str(story.get("title", "A Little Adventure"))[:32],
           font=_font(36), fill="#25465B")
    for j, line in enumerate(_wrap(d, visual, _font(18), 590)[:3]):
        d.text((60, 112+j*27), line, font=_font(18), fill="#466779")

    # Characters move/pose slightly between scenes while retaining a fixed design.
    drift = (index % 3 - 1) * 18
    draw_character(d, "milo", 250+drift, 1035, 1.18, index)
    draw_character(d, "luna", 485-drift, 1035, 1.08, index+1)

    narration = str(scene.get("narration", "A new adventure begins."))
    d.rounded_rectangle((34, 1080, 686, 1235), radius=28, fill="#FFFFFF", outline="#E6F4F8", width=4)
    for j, line in enumerate(_wrap(d, narration, _font(25), 580)[:3]):
        d.text((64, 1102+j*36), line, font=_font(25), fill="#263B4A")
    img.save(output_path, format="PNG", optimize=True)
