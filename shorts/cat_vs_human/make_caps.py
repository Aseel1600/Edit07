from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def cap(txt, size, cy, path, stroke=8):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, size)
    b = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    x = (W - (b[2] - b[0])) // 2 - b[0]
    d.text((x, cy - (b[3] - b[1]) // 2 - b[1]), txt, font=f,
           fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    img.save(path)

caps = [
    ("HE HAS CHOSEN VIOLENCE",     86, int(H*0.74), "caps/c1.png"),
    ("3 YEARS OF PATIENCE",        86, int(H*0.74), "caps/c2.png"),
    ("THE TREAT WAS 5 MIN LATE",   86, int(H*0.74), "caps/c3.png"),
    ("NEGOTIATIONS HAVE FAILED",   86, int(H*0.74), "caps/c4.png"),
    ("WINNER: WHISKERS",           96, int(H*0.74), "caps/c5.png"),
    ("PART 2?",                   150, int(H*0.42), "caps/c6a.png"),
    ("FOLLOW FOR THE REMATCH",     54, int(H*0.42)+195, "caps/c6b.png"),
]
for t, s, cy, p in caps:
    cap(t, s, cy, p, stroke=max(6, s//10))
    print("wrote", p)
