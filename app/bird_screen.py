from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def fit(draw, text, font, width):
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text + "…", font=font) > width:
        text = text[:-1]
    return text.rstrip() + "…"


def draw_face(frame, kind, online, fresh, phase):
    tile = Image.new("1", (77, 76), 255)
    d = ImageDraw.Draw(tile)
    pose = ("up", "right", "blink", "left", "up", "right")[phase]
    greeting = online and fresh and phase < 2
    lifted = online and (greeting or pose in ("up", "left"))
    sleepy = not online or pose == "blink"
    gaze = {"up": 0, "right": 2, "blink": 0, "left": -2}[pose]

    # Draw in local character coordinates, then lift the whole animal for a hop.
    if kind == "bat":
        wing = ([(22, 45), (14, 32), (2, 25), (3, 44), (8, 40), (13, 49), (18, 45), (23, 51)]
                if lifted else [(20, 43), (10, 40), (4, 47), (9, 58), (14, 53), (19, 59), (23, 50)])
        ear = [(17, 38), (13, 14), (15, 12), (30, 27), (31, 34)]
        for flip in (False, True):
            mirror = lambda points: [(76-x if flip else x, y) for x, y in points]
            d.polygon(mirror(wing), fill=0)
            d.line(mirror([(5, 31), (13, 37), (16, 42)] if lifted else [(9, 44), (15, 46)]), fill=255)
            d.polygon(mirror(ear), fill=255, outline=0, width=2)
            d.polygon(mirror([(17, 19), (20, 31), (25, 29)]), fill=0)
    elif kind == "avian":
        wing = ([(21, 45), (15, 33), (9, 28), (7, 29), (8, 34), (3, 31), (2, 33),
                 (5, 40), (3, 40), (5, 45), (17, 52)]
                if lifted else [(20, 43), (11, 45), (5, 53), (5, 56), (13, 55), (21, 49)])
        for points in (wing, [(76-x, y) for x,y in wing]):
            d.polygon(points, fill=255, outline=0, width=2)
        for x in (28, 48):
            d.ellipse((x-4, 59, x+3, 65), fill=0)

    # A pear-shaped silhouette leaves room for large eyes and little cheek marks.
    body = [(13,43),(15,36),(20,30),(27,26),(34,24),(43,24),(51,26),
            (57,30),(62,37),(64,45),(63,52),(59,57),(52,61),(44,63),
            (33,63),(25,62),(18,59),(13,54),(11,49),(11,46)]
    d.polygon(body, fill=255, outline=0, width=2)
    if kind == "avian":
        d.polygon([(28,28),(26,22),(19,18),(20,15),(27,15),(34,20),
                   (31,15),(32,12),(36,12),(43,22),(45,26)], fill=255)
        d.line([(28,26),(25,21),(19,18),(20,15),(26,15),(34,21),
                (31,15),(32,12),(36,12),(43,22),(44,25)], fill=0, width=2)
    elif kind is None:
        # The little forehead curl also identifies the waiting mascot.
        d.arc((32,27,42,33), 175, 400, fill=0, width=2)

    for x in (26, 50):
        if sleepy:
            d.line([(x-5,41),(x-2,38),(x+1,38),(x+5,41)], fill=0, width=2)
        else:
            r = 7 if greeting else 6
            d.ellipse((x-r,32,x+r,45), fill=0)
            hx = x-2+gaze
            if greeting:
                d.polygon([(hx,33),(hx+1,35),(hx+4,36),(hx+1,37),
                           (hx,40),(hx-1,37),(hx-4,36),(hx-1,35)], fill=255)
            else:
                d.ellipse((hx-2,34,hx+2,38), fill=255)
            d.rectangle((x+1,41,x+2,42), fill=255)
    for x in (16, 20, 54, 58):
        d.line((x,49,x+2,46), fill=0, width=2)
    if kind == "avian":
        if lifted:
            d.polygon([(32,46),(38,43),(44,46),(41,51),(38,53),(35,51)], fill=0)
            d.line((35,47,41,47),fill=255)
        else:
            d.line([(33,46),(38,44),(43,46),(38,49),(33,46)],fill=0,width=2)
        for x in (32, 40):
            d.line([(x,55),(x+2,57),(x+4,55)],fill=0)
    else:
        # The double smile echoes the original Pwnagotchi face.
        if lifted and kind == "bat":
            d.polygon([(30,46),(35,48),(38,46),(41,48),(46,46),(44,52),(40,55),(36,55),(32,52)],fill=0)
            for x in (33, 41):
                d.polygon([(x,48),(x+2,48),(x+1,51)],fill=255)
        else:
            for x in (31, 38):
                d.arc((x,43,x+7,50), 0, 180, fill=0, width=2)
    frame.paste(255,(2,24,79,100))
    frame.paste(tile.crop((0,3 if lifted else 0,77,73)), (2,24))
    if greeting:
        d = ImageDraw.Draw(frame)
        for x,y in [(6,32),(62,28)]:
            d.polygon([(x,y+2),(x+2,y),(x+4,y),(x+6,y+2),(x+8,y),(x+10,y),
                       (x+12,y+2),(x+12,y+5),(x+6,y+11),(x,y+5)], fill=0)


def draw_birds(status, rows, battery, empty_message):
    frame = Image.new("1", (250, 122), 255)
    d = ImageDraw.Draw(frame)
    heading = ImageFont.truetype(BOLD, 15)
    name_font = ImageFont.truetype(BOLD, 13)
    small = ImageFont.truetype(FONT, 10)
    footer = ImageFont.truetype(FONT, 11)
    d.text((4, 2), "Birds & bats", font=heading, fill=0)
    d.text((246, 5), status, anchor="ra", font=footer, fill=0)
    d.line((4, 22, 246, 22), fill=0)
    for i, (name, when) in enumerate(rows):
        top = 23 + i*26
        d.text((82, top), fit(d, name, name_font, 164), font=name_font, fill=0)
        d.text((82, top+14), when, font=small, fill=0)
    if not rows:
        d.multiline_text((82, 46), empty_message, font=footer, fill=0)
    d.line((4, 101, 246, 101), fill=0)
    d.text((4, 104), "BirdWeather", font=footer, fill=0)
    d.text((246, 104), battery, anchor="ra", font=footer, fill=0)
    return frame
