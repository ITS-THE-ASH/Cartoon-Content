"""Layered world-specific cartoon backgrounds and animated foreground action."""
import hashlib
import math
import random
from PIL import Image, ImageDraw, ImageFont
from .character_engine import draw_character
from .story_visuals import draw_story_background, draw_story_props

W, H = 720, 1280

def _font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()

def _gradient(top, bottom):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    a = tuple(int(top[i:i+2],16) for i in (1,3,5))
    b = tuple(int(bottom[i:i+2],16) for i in (1,3,5))
    for y in range(H):
        t=y/max(1,H-1)
        d.line((0,y,W,y),fill=tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3)))
    return img

def _world(scene):
    world=str(scene.get("world","")).lower()
    visual=str(scene.get("visual","")).lower()
    if world in {"forest","meadow","underwater","winter","beach","space","city","sky"}:
        return world
    terms={
        "underwater":("ocean","sea","fish","coral","reef","underwater"),
        "space":("space","planet","moon","star","rocket","galaxy"),
        "winter":("snow","ice","winter","snowman"),
        "beach":("beach","sand","island","kite","waves"),
        "city":("city","town","street","clock","building"),
        "forest":("forest","woods","tree","mushroom"),
        "sky":("cloud","rainbow","rain","sky"),
    }
    for key, words in terms.items():
        if any(w in visual for w in words):
            return key
    return "meadow"

