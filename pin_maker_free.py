#!/usr/bin/env python3
"""Batch Pin Maker — free single-template edition.

Turns a CSV of titles + links into branded 1000x1500 Pinterest pins, ten at
a time, in about a minute. One layout template, your colours and brand name,
plus a matching CSV of pin titles and descriptions ready to upload.

CSV columns: title (required), subtitle, link, price, image
  title    - the text on the pin, and the pin title (cut to 100 chars)
  subtitle - one short line under the title on the pin (optional)
  link     - where the pin points (optional)
  price    - e.g. 3.99 — shown on the pin as $3.99 (optional)
  image    - path to a cover or product image; leave blank for a plain
             brand-colour pin with no image

Config (config.json): brand name, colours, fonts, optional logo path.
Fonts: the script looks for the fonts in config.json first, then for
DejaVu Sans Bold, Liberation Sans Bold and Arial in their usual places,
then falls back to Pillow's built-in font.

Usage:
  python3 pin_maker_free.py --csv sample-pins.csv --config config.json --out out

Needs Pillow only:  pip install Pillow
Python 3.10 or newer.
"""
import argparse
import csv
import json
import os
import re
import sys
import time

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1000, 1500

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
FONT_CANDIDATES_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/Library/Fonts/Arial.ttf",
]


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def find_font(configured, candidates):
    for path in [configured] + candidates:
        if path and os.path.exists(path):
            return path
    return None


def load_font(configured, candidates, size):
    path = find_font(configured, candidates)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "pin"


def wrap(draw, text, font, maxw, limit=3):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > limit:
        lines = lines[:limit]
        last = lines[-1]
        while draw.textlength(last + "...", font=font) > maxw and len(last) > 1:
            last = last[:-1]
        lines[-1] = last + "..."
    return lines


