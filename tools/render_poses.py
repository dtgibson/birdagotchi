from PIL import Image,ImageDraw,ImageFont,ImageChops
from bird_screen import draw_face,FONT,BOLD
import sys
def sprite(kind,online,fresh,phase):
    source=Image.new("1",(250,122),0)
    draw_face(source,kind,online,fresh,phase)
    box=(2,24,79,100)
    check=source.copy()
    check.paste(0,box)
    assert check.getbbox() is None
    return source.crop(box)
kinds=('avian','bat',None)
rows=[("Look ahead",False,0),("Look right",False,1),("Sleepy smile",False,2),
      ("Look left",False,3),("New detection",True,0),("Greeting glance",True,1)]
sheet=Image.new("RGB",(790,923),"white")
d=ImageDraw.Draw(sheet)
def font(size,bold=False): return ImageFont.truetype(BOLD if bold else FONT,size)
d.text((26,16),"BirdWeather mascots",font=font(34,True),fill="#172d26")
d.text((28,65),"E-ink pose sheet",font=font(17),fill="#416052")
centers=(305,482,658)
for x,name in zip(centers,("Bird","Bat","Waiting")):
    d.text((x,110),name,anchor="mm",font=font(20,True),fill="#172d26")
shown=set()
for i,(name,fresh,phase) in enumerate(rows):
    top=131+130*i
    d.line((24,top,765,top),fill="#d0ddd6")
    d.text((28,top+65),name,font=font(19,True),anchor="lm",fill="#172d26")
    for x,kind in zip(centers,kinds):
        if fresh and kind is None:
            d.text((x,top+65),"—",anchor="mm",font=font(20),fill="#638071")
            continue
        tile=sprite(kind,True,fresh,phase); shown.add(tile.tobytes())
        sheet.paste(tile.crop((0,3,77,67)).resize((154,128),Image.Resampling.NEAREST).convert("RGB"),(x-77,top+1))
assert len(shown)==16
assert shown=={sprite(k,o,f,p).tobytes() for k in kinds for o in (True,False) for f in (True,False) if not f or (o and k) for p in range(6)}
sheet.save(sys.stdout.buffer,format='PNG')
