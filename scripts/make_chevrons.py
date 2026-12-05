"""Generate transparent, antialiased spin-box chevrons for the light theme."""
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parents[1] / 'hid_ctrl' / 'assets'
out.mkdir(parents=True, exist_ok=True)
for state, color in (('', '#61666B'), ('-disabled', '#92979F')):
    image = Image.new('RGBA', (80, 48))
    draw = ImageDraw.Draw(image)
    points = [(13, 33), (40, 12), (67, 33)]
    draw.line(points, fill=color, width=11, joint='curve')
    for x, y in points:
        draw.ellipse((x-5, y-5, x+5, y+5), fill=color)
    image = image.resize((40, 24), Image.Resampling.LANCZOS)
    image.save(out / f'chevron-up{state}.png')
    image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out / f'chevron-down{state}.png')