def make_background(scene: dict, index: int, story: dict) -> Image.Image:
    world=_world(scene)
    seed=int(hashlib.sha1((story.get("title","")+str(index)).encode()).hexdigest()[:8],16)
    rng=random.Random(seed)
    palette={
        "forest":("#6DB7C4","#1B4C52"), "meadow":("#83D1F2","#4F9E72"),
        "underwater":("#42B9D8","#073C6C"), "winter":("#BDE8FA","#75AFCB"),
        "beach":("#78D5F5","#1C83B0"), "space":("#292B66","#100F2B"),
        "city":("#8BC9EA","#E1A8A5"), "sky":("#A0DDF8","#537FBC"),
    }
    img=_gradient(*palette[world]); d=ImageDraw.Draw(img)

    if world=="space":
        for _ in range(170):
            x,y=rng.randint(0,W),rng.randint(0,H); r=rng.choice((1,2,3))
            d.ellipse((x-r,y-r,x+r,y+r),fill=rng.choice(("#FFFFFF","#C9D5FF","#FFE8A7")))
        d.ellipse((430,220,690,480),fill="#B77BD7",outline="#E6B8F3",width=8)
        d.ellipse((465,250,660,445),fill="#E3A4E4")
        d.arc((375,245,735,445),185,350,fill="#F5D4FF",width=18)
        d.ellipse((40,420,170,550),fill="#4277BB",outline="#7DD4E8",width=7)
    elif world=="underwater":
        overlay=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(overlay)
        for x in range(-80,800,170):
            od.polygon([(x,0),(x+70,0),(x+260,900),(x+100,900)],fill=(188,245,255,28))
        img=Image.alpha_composite(img.convert("RGBA"),overlay).convert("RGB"); d=ImageDraw.Draw(img)
        d.rectangle((0,1050,W,H),fill="#B87858")
        for x in (50,160,570,660):
            d.polygon([(x,1080),(x-28,870),(x+8,930),(x+28,820),(x+30,1080)],
                      fill=rng.choice(("#F07875","#E7B95C","#B47FC7")))
        for _ in range(35):
            x,y=rng.randint(10,710),rng.randint(220,1030); r=rng.randint(5,16)
            d.ellipse((x-r,y-r,x+r,y+r),outline="#C8F7FF",width=3)
        for x,y in ((210,400),(520,580),(120,690)):
            d.ellipse((x,y,x+55,y+32),fill="#F7D66B",outline="#B77943",width=2)
            d.polygon([(x+6,y+15),(x-12,y+2),(x-12,y+28)],fill="#F7D66B")
    elif world=="winter":
        d.polygon([(0,790),(170,430),(330,790)],fill="#86B8D0")
        d.polygon([(210,810),(470,360),(730,810)],fill="#9CCBDD")
        d.polygon([(120,540),(170,430),(220,540),(185,520),(170,545)],fill="#FFFFFF")
        d.polygon([(390,500),(470,360),(560,520),(490,485),(465,510)],fill="#FFFFFF")
        d.ellipse((-150,760,470,1170),fill="#F5FBFF")
        d.ellipse((270,740,900,1180),fill="#E8F7FC")
        for x,y in ((70,850),(625,880),(560,650),(120,650)):
            d.rectangle((x-8,y,x+8,y+180),fill="#76503E")
            for k in range(3):
                yy=y-k*65
                d.polygon([(x,yy-100),(x-55,yy+10),(x+55,yy+10)],fill="#317C78")
    elif world=="beach":
        d.ellipse((510,120,640,250),fill="#FFE6A1")
        for y,col in ((590,"#4DB9D5"),(680,"#2698C0"),(780,"#167CA7")):
            d.rectangle((0,y,W,y+90),fill=col)
            for x in range(20,720,115):
                d.arc((x,y+12,x+90,y+56),180,350,fill="#B5F1F5",width=4)
        d.polygon([(0,930),(160,850),(320,890),(480,845),(720,920),(720,1280),(0,1280)],fill="#E8C987")
        d.line((590,900,555,430),fill="#885B3C",width=32)
        for box in ((455,350,620,500),(495,300,665,460),(560,310,720,490)):
            d.arc(box,185,350,fill="#2E8D63",width=25)
    elif world=="city":
        d.ellipse((510,105,620,215),fill="#FFE4A3")
        buildings=((10,125,400,"#6B91B9"),(140,115,520,"#8199BF"),
                   (260,150,340,"#557CA8"),(425,120,470,"#6D8EB5"),(560,155,380,"#829DBB"))
        for x,w,h,col in buildings:
            d.rectangle((x,820-h,x+w,820),fill=col)
            for wx in range(x+18,x+w-8,32):
                for wy in range(840-h+30,800,48):
                    d.rounded_rectangle((wx,wy,wx+13,wy+22),radius=3,fill="#FFE5A0")
        d.rectangle((0,850,W,H),fill="#687783")
        d.line((0,1120,W,1120),fill="#F4DB91",width=8)
    elif world=="forest":
        d.ellipse((-160,600,430,1120),fill="#2F8B78")
        d.ellipse((280,570,900,1100),fill="#28745F")
        for x in (55,155,575,665):
            d.rectangle((x,260,x+34,980),fill="#76513B")
            for dx,dy,rr in ((-45,300,85),(35,250,92),(0,200,85)):
                d.ellipse((x+dx-rr,dy-rr,x+dx+rr,dy+rr),
                          fill=rng.choice(("#347F5A","#3E9561","#5AA66C")))
        for x,y in ((80,990),(610,1020),(160,1110),(550,1130)):
            d.ellipse((x,y,x+36,y+18),fill="#F5A4B2")
    elif world=="sky":
        d.ellipse((500,130,630,260),fill="#FFE7A3")
        for x,y in ((60,310),(340,430),(560,275)):
            d.ellipse((x,y,x+150,y+65),fill="#FFFFFF")
            d.ellipse((x+35,y-35,x+110,y+72),fill="#FFFFFF")
        d.ellipse((-180,870,450,1230),fill="#70B97A")
        d.ellipse((300,870,900,1240),fill="#559C75")
    else:
        d.ellipse((505,120,635,250),fill="#FFE7A3")
        for x,y in ((45,260),(370,320),(575,420)):
            d.ellipse((x,y,x+145,y+62),fill="#F8FDFF")
            d.ellipse((x+38,y-28,x+110,y+70),fill="#F8FDFF")
        d.ellipse((-190,680,480,1080),fill="#73BC82")
        d.ellipse((270,660,930,1100),fill="#5BAA76")
        d.rectangle((0,930,W,H),fill="#428D5E")
        d.ellipse((90,1020,650,1400),fill="#D8B77E")
        for x in range(35,700,90):
            y=rng.randint(930,1140)
            d.line((x,y,x+3,y-40),fill="#2A8051",width=4)
            d.ellipse((x-8,y-50,x+9,y-32),fill=rng.choice(("#F9E27D","#F5A7B7","#FFFFFF")))

    return img

