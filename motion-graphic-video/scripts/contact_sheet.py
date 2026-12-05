#!/usr/bin/env python3
"""Tile frame PNGs into one image so many moments can be reviewed with a single view call.
  contact_sheet.py OUT.png frame1.png frame2.png ...   [--cols 2] [--w 960]"""
import argparse
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("frames", nargs="+")
ap.add_argument("--cols", type=int, default=2); ap.add_argument("--w", type=int, default=960); a = ap.parse_args()
ims = [Image.open(f).convert("RGB") for f in a.frames]; h = round(a.w * ims[0].height / ims[0].width)
rows = (len(ims) + a.cols - 1) // a.cols; s = Image.new("RGB", (a.w * a.cols, h * rows))
for i, im in enumerate(ims): s.paste(im.resize((a.w, h)), ((i % a.cols) * a.w, (i // a.cols) * h))
s.save(a.out); print(a.out, s.size)
