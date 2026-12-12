"""Story-specific props for scenes that must visibly match the narration."""
import math


def _is_rooftop(story, scene):
    title = str(story.get("title", "")).lower()
    visual = str(scene.get("visual", scene.get("narration", ""))).lower()
    return "rooftop" in title or "rooftop" in visual


def _draw_pot(draw, x, base, stage="empty", scale=1.0):
    s = scale
    draw.ellipse((x-48*s, base-18*s, x+48*s, base+7*s), fill="#8B4A36", outline="#60372D", width=3)
    draw.polygon([(x-42*s, base-13*s), (x+42*s, base-13*s),
                  (x+31*s, base+66*s), (x-31*s, base+66*s)],
                 fill="#C96E4B", outline="#87432F")
    draw.ellipse((x-40*s, base-25*s, x+40*s, base-3*s),
                 fill="#684B37" if stage != "empty" else "#A95A3E",
                 outline="#60372D", width=2)
    if stage in ("sprout", "flower", "full"):
        top = base - 30*s
        draw.line((x, top, x-3*s, top-65*s), fill="#32794A", width=max(3, int(6*s)))
        draw.ellipse((x-39*s, top-53*s, x-2*s, top-35*s), fill="#4EAD65", outline="#27764B", width=2)
        draw.ellipse((x+1*s, top-76*s, x+39*s, top-57*s), fill="#5DBB71", outline="#27764B", width=2)
        if stage in ("flower", "full"):
            fy = top - 83*s
            for angle in range(0, 360, 60):
                a = math.radians(angle)
                px, py = x + math.cos(a)*17*s, fy + math.sin(a)*17*s
                draw.ellipse((px-12*s, py-12*s, px+12*s, py+12*s),
                             fill="#F49BB8", outline="#C75D83", width=2)
            draw.ellipse((x-10*s, fy-10*s, x+10*s, fy+10*s), fill="#F8D35C")


def _seed_packet(draw, x, y, scale=1.0):
    s = scale
    draw.rounded_rectangle((x-37*s, y-48*s, x+37*s, y+48*s), radius=int(8*s),
                           fill="#F5D88A", outline="#8C6B3F", width=3)
    draw.rectangle((x-33*s, y-43*s, x+33*s, y-30*s), fill="#73A85B")
    draw.ellipse((x-12*s, y-15*s, x+12*s, y+9*s), fill="#79583A")
    draw.line((x, y+8*s, x, y+29*s), fill="#32794A", width=max(2, int(4*s)))
    draw.ellipse((x-20*s, y+13*s, x-1*s, y+24*s), fill="#5AA568")
    draw.ellipse((x+1*s, y+4*s, x+20*s, y+15*s), fill="#5AA568")


def _watering_can(draw, x, y, scale=1.0, phase=0.0):
    s = scale
    draw.rounded_rectangle((x-42*s, y-25*s, x+25*s, y+27*s), radius=int(12*s),
                           fill="#69AFC2", outline="#356B83", width=4)
    draw.arc((x-28*s, y-55*s, x+14*s, y+3*s), 180, 360, fill="#356B83", width=6)
    draw.polygon([(x+20*s, y-9*s), (x+68*s, y-28*s),
                  (x+77*s, y-19*s), (x+27*s, y+9*s)],
                 fill="#69AFC2", outline="#356B83")
    draw.ellipse((x+68*s, y-33*s, x+83*s, y-17*s), fill="#356B83")
    if phase >= 0:
        for i in range(4):
            dx = 78 + i*12
            dy = 2 + int(math.sin(phase*5+i)*4)
            draw.ellipse((x+dx*s, y+dy*s, x+(dx+5)*s, y+(dy+10)*s), fill="#79D5E8")