def _draw_prop(draw, prop: str, x: int, y: int, scale: float, phase: float):
    p=(prop or "sparkles").lower()
    bob=math.sin(phase*2*math.pi)*10*scale
    x=int(x); y=int(y+bob); s=scale
    if any(w in p for w in ("star","sparkle")):
        pts=[]
        for i in range(10):
            a=-math.pi/2+i*math.pi/5; r=(40 if i%2==0 else 18)*s
            pts.append((x+math.cos(a)*r,y+math.sin(a)*r))
        draw.polygon(pts,fill="#FFE477",outline="#D69C3B")
    elif any(w in p for w in ("flower","sprout")):
        for a in range(0,360,72):
            rad=math.radians(a); px=x+math.cos(rad)*22*s; py=y+math.sin(rad)*22*s
            draw.ellipse((px-16*s,py-16*s,px+16*s,py+16*s),fill="#F6A5C0",outline="#D46D8D")
        draw.ellipse((x-13*s,y-13*s,x+13*s,y+13*s),fill="#F7D35C")
        draw.line((x,y+14*s,x,y+65*s),fill="#347C4B",width=max(3,int(6*s)))
    elif any(w in p for w in ("lantern","light","firefly")):
        draw.ellipse((x-38*s,y-38*s,x+38*s,y+38*s),fill="#FFE38A",outline="#C98C35",width=4)
        draw.rounded_rectangle((x-25*s,y-17*s,x+25*s,y+25*s),radius=8,fill="#F5B84C",outline="#A56A2D",width=3)
        draw.arc((x-29*s,y-49*s,x+29*s,y-12*s),180,360,fill="#A56A2D",width=4)
    elif "kite" in p:
        draw.polygon([(x,y-48*s),(x+38*s,y),(x,y+48*s),(x-38*s,y)],fill="#F06F86",outline="#8D426E")
        draw.line((x,y+48*s,x+28*s,y+100*s),fill="#7C5A45",width=3)
        draw.line((x+28*s,y+100*s,x+60*s,y+132*s),fill="#7C5A45",width=2)
    elif any(w in p for w in ("shell","crown")):
        draw.arc((x-40*s,y-45*s,x+40*s,y+45*s),180,360,fill="#F6C87A",width=13)
        draw.line((x-40*s,y,x-30*s,y+24*s,x+30*s,y+24*s,x+40*s,y),fill="#E8B66B",width=7)
        if "crown" in p:
            draw.polygon([(x-35*s,y-12*s),(x-25*s,y-50*s),(x,y-20*s),(x+25*s,y-50*s),(x+35*s,y-12*s)],fill="#E9C457")
    elif "book" in p:
        draw.rounded_rectangle((x-45*s,y-33*s,x+45*s,y+36*s),radius=5,fill="#E56F69",outline="#773E4A",width=3)
        draw.line((x,y-30*s,x,y+30*s),fill="#FFF0D0",width=4)
    else:
        for dx,dy in ((-22,-14),(20,-30),(36,18),(-34,30)):
            r=8*s
            draw.ellipse((x+dx*s-r,y+dy*s-r,x+dx*s+r,y+dy*s+r),fill="#FFF0A8")

def render_frame(background: Image.Image, scene: dict, index: int, story: dict,
                 frame_index: int, total_frames: int) -> Image.Image:
    img=background.copy()
    d=ImageDraw.Draw(img)
    phase=frame_index/max(1,total_frames-1)
    world=_world(scene)
    draw_story_background(d, scene, story, index, phase, world)
    if world in ("underwater","space"):
        for j in range(8):
            x=(j*101+int(phase*75))%W; y=(j*147+frame_index*3)%980
            d.ellipse((x-4,y-4,x+4,y+4),fill="#E8FBFF")
    action=str(scene.get("action","explore")).lower()
    mood=str(scene.get("mood","happy"))
    shift=math.sin(phase*2*math.pi)*22
    ground=1030 if world in ("meadow","forest","winter","beach","city","sky") else 1050
    if world=="space": ground=1055
    if world=="underwater": ground=1080
    draw_character(d,"milo",235+shift,ground,1.28,phase,mood)
    draw_character(d,"luna",490-shift,ground,1.18,phase+0.25,mood)
    if not draw_story_props(d, scene, story, index, phase, world):
        _draw_prop(d,str(scene.get("prop","sparkles")),360,750,1.05,phase)
    if action in ("celebrate","wave","help"):
        for j in range(5):
            x=155+j*105; y=650+int(math.sin(phase*2*math.pi+j)*16)
            d.ellipse((x-5,y-5,x+5,y+5),fill="#FFF0A8")
    if index==0:
        d.rounded_rectangle((38,35,682,103),radius=25,fill="#172D44")
        d.text((62,52),str(story.get("title","A Little Adventure"))[:34],font=_font(31),fill="#FFF8E6")
    text=" ".join(x for x in (str(scene.get("narration","A new adventure begins.")), str(scene.get("dialogue",""))) if x)
    d.rounded_rectangle((32,1123,688,1238),radius=27,fill="#122B42",outline="#F6E2B4",width=3)
    f=_font(21); lines=[]; current=""
    for word in text.split():
        candidate=(current+" "+word).strip()
        if d.textbbox((0,0),candidate,font=f)[2]>590 and current:
            lines.append(current); current=word
        else:
            current=candidate
    if current: lines.append(current)
    for row,line in enumerate(lines[:3]):
        d.text((62,1134+row*29),line,font=f,fill="#FFFFFF")
    return img
