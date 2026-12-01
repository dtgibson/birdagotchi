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
    # Six poses per station poll. An arrival gets two conspicuous greeting poses.
    greeting = online and fresh and phase < 2
    pose = ("up", "right", "blink", "left", "up", "right")[phase]
    lifted = online and (greeting or pose in ("up", "left"))
    y = -3 if lifted else 1
    bat = kind == "bat"
    if kind in ("bat", "avian"):
        if bat:
            # Scalloped wing edges and pointed ears keep the silhouette readable.
            points = ([(21, 41), (10, 29), (1, 22), (3, 41), (9, 38), (13, 48), (20, 46)]
                      if lifted else [(21, 38), (11, 36), (5, 41), (10, 53), (13, 49), (18, 57), (23, 47)])
        else:
            points = ([(24, 40), (7, 23), (5, 29), (9, 36), (2, 31), (4, 39), (11, 46), (23, 50)]
                      if lifted else [(23, 39), (13, 40), (6, 49), (6, 55), (14, 53), (22, 47)])
        d.polygon(points, fill=0)
        d.polygon([(76-x, v) for x,v in points], fill=0)
    d.ellipse((15, 24+y, 61, 64+y), fill=255, outline=0, width=3)
    if bat:
        for x, direction in [(24, -1), (52, 1)]:
            d.polygon([(x-7, 30+y), (x+direction*6, 11+y), (x+7, 28+y)], fill=0)
            d.line((x, 25+y, x+direction*4, 18+y), fill=255, width=2)
    elif kind == "avian":
        d.line([(27, 26+y), (22, 19+y), (32, 23+y), (30, 16+y), (39, 24+y)], fill=0, width=2)
    eyes_closed = not online or (pose == "blink" and not greeting)
    gaze = {"up": 0, "blink": 0, "right": 3, "left": -3}[pose]
    for x in (27, 49):
        if eyes_closed:
            d.arc((x-5, 33+y, x+5, 41+y), 0, 180, fill=0, width=3)
        else:
            r = 7 if greeting else 6
            d.ellipse((x-r, 36+y-r, x+r, 36+y+r), fill=0)
            d.ellipse((x-2+gaze, 32+y, x+1+gaze, 35+y), fill=255)
    if bat:
        d.pieslice((29, 41+y, 47, (57 if lifted else 52)+y), 0, 180, fill=0)
        for x in (32, 42):
            d.polygon([(x, 49+y if lifted else 47+y), (x+3, 49+y if lifted else 47+y),
                       (x+1, 53+y if lifted else 50+y)], fill=255)
    elif kind == "avian":
        d.polygon([(31, 46+y), (38, 42+y), (45, 46+y), (38, (56 if lifted else 50)+y)], fill=0)
        if lifted:
            d.line((34, 47+y, 42, 47+y), fill=255)
        d.line((27, 63+y, 24, 67+y), fill=0, width=2)
        d.line((49, 63+y, 52, 67+y), fill=0, width=2)
    else:
        d.arc((32, 43+y, 44, 51+y), 0, 180, fill=0, width=2)
    if greeting:
        for x,v in ((9, 13), (66, 9)):
            d.line((x-4, v, x+4, v), fill=0, width=2)
            d.line((x, v-4, x, v+4), fill=0, width=2)
    frame.paste(tile, (2, 24))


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