def _butterfly(draw, x, y, scale=1.0, phase=0.0):
    s = scale
    flap = abs(math.sin(phase*2*math.pi))*8*s
    draw.ellipse((x-29*s, y-20*s-flap, x-2*s, y+7*s), fill="#F5A4C5", outline="#A64F85", width=2)
    draw.ellipse((x+2*s, y-20*s-flap, x+29*s, y+7*s), fill="#F6D26F", outline="#A67835", width=2)
    draw.ellipse((x-22*s, y+1*s, x-1*s, y+25*s+flap), fill="#9EC8ED", outline="#557AAB", width=2)
    draw.ellipse((x+1*s, y+1*s, x+22*s, y+25*s+flap), fill="#F3A5B7", outline="#A64F85", width=2)
    draw.line((x, y-12*s, x, y+21*s), fill="#55404C", width=max(2, int(5*s)))
    draw.arc((x-13*s, y-31*s, x, y-10*s), 190, 285, fill="#55404C", width=2)
    draw.arc((x, y-31*s, x+13*s, y-10*s), 255, 350, fill="#55404C", width=2)


def _flower(draw, x, y, scale=1.0):
    s = scale
    draw.line((x, y+10*s, x, y+83*s), fill="#347C4B", width=max(3, int(6*s)))
    draw.ellipse((x-40*s, y+43*s, x-3*s, y+62*s), fill="#52A95F")
    draw.ellipse((x+2*s, y+27*s, x+39*s, y+46*s), fill="#62B96D")
    for angle in range(0, 360, 60):
        a = math.radians(angle)
        px, py = x + math.cos(a)*25*s, y + math.sin(a)*25*s
        draw.ellipse((px-15*s, py-15*s, px+15*s, py+15*s),
                     fill="#F49BB8", outline="#C75D83", width=2)
    draw.ellipse((x-12*s, y-12*s, x+12*s, y+12*s), fill="#F8D35C")



def _draw_shell(draw, x, y, scale=1.0):
    s = scale
    draw.pieslice((x-52*s, y-52*s, x+52*s, y+52*s), 180, 360,
                  fill="#EACB9B", outline="#9E7650", width=4)
    draw.rectangle((x-51*s, y-5*s, x+51*s, y+18*s), fill="#EACB9B",
                   outline="#9E7650", width=3)
    for dx in (-38, -19, 0, 19, 38):
        draw.line((x, y-5*s, x+dx*s, y-43*s), fill="#B68A5E", width=3)
    draw.arc((x-54*s, y-16*s, x+54*s, y+23*s), 0, 180, fill="#F6E3BB", width=5)
    draw.ellipse((x-7*s, y-8*s, x+7*s, y+6*s), fill="#D59B66")


def _draw_turtle(draw, x, y, scale=1.0, phase=0.0):
    s = scale
    bob = math.sin(phase*2*math.pi)*5*s
    yy = y + bob
    # Four flippers, shell, neck and head form a recognisable sea turtle.
    draw.ellipse((x-76*s, yy-14*s, x-28*s, yy+22*s), fill="#55A86C", outline="#28694A", width=3)
    draw.ellipse((x+26*s, yy-14*s, x+74*s, yy+22*s), fill="#55A86C", outline="#28694A", width=3)
    draw.ellipse((x-58*s, yy+15*s, x-14*s, yy+49*s), fill="#65B777", outline="#28694A", width=3)
    draw.ellipse((x+14*s, yy+15*s, x+58*s, yy+49*s), fill="#65B777", outline="#28694A", width=3)
    draw.ellipse((x-52*s, yy-38*s, x+52*s, yy+38*s), fill="#B9824C", outline="#654A36", width=5)
    draw.arc((x-43*s, yy-31*s, x+43*s, yy+33*s), 180, 360, fill="#E6B875", width=4)
    draw.line((x, yy-34*s, x, yy+34*s), fill="#785137", width=3)
    draw.line((x-45*s, yy, x+45*s, yy), fill="#785137", width=3)
    draw.ellipse((x+37*s, yy-20*s, x+93*s, yy+23*s), fill="#73C783", outline="#28694A", width=3)
    draw.ellipse((x+69*s, yy-9*s, x+78*s, yy+1*s), fill="#172C2B")
    draw.arc((x+65*s, yy-1*s, x+85*s, yy+13*s), 5, 160, fill="#28694A", width=2)


