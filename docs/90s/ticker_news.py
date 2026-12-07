#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later - part of FRAMELOG, https://github.com/deon81997/framelog
"""Builds the scrolling news ticker (docs/90s/ticker.gif) from the newest "What's New" entries in README.md.

    python3 docs/90s/ticker_news.py [count]      (default: the 3 newest entries)

Same look as the hand-made one in make90s.py (600x22, amber DejaVu Sans Mono Bold on black with scan lines);
only the text now comes from the README, so the ticker never shows old news. Needs Pillow; uses the DejaVu
fonts when they are installed and Pillow's built-in font otherwise. Adapted from NUKED SB-EMU's ticker_news.py.
"""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
README = os.path.join(ROOT, 'README.md')
OUT = os.path.join(HERE, 'ticker.gif')


def news(count):
    s = open(README, encoding='utf-8').read()
    a = re.search(r"^## .*What's (?:NEW|New)", s, re.M).end()
    m = re.search(r'^## ', s[a:], re.M)
    part = s[a:a + m.start()] if m else s[a:]
    out = []
    # <img ...> **11/23/2026: test13.** **Test your own video card without typing.** ...
    for m in re.finditer(r'\*\*[0-9/]+: ([^*]+?)\.\*\* \*\*([^*]+?)\*\*', part):
        ver, head = m.group(1).strip(), m.group(2).strip()
        head = re.sub(r'\s+', ' ', head).replace('`', '').replace('!!', '!').rstrip('.')
        out.append('%s: %s' % (ver, head))
        if len(out) >= count:
            break
    return out


def font():
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 'DejaVuSansMono-Bold.ttf'):
        try:
            return ImageFont.truetype(path, 13)
        except OSError:
            pass
    return ImageFont.load_default()


def draw(text):
    f = font()
    w, h, step = 600, 22, 6
    tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f))
    frames = []
    for k in range(max(1, tw // step)):
        im = Image.new('RGB', (w, h), (0, 0, 0))
        d = ImageDraw.Draw(im)
        d.fontmode = '1'                       # hard pixel edges, like the other 90s GIFs
        x = -k * step
        while x < w:
            d.text((x, 3), text, font=f, fill=(255, 176, 0))
            x += tw
        for yy in range(0, h, 2):              # scan lines
            d.line([0, yy, w, yy], fill=(0, 0, 0))
        frames.append(im.convert('P', palette=Image.ADAPTIVE, colors=64))
    frames[0].save(OUT, save_all=len(frames) > 1, append_images=frames[1:], duration=60, loop=0,
                   optimize=True, disposal=2)
    return len(frames)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    items = news(count)
    if not items:
        sys.exit('no news entries found in README.md')
    text = '  +++ ' + ' +++ '.join(items) + ' +++ more news on the homepage +++ '
    n = draw(text)
    print('ticker.gif (%d frames): %s' % (n, text.strip()))


if __name__ == '__main__':
    main()
