"""Reusable shaded 2.5D cartoon character rigs."""
import math
from PIL import ImageDraw

PALETTE = {
    "milo": {"skin":"#D99A72", "hair":"#4A2C22", "shirt":"#20A6A1", "dark":"#117A78", "pants":"#263B68", "shoe":"#F28C28"},
    "luna": {"skin":"#B97858", "hair":"#28202B", "shirt":"#F06C79", "dark":"#C34D66", "pants":"#F3C94B", "shoe":"#7956A5"},
}

def draw_character(draw: ImageDraw.ImageDraw, name: str, cx: float, ground: float,
                   scale: float = 1.0, phase: float = 0.0, mood: str = "happy"):
    c = PALETTE.get(name, PALETTE["milo"])
    s = scale
    bob = math.sin(phase * 2 * math.pi) * 5 * s
    step = math.sin(phase * 2 * math.pi) * 9 * s
    g = ground + bob
    line = max(3, int(9*s))

    # Ground shadow, legs and soft rounded shoes.
    draw.ellipse((cx-62*s, ground-4*s, cx+62*s, ground+13*s), fill="#244D4A")
    draw.line((cx-15*s, g-88*s, cx-20*s-step, g-19*s), fill=c["skin"], width=line)
    draw.line((cx+15*s, g-88*s, cx+20*s+step, g-19*s), fill=c["skin"], width=line)
    draw.ellipse((cx-47*s-step, g-25*s, cx-9*s-step, g-4*s), fill=c["shoe"], outline="#513D39", width=2)
    draw.ellipse((cx+8*s+step, g-25*s, cx+48*s+step, g-4*s), fill=c["shoe"], outline="#513D39", width=2)
    draw.ellipse((cx-40*s-step, g-23*s, cx-15*s-step, g-13*s), fill="#FFFFFF")
    draw.ellipse((cx+17*s+step, g-23*s, cx+42*s+step, g-13*s), fill="#FFFFFF")

    # Shaded torso and collar detail.
    draw.rounded_rectangle((cx-42*s,g-177*s,cx+42*s,g-78*s), radius=int(21*s),
                           fill=c["shirt"], outline="#493C43", width=2)
    draw.rounded_rectangle((cx-35*s,g-111*s,cx+35*s,g-82*s), radius=int(12*s), fill=c["dark"])
    draw.rounded_rectangle((cx-28*s,g-169*s,cx-15*s,g-119*s), radius=int(7*s), fill="#FFFFFF")
    draw.arc((cx-19*s,g-184*s,cx+19*s,g-145*s), 5, 175, fill="#FFF1D5", width=max(2,int(3*s)))
    draw.line((cx,g-153*s,cx,g-104*s), fill="#F7E9D7", width=max(1,int(2*s)))

    # Swinging arms and hands.
    swing = math.sin(phase*2*math.pi) * 16*s
    left_hand=(cx-69*s,g-109*s+swing)
    right_hand=(cx+69*s,g-109*s-swing)
    draw.line((cx-35*s,g-157*s,cx-51*s,g-132*s,left_hand[0],left_hand[1]),
              fill=c["skin"], width=line, joint="curve")
    draw.line((cx+35*s,g-157*s,cx+51*s,g-132*s,right_hand[0],right_hand[1]),
              fill=c["skin"], width=line, joint="curve")
    for hx,hy in (left_hand,right_hand):
        draw.ellipse((hx-8*s,hy-8*s,hx+8*s,hy+8*s), fill=c["skin"], outline="#805443", width=1)

    # Neck, ears and large expressive face.
    draw.rounded_rectangle((cx-13*s,g-203*s,cx+13*s,g-168*s), radius=int(7*s), fill=c["skin"])
    draw.ellipse((cx-48*s,g-285*s,cx+48*s,g-185*s), fill=c["skin"], outline="#5D4038", width=2)
    draw.ellipse((cx-55*s,g-247*s,cx-39*s,g-218*s), fill=c["skin"])
    draw.ellipse((cx+39*s,g-247*s,cx+55*s,g-218*s), fill=c["skin"])

    if name == "milo":
        draw.pieslice((cx-51*s,g-298*s,cx+51*s,g-211*s),180,360,fill=c["hair"])
        draw.polygon([(cx-48*s,g-257*s),(cx-30*s,g-296*s),(cx-6*s,g-273*s),
                      (cx+9*s,g-301*s),(cx+37*s,g-270*s),(cx+47*s,g-246*s),
                      (cx+17*s,g-257*s),(cx-3*s,g-248*s)], fill=c["hair"])
        draw.ellipse((cx-42*s,g-250*s,cx-17*s,g-226*s), fill=c["hair"])
        draw.ellipse((cx+20*s,g-253*s,cx+44*s,g-226*s), fill=c["hair"])
    else:
        draw.pieslice((cx-53*s,g-301*s,cx+53*s,g-207*s),180,360,fill=c["hair"])
        for ox,oy,rr in [(-39,-276,15),(-20,-292,15),(0,-299,16),(22,-291,16),(41,-271,15),(-47,-247,13),(46,-246,13)]:
            draw.ellipse((cx+(ox-rr)*s,g+(oy-rr)*s,cx+(ox+rr)*s,g+(oy+rr)*s),fill=c["hair"])
        draw.ellipse((cx+27*s,g-274*s,cx+43*s,g-258*s), fill="#FFE08A", outline="#B58B3E")

    # Eye whites, pupils, highlights, rosy cheeks and expression.
    draw.ellipse((cx-30*s,g-266*s,cx-7*s,g-238*s), fill="#FFFFFF")
    draw.ellipse((cx+7*s,g-266*s,cx+30*s,g-238*s), fill="#FFFFFF")
    draw.ellipse((cx-25*s,g-258*s,cx-13*s,g-242*s), fill="#2B272A")
    draw.ellipse((cx+13*s,g-258*s,cx+25*s,g-242*s), fill="#2B272A")
    draw.ellipse((cx-22*s,g-255*s,cx-18*s,g-251*s), fill="#FFFFFF")
    draw.ellipse((cx+16*s,g-255*s,cx+20*s,g-251*s), fill="#FFFFFF")
    draw.ellipse((cx-36*s,g-229*s,cx-21*s,g-220*s), fill="#E78F89")
    draw.ellipse((cx+21*s,g-229*s,cx+36*s,g-220*s), fill="#E78F89")
    if mood in ("surprised","curious"):
        draw.ellipse((cx-5*s,g-233*s,cx+5*s,g-220*s), fill="#75433B")
    else:
        draw.arc((cx-14*s,g-237*s,cx+14*s,g-211*s),5,175,fill="#713D38",width=max(2,int(3*s)))