def _draw_seaweed(draw, x, base, phase=0.0, scale=1.0):
    s = scale
    for offset in (-18, 0, 18):
        sway = math.sin(phase*2*math.pi + offset)*12*s
        draw.line((x+offset*s, base, x+offset*s+sway, base-95*s),
                  fill="#3B9B78", width=max(4, int(9*s)))
        draw.ellipse((x+offset*s+sway-15*s, base-82*s,
                      x+offset*s+sway+15*s, base-52*s),
                     fill="#5AB88A", outline="#28795F", width=2)


def draw_story_background(draw, scene, story, index, phase, world):
    """Draw a rooftop-specific setting instead of a generic city street."""
    if not _is_rooftop(story, scene):
        return False
    draw.rectangle((0, 825, 720, 1280), fill="#B7B8B2")
    draw.rectangle((0, 825, 720, 850), fill="#6A858B")
    draw.line((0, 825, 720, 825), fill="#E4E5D7", width=7)
    for x in range(24, 720, 88):
        draw.line((x, 830, x, 960), fill="#78949A", width=5)
    draw.line((0, 955, 720, 955), fill="#82989A", width=7)
    for x in range(0, 720, 120):
        draw.line((x, 1085, x+80, 1085), fill="#A6A8A3", width=3)
    return True


