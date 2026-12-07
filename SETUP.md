# Batch Pin Maker (free edition) — setup

One layout template, your brand colours, a CSV in, ten pins out in about a
minute. Tested on a clean machine: fresh Python venv, only Pillow installed,
10 pins from `sample-pins.csv` in 1.5 seconds.

## What you need

- Python 3.10 or newer
- Pillow (the only dependency)

## Install

```bash
python3 -m venv pin-env
source pin-env/bin/activate        # on Windows: pin-env\Scripts\activate
pip install Pillow
```

## Run it

```bash
python3 pin_maker_free.py --csv sample-pins.csv --config config.json --out out
```

You get one 1000x1500 JPG per row, plus `out/pins-output.csv` with the pin
title, description and link for each one, ready to paste into Pinterest.

## Your own pins

1. Copy `sample-pins.csv` and replace the rows with your own. Columns:
   `title` (required), `subtitle`, `link`, `price`, `image`.
   The `image` column is a path to a cover or product image. Leave it blank
   and you get a plain pin in your brand colour with your brand name on it.
2. Edit `config.json`: your brand name, your accent colour, your dark colour,
   and a tagline. Colours are hex, like `#0F766E`.
3. Run the command again with your CSV.

## Fonts

The script looks for the fonts in `config.json` first, then for DejaVu Sans
Bold, Liberation Sans Bold and Arial in their usual places. On most Linux
systems DejaVu is already there. On Mac or Windows, point `title_font` and
`body_font` at any `.ttf` file on your machine. If it finds no TrueType font
at all, it falls back to Pillow's small built-in font and tells you.

## What the free version does not do

One template only. No logo image (the brand name is text), no extra layouts,
no colour per pin. The full set, if it ever gets built, would add 6 to 8
templates with your colours, fonts and logo. That only happens if 50 people
ask for it. See `WAITLIST-PLAN.md`.

## If something goes wrong

- Title too long: it is cut to three lines, with an ellipsis on the third.
  Shorten the title in the CSV if the cut loses the point.
- `FileNotFoundError` on an image: check the path in the `image` column is
  relative to the folder you run the script from.
- `pip install Pillow` fails: run `pip install --upgrade pip` and try again.
- Pins look washed out: the background is your cover image blurred and
  darkened. A very light cover makes a light background. Use a darker cover
  or a darker `dark` colour in `config.json`.
