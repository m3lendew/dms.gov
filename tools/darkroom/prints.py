"""Draws the printed matter that the scenes need as pictures. Run with ordinary Python, which has Pillow; Blender's has not."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prints')
font = lambda n, s: ImageFont.truetype(os.path.join(os.environ['WINDIR'], 'Fonts', n), s)

im = Image.new('RGB', (4096, 136), (222, 176, 20))
d = ImageDraw.Draw(im)
for x in range(-200, 4096, 1010):
    d.text((x, 16), 'DO NOT ENTER', fill=(22, 20, 16), font=font('arialbd.ttf', 92))
im.save(os.path.join(HERE, 'barrier.png'))