def draw_story_props(draw, scene, story, index, phase, world):
    """Draw the actual objects named by a scene; return True when handled."""
    prop = str(scene.get("prop", "")).lower()
    title = str(story.get("title", "")).lower()
    if "shell that sang" in title:
        if index == 0:
            _draw_shell(draw, 360, 760, 1.15)
        elif index == 1:
            _draw_shell(draw, 360, 760, 1.35)
            for x in (305, 415):
                draw.ellipse((x-7, 690, x+7, 704), fill="#EAFBFF")
        elif index == 2:
            _draw_turtle(draw, 565, 735, 0.9, phase)
            draw.ellipse((315, 755, 405, 805), fill="#F5C65A", outline="#9A6C35", width=3)
            draw.polygon([(320, 780), (290, 755), (290, 805)], fill="#F5C65A")
        elif index == 3:
            _draw_seaweed(draw, 570, 1045, phase, 1.0)
            _draw_seaweed(draw, 105, 1045, phase+0.3, 0.8)
            _draw_turtle(draw, 570, 735, 0.8, phase)
        elif index == 4:
            _draw_turtle(draw, 570, 755, 1.05, phase)
            _draw_shell(draw, 360, 775, 0.9)
            for x in (315, 405):
                draw.ellipse((x, 700, x+9, 709), fill="#FFE58B")
        else:
            _draw_turtle(draw, 570, 755, 0.9, phase)
            for x, y, s in ((320,750,0.55),(395,800,0.45),(440,700,0.4),(280,840,0.38)):
                draw.ellipse((x-32*s,y-18*s,x+32*s,y+18*s), fill="#F5C65A", outline="#9A6C35", width=2)
                draw.polygon([(x-28*s,y),(x-49*s,y-17*s),(x-49*s,y+17*s)], fill="#F5C65A")
                draw.ellipse((x+16*s,y-6*s,x+21*s,y-1*s), fill="#28252A")
        return True

    if _is_rooftop(story, scene):
        stages = ["empty", "empty", "empty", "sprout", "flower", "full"]
        stage = stages[min(index, len(stages)-1)]
        _draw_pot(draw, 105, 1000, stage if index >= 3 else "empty", 0.9)
        _draw_pot(draw, 615, 1000, stage if index >= 3 else "empty", 0.9)
        if index == 1:
            _seed_packet(draw, 610, 865, 0.9)
            draw.ellipse((571, 937, 650, 954), fill="#76563C")
        elif index == 2:
            _watering_can(draw, 105, 870, 0.85, phase)
            for x in (167, 179, 191):
                draw.ellipse((x, 910+int(math.sin(phase*5+x)*4), x+7, 923), fill="#79D5E8")
            draw.ellipse((570, 973, 654, 991), fill="#76563C")
        elif index >= 3:
            _draw_pot(draw, 105, 1000, stage, 0.9)
            _draw_pot(draw, 615, 1000, stage, 0.9)
        if index >= 4:
            _butterfly(draw, 350+int(math.sin(phase*2*math.pi)*20), 760, 0.95, phase)
            _butterfly(draw, 535+int(math.cos(phase*2*math.pi)*14), 830, 0.7, phase+0.3)
        return True

    if prop in ("seed", "seeds"):
        _seed_packet(draw, 360, 760, 1.0)
    elif prop in ("watering", "watering_can", "water-can"):
        _watering_can(draw, 360, 790, 1.0, phase)
    elif prop in ("butterfly", "butterflies"):
        _butterfly(draw, 360, 760, 1.1, phase)
    elif prop in ("sprout", "plant"):
        _draw_pot(draw, 360, 910, "sprout", 1.0)
    elif prop in ("flower", "flowers"):
        _flower(draw, 360, 745, 1.0)
    elif prop in ("balloon",):
        draw.line((360, 790, 360, 895), fill="#755C57", width=3)
        draw.ellipse((323, 700, 397, 790), fill="#EF6B75", outline="#9B4654", width=3)
    elif prop in ("fish",):
        draw.ellipse((320, 735, 405, 790), fill="#F5C65A", outline="#9A6C35", width=3)
        draw.polygon([(325, 762), (292, 738), (292, 786)], fill="#F5C65A", outline="#9A6C35")
        draw.ellipse((385, 748, 395, 758), fill="#28252A")
    elif prop in ("boat",):
        draw.polygon([(292, 785), (425, 785), (398, 828), (325, 828)], fill="#C77B4B", outline="#75452F")
        draw.line((360, 710, 360, 785), fill="#75513A", width=5)
        draw.polygon([(365, 715), (420, 770), (365, 770)], fill="#F1E8C7", outline="#9A8567")
    elif prop in ("rabbit",):
        draw.ellipse((324, 760, 398, 825), fill="#E8D8C8", outline="#867568", width=3)
        draw.ellipse((327, 700, 357, 776), fill="#E8D8C8", outline="#867568", width=3)
        draw.ellipse((365, 698, 393, 775), fill="#E8D8C8", outline="#867568", width=3)
        draw.ellipse((345, 758, 353, 766), fill="#29252A")
        draw.ellipse((370, 758, 378, 766), fill="#29252A")
    elif prop in ("lantern", "light", "firefly"):
        draw.ellipse((320, 710, 400, 790), fill="#FFE38A", outline="#C98C35", width=4)
        draw.rounded_rectangle((337, 735, 383, 785), radius=8, fill="#F5B84C", outline="#A56A2D", width=3)
        draw.arc((330, 690, 390, 745), 180, 360, fill="#A56A2D", width=4)
    elif prop in ("clock", "bell"):
        draw.ellipse((315, 705, 405, 795), fill="#E8D2A3", outline="#785A3B", width=6)
        draw.ellipse((325, 715, 395, 785), fill="#FFF5D9", outline="#B99C6B", width=2)
        draw.line((360, 750, 360, 725), fill="#463B35", width=4)
        draw.line((360, 750, 382, 762), fill="#463B35", width=4)
    elif prop in ("snowflake", "icicle"):
        for angle in range(0, 180, 60):
            a = math.radians(angle)
            dx, dy = math.cos(a)*48, math.sin(a)*48
            draw.line((360-dx, 760-dy, 360+dx, 760+dy), fill="#EAFBFF", width=7)
    elif prop in ("rocket",):
        draw.rounded_rectangle((330, 700, 390, 820), radius=28, fill="#E8E7EF", outline="#625B86", width=4)
        draw.ellipse((341, 728, 379, 766), fill="#79D3E5", outline="#625B86", width=3)
        draw.polygon([(330, 790), (300, 830), (340, 818)], fill="#E66D79")
        draw.polygon([(390, 790), (420, 830), (380, 818)], fill="#E66D79")
    elif prop in ("book", "postcard"):
        draw.rounded_rectangle((310, 715, 410, 805), radius=8, fill="#E66D79", outline="#773E4A", width=4)
        draw.line((360, 720, 360, 800), fill="#FFF0D0", width=4)
    else:
        return False
    return True
