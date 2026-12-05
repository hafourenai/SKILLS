#!/usr/bin/env python3
"""Asset prep for motion projects.

  prepare_assets.py info  IMG...                       # size, mode, transparency
  prepare_assets.py palette IMG [--n 6]                # dominant colours (hex) to derive the theme
  prepare_assets.py device IMG OUT [--width 2200]      # downscale a full screenshot / mockup (keeps alpha)
  prepare_assets.py grid  IMG OUT [--width 2200] [--step 100]   # labelled grid in DEVICE px: read callout/tap coordinates off it
  prepare_assets.py crop IMG OUT x0,y0,x1,y1 [--shape rounded|circle|none] [--inset 3] [--radius 30]
Coordinates are in the ORIGINAL image's pixels. --inset trims the dark antialiased edge that
screenshots leave around icons (without it a thin dark ring shows against the video background).
"""
import argparse
from PIL import Image, ImageDraw

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    i = sp.add_parser("info"); i.add_argument("imgs", nargs="+")
    p = sp.add_parser("palette"); p.add_argument("img"); p.add_argument("--n", type=int, default=6)
    d = sp.add_parser("device"); d.add_argument("img"); d.add_argument("out"); d.add_argument("--width", type=int, default=2200)
    g = sp.add_parser("grid"); g.add_argument("img"); g.add_argument("out"); g.add_argument("--width", type=int, default=2200); g.add_argument("--step", type=int, default=100)
    c = sp.add_parser("crop"); c.add_argument("img"); c.add_argument("out"); c.add_argument("box")
    c.add_argument("--shape", default="rounded", choices=["rounded", "circle", "none"]); c.add_argument("--inset", type=int, default=3); c.add_argument("--radius", type=int, default=30)
    a = ap.parse_args()

    if a.cmd == "info":
        for f in a.imgs:
            im = Image.open(f); alpha = im.mode in ("RGBA", "LA") and im.getchannel("A").getextrema()[0] < 255
            print(f"{f}: {im.size[0]}x{im.size[1]} mode={im.mode} transparent_pixels={alpha}")
    elif a.cmd == "palette":
        im = Image.open(a.img).convert("RGBA"); im.thumbnail((400, 400))
        px = [q[:3] for q in im.getdata() if q[3] > 250]
        q = Image.new("RGB", (len(px), 1)); q.putdata(px)
        pal = q.quantize(colors=a.n, method=Image.MEDIANCUT).convert("RGB")
        counts = sorted(pal.getcolors(), reverse=True)
        for cnt, rgb in counts:
            print("#%02x%02x%02x  %4.1f%%" % (*rgb, 100 * cnt / len(px)))
    elif a.cmd == "device":
        im = Image.open(a.img).convert("RGBA"); im = im.resize((a.width, round(a.width * im.height / im.width)), Image.LANCZOS); im.save(a.out)
        print(f"{a.out}: {im.size}  (device-space scale vs original = {a.width/Image.open(a.img).width:.4f})")
    elif a.cmd == "grid":
        im = Image.open(a.img).convert("RGBA"); im = im.resize((a.width, round(a.width * im.height / im.width)), Image.LANCZOS)
        bg = Image.new("RGBA", im.size, (20, 20, 20, 255)); bg.alpha_composite(im); dr = ImageDraw.Draw(bg)
        try:
            from PIL import ImageFont; f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
        except Exception:
            f = None
        for x in range(0, bg.width, a.step):
            dr.line([(x, 0), (x, bg.height)], fill=(255, 60, 60, 200) if x % (a.step * 5) == 0 else (255, 255, 0, 110), width=2)
            dr.text((x + 4, 4), str(x), fill=(255, 255, 0, 255), font=f)
        for y in range(0, bg.height, a.step):
            dr.line([(0, y), (bg.width, y)], fill=(255, 60, 60, 200) if y % (a.step * 5) == 0 else (255, 255, 0, 110), width=2)
            dr.text((4, y + 4), str(y), fill=(0, 255, 255, 255), font=f)
        bg.convert("RGB").save(a.out); print(f"{a.out}: {bg.size}  (coordinates are device px at width={a.width})")
    elif a.cmd == "crop":
        x0, y0, x1, y1 = [int(v) for v in a.box.split(",")]; k = a.inset
        im = Image.open(a.img).convert("RGBA").crop((x0 + k, y0 + k, x1 - k, y1 - k))
        if a.shape != "none":
            m = Image.new("L", im.size, 0); dr = ImageDraw.Draw(m); box = (0, 0, im.width - 1, im.height - 1)
            dr.ellipse(box, fill=255) if a.shape == "circle" else dr.rounded_rectangle(box, radius=a.radius, fill=255); im.putalpha(m)
        im.save(a.out); print(f"{a.out}: {im.size}")

if __name__ == "__main__":
    main()