def build_pin(row, cfg, fonts, out_dir):
    title = row["title"].strip()
    subtitle = (row.get("subtitle") or "").strip()
    link = (row.get("link") or "").strip()
    price = (row.get("price") or "").strip()
    image_path = (row.get("image") or "").strip()

    accent = hex_to_rgb(cfg.get("accent", "#0F766E"))
    dark = hex_to_rgb(cfg.get("dark", "#12142A"))
    brand = cfg.get("brand", "My Shop")

    canvas = Image.new("RGB", (W, H), accent)
    cover = None
    if image_path and os.path.exists(image_path):
        cover = Image.open(image_path).convert("RGB")
        bg = cover.copy()
        bg.thumbnail((W * 2, H * 2))
        scale = max(W / bg.width, H / bg.height)
        bg = bg.resize((int(bg.width * scale) + 2, int(bg.height * scale) + 2))
        x = (bg.width - W) // 2
        y = (bg.height - H) // 2
        bg = bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(28))
        overlay = Image.new("RGB", (W, H), dark)
        canvas = Image.blend(bg, overlay, 0.35)

    draw = ImageDraw.Draw(canvas)

    if cover is not None:
        fg = cover.copy()
        fg.thumbnail((860, 1000))
        fx = (W - fg.width) // 2
        fy = 64 + max(0, (1000 - fg.height) // 2)
        shadow = Image.new("RGBA", (fg.width + 24, fg.height + 24), (0, 0, 0, 160))
        canvas.paste(shadow, (fx - 8, fy + 6), shadow)
        canvas.paste(fg, (fx, fy))
    else:
        title_font_big = load_font(
            cfg.get("title_font"), FONT_CANDIDATES_BOLD, 120)
        brand_lines = wrap(draw, brand, title_font_big, 860, limit=2)
        ty = 420
        for line in brand_lines:
            w = draw.textlength(line, font=title_font_big)
            draw.text(((W - w) / 2, ty), line, font=title_font_big,
                      fill=(255, 255, 255))
            ty += 140
        rule_font = load_font(cfg.get("body_font"), FONT_CANDIDATES_REG, 40)
        tag = cfg.get("tagline", "")
        if tag:
            w = draw.textlength(tag, font=rule_font)
            draw.text(((W - w) / 2, ty + 20), tag, font=rule_font,
                      fill=(255, 255, 255))

    panel_y = 1148
    panel = Image.new("RGB", (W, H - panel_y), (255, 255, 255))
    canvas.paste(panel, (0, panel_y))
    draw = ImageDraw.Draw(canvas)

    title_font = fonts["title"]
    lines = wrap(draw, title, title_font, 880, limit=3)
    ty = panel_y + 34
    for line in lines:
        w = draw.textlength(line, font=title_font)
        draw.text(((W - w) / 2, ty), line, font=title_font, fill=(20, 24, 40))
        ty += 62

    if subtitle:
        sub_font = fonts["body"]
        sub_lines = wrap(draw, subtitle, sub_font, 880, limit=1)
        for line in sub_lines:
            w = draw.textlength(line, font=sub_font)
            draw.text(((W - w) / 2, ty + 6), line, font=sub_font,
                      fill=(90, 96, 115))

    bottom_font = fonts["body"]
    bits = []
    if price:
        try:
            bits.append("$%.2f" % float(price))
        except ValueError:
            bits.append(price)
    bits.append(brand)
    if link:
        domain = re.sub(r"^https?://", "", link).split("/")[0]
        bits.append(domain)
    bottom = "  •  ".join(bits)
    w = draw.textlength(bottom, font=bottom_font)
    draw.text(((W - w) / 2, 1412), bottom, font=bottom_font,
              fill=(90, 96, 115))

    slug = slugify(title)
    out_path = os.path.join(out_dir, slug + ".jpg")
    n = 1
    while os.path.exists(out_path):
        n += 1
        out_path = os.path.join(out_dir, "%s-%d.jpg" % (slug, n))
    canvas.save(out_path, quality=90)
    return out_path


def pin_description(row, cfg):
    parts = []
    if (row.get("subtitle") or "").strip():
        parts.append(row["subtitle"].strip())
    brand = cfg.get("brand", "")
    price = (row.get("price") or "").strip()
    if price:
        try:
            parts.append("Just $%.2f, one payment, yours forever." % float(price))
        except ValueError:
            pass
    if brand:
        parts.append("From %s." % brand)
    if (row.get("link") or "").strip():
        parts.append("Get it here: %s" % row["link"].strip())
    desc = " ".join(parts)
    return desc[:500]


def main():
    ap = argparse.ArgumentParser(description="Batch Pin Maker (free edition)")
    ap.add_argument("--csv", default="sample-pins.csv")
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--out", default="out")
    args = ap.parse_args()

    cfg = {}
    if os.path.exists(args.config):
        cfg = json.load(open(args.config))
    else:
        print("No %s found, using defaults." % args.config)

    fonts = {
        "title": load_font(cfg.get("title_font"), FONT_CANDIDATES_BOLD, 50),
        "body": load_font(cfg.get("body_font"), FONT_CANDIDATES_REG, 33),
    }
    if not find_font(cfg.get("title_font"), FONT_CANDIDATES_BOLD):
        print("Note: no bold TrueType font found, using Pillow's built-in "
              "font. Point title_font in config.json at a .ttf for big text.")

    os.makedirs(args.out, exist_ok=True)
    start = time.time()
    rows_out = []
    built = 0
    with open(args.csv, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            if not (row.get("title") or "").strip():
                continue
            path = build_pin(row, cfg, fonts, args.out)
            rows_out.append({
                "image": os.path.basename(path),
                "pin_title": row["title"].strip()[:100],
                "pin_description": pin_description(row, cfg),
                "link": (row.get("link") or "").strip(),
            })
            built += 1
            print("built", os.path.basename(path))

    out_csv = os.path.join(args.out, "pins-output.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["image", "pin_title", "pin_description", "link"])
        writer.writeheader()
        writer.writerows(rows_out)

    elapsed = time.time() - start
    print("Done: %d pins in %.1fs -> %s" % (built, elapsed, args.out))
    print("Upload sheet: %s" % out_csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
