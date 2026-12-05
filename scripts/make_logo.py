"""Rebuild the original pixel-art relay application icon (requires Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / 'hid_ctrl' / 'assets'
OUT.mkdir(parents=True, exist_ok=True)
im = Image.new('RGBA', (32, 32))
d = ImageDraw.Draw(im)
# Pixel-stepped rounded enclosure; relay coil on the left, movable contact on right.
for y in range(2, 30):
    inset = 5 if y in (2, 29) else 3 if y in (3, 28) else 2
    d.line((inset,y,31-inset,y), fill='#4176E6')
for y in range(4, 28):
    inset = 6 if y in (4,27) else 4
    d.line((inset,y,31-inset,y), fill='#EDF3FE')
# PCB terminals, horizontal signal traces and a square coil winding.
ink = '#0F1115'; blue = '#4176E6'; soft = '#A9C3F5'
d.rectangle((7,7,9,9), fill=blue); d.rectangle((7,22,9,24), fill=blue)
d.rectangle((8,10,8,12), fill=ink); d.rectangle((8,19,8,21), fill=ink)
d.rectangle((6,12,12,19), outline=ink, width=1)
for y in (14,16,18): d.line((7,y,11,y),fill=blue)
for x in (13,15,17): d.point((x,16),fill=soft)
d.rectangle((21,7,23,9),fill=blue); d.rectangle((21,22,23,24),fill=blue)
d.line((22,10,22,12),fill=ink); d.rectangle((21,12,23,13),fill=ink)
d.line((22,19,22,21),fill=ink); d.rectangle((21,18,23,19),fill=ink)
for x,y in [(22,18),(21,17),(20,16),(19,15),(18,14)]: d.rectangle((x,y,x+1,y+1),fill=ink)
for x in (25,26): d.point((x,7),fill='#FFFFFF')
im.resize((256,256),Image.Resampling.NEAREST).save(OUT/'logo.png')
# Each ICO frame is nearest-neighbor rendered at native resolution.
frames=[im.resize((n,n),Image.Resampling.NEAREST) for n in (16,24,32,48,64,128,256)]
frames[-1].save(OUT/'logo.ico', sizes=[f.size for f in frames], append_images=frames[:-1])
