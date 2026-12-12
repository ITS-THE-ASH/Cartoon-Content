"""Procedural recurring cartoon character artwork."""
from PIL import ImageDraw

PALETTE = {
    "milo": {"skin": "#C9875B", "hair": "#4A2C22", "shirt": "#20A6A1", "shorts": "#243B67", "shoe": "#F28C28"},
    "luna": {"skin": "#A96F4F", "hair": "#25202B", "shirt": "#F06C72", "shorts": "#F3C94B", "shoe": "#FFD44D"},
}

def _xy(values):
    return tuple(int(round(v)) for v in values)

def draw_character(draw: ImageDraw.ImageDraw, name: str, cx: int, ground: int, scale: float = 1.0, pose: int = 0):
    c = PALETTE.get(name, PALETTE["milo"])
    lw = max(3, int(11 * scale))
    # Legs and shoes
    draw.line(_xy((cx-13*scale, ground-67*scale, cx-20*scale, ground-8*scale)), fill=c["skin"], width=lw)
    draw.line(_xy((cx+13*scale, ground-67*scale, cx+20*scale, ground-8*scale)), fill=c["skin"], width=lw)
    draw.ellipse(_xy((cx-39*scale, ground-18*scale, cx-3*scale, ground+2*scale)), fill=c["shoe"])
    draw.ellipse(_xy((cx+3*scale, ground-18*scale, cx+40*scale, ground+2*scale)), fill=c["shoe"])
    # Body and arms
    draw.rounded_rectangle(_xy((cx-38*scale, ground-155*scale, cx+38*scale, ground-55*scale)),
                           radius=max(5, int(14*scale)), fill=c["shirt"], outline="#493B38", width=2)
    arm_y = ground - (145 if pose % 2 == 0 else 132) * scale
    draw.line(_xy((cx-30*scale, arm_y, cx-58*scale, ground-90*scale)), fill=c["skin"], width=lw)
    draw.line(_xy((cx+30*scale, arm_y, cx+58*scale, ground-90*scale)), fill=c["skin"], width=lw)
    # Head and hair
    draw.ellipse(_xy((cx-42*scale, ground-245*scale, cx+42*scale, ground-160*scale)),
                 fill=c["skin"], outline="#493B38", width=2)
    draw.pieslice(_xy((cx-43*scale, ground-252*scale, cx+43*scale, ground-164*scale)),
                  180, 360, fill=c["hair"])
    # Eyes and smile
    draw.ellipse(_xy((cx-17*scale, ground-211*scale, cx-9*scale, ground-203*scale)), fill="#241B18")
    draw.ellipse(_xy((cx+9*scale, ground-211*scale, cx+17*scale, ground-203*scale)), fill="#241B18")
    draw.arc(_xy((cx-15*scale, ground-200*scale, cx+15*scale, ground-177*scale)),
             5, 175, fill="#6A3030", width=max(2, int(2*scale)))
