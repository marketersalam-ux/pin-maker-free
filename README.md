# Batch Pin Maker (free edition)

One layout template, your brand colours, a CSV in, ten pins out in about a
minute. Free, open source, no account, no upload, nothing to install beyond
Pillow.

## What it does

You give it a CSV of things you want to pin — title, subtitle, link, price,
and an optional cover image — and it makes a branded 1000x1500 Pinterest pin
for each row, plus a `pins-output.csv` with the pin title, description and
link for each one, ready to paste into Pinterest.

Each pin is one layout: your cover image blurred and darkened as the
background, the cover fitted on top, and a white panel at the bottom with the
title (up to three lines), the subtitle, and a price, brand and domain line.
Rows without an image get a plain pin in your brand colour with your brand
name on it.

## Why I built it

I run a small store and I needed pins for every product, every day, without
spending the morning in a design tool. I wrote the script that makes my own
pins, and this is that script with one template in it.

The numbers from my own account, so you know what it actually did: 24 pins
made with this script between 18 November and 5 December 2026, and monthly
views went from 566 on 25 November to 9,900 on 29 November, 23,100 on
3 December, and 37,200 on 6 December, with 0 followers the whole time.
Views are not clicks and not sales — nothing has sold from a pin yet — but
the pins are the reason the account gets seen at all.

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
The sample run makes 10 pins in about a second and a half.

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
no colour per pin. A full set with 6 to 8 templates would only get built if
50 people ask for it.

## If something goes wrong

- Title too long: it is cut to three lines, with an ellipsis on the third.
  Shorten the title in the CSV if the cut loses the point.
- `FileNotFoundError` on an image: check the path in the `image` column is
  relative to the folder you run the script from.
- `pip install Pillow` fails: run `pip install --upgrade pip` and try again.
- Pins look washed out: the background is your cover image blurred and
  darkened. A very light cover makes a light background. Use a darker cover
  or a darker `dark` colour in `config.json`.

## Licence

MIT. Use it for your own pins, your own store, whatever you like.
