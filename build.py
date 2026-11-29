"""Compose the entry image: 28 November 2026 world news in one picture.

Design: a broadsheet front page on cream paper. A black serif masthead
sits over a generated photograph of the El Nino floods in South
America; beneath it, the day's five biggest stories run as a ruled
list, and a black ticker band at the foot carries the smaller ones.
All copy lives in the tables below. Offline and deterministic: the
same hero always produces the same entry.png.
"""
import glob
import os
from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
MASTHEAD_H = 118
HERO_TOP = MASTHEAD_H
HERO_BOTTOM = 516
PANEL_TOP = HERO_BOTTOM
TICKER_TOP = 928

PAPER = (246, 240, 224)
INK = (18, 18, 20)
RED = (178, 34, 30)
GREY = (88, 84, 76)
RULE = (196, 188, 168)
WHITE = (250, 247, 238)

STORIES = [
    ("BLAST BESIDE AFGHAN SCHOOL KILLS 10 STUDENTS",
     "Explosion by a school in Kunar wounds 110; blast traced to a depot"),
    ("MYANMAR AIRSTRIKES KILL AT LEAST 30",
     "Junta jets hit a wedding party and a market as the civil war grinds on"),
    ("SPAIN HOLDS SNAP ELECTION ON SUNDAY",
     "Conservatives and Vox lead the polls; PM Sanchez fights to survive"),
    ("ZELENSKYY SCOLDS TRUMP OVER PUTIN",
     "Calling Putin 'my friend' is like saying it of Hitler, Kyiv says"),
    ("EL NINO FLOODS PERU AND ECUADOR",
     "Torrential rains swamp cities; an army helicopter crash kills eight"),
]

TICKER = [
    "Houthis and Saudi Arabia trade missile attacks; Riyadh intercepts one aimed at the capital",
    "Hackers breach the US Air Force Cloud One platform; Pentagon says critical systems untouched",
    "Ukraine downs a Russian drone with a laser, a first  |  WHO warns measles 'is back'",
]


def font(name, size):
    path = "/usr/share/fonts/truetype/dejavu/" + name
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def fit(draw, text, name, size, max_width):
    """Shrink the font until the text fits max_width; return (font, text)."""
    while size > 12:
        f = font(name, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 1
    return font(name, size)


def masthead(draw):
    draw.rectangle([0, 0, SIZE, MASTHEAD_H], fill=PAPER)
    f = fit(draw, "THE WORLD IN ONE PICTURE", "DejaVuSerif-Bold.ttf", 47, SIZE - 64)
    draw.text((32, 14), "THE WORLD IN ONE PICTURE", font=f, fill=INK)
    draw.rectangle([0, 74, SIZE, 79], fill=INK)
    draw.text((32, 86), "SATURDAY 28 NOVEMBER 2026",
              font=font("DejaVuSans-Bold.ttf", 24), fill=RED)
    draw.text((SIZE - 32, 86), "FIVE STORIES, ONE PAGE",
              font=font("DejaVuSans.ttf", 20), fill=GREY, anchor="ra")


def hero_band(poster, here):
    matches = sorted(glob.glob(os.path.join(here, "media-generation-hero-*.png")))
    if not matches:
        raise FileNotFoundError("no media-generation-hero-*.png next to build.py")
    hero = Image.open(matches[0]).convert("RGB")
    band_h = HERO_BOTTOM - HERO_TOP
    scale = max(SIZE / hero.width, band_h / hero.height)
    resized = hero.resize((round(hero.width * scale), round(hero.height * scale)),
                          Image.LANCZOS)
    left = (resized.width - SIZE) // 2
    top = (resized.height - band_h) // 2
    poster.paste(resized.crop((left, top, left + SIZE, top + band_h)),
                 (0, HERO_TOP))
    draw = ImageDraw.Draw(poster)
    draw.rectangle([0, HERO_BOTTOM - 30, SIZE, HERO_BOTTOM], fill=INK)
    draw.text((32, HERO_BOTTOM - 25),
              "RESCUE TEAMS WADE THROUGH FLOODWATER AFTER EL NINO RAINS",
              font=font("DejaVuSans.ttf", 17), fill=WHITE)


def story(draw, number, title, summary, top):
    draw.text((32, top), str(number),
              font=font("DejaVuSerif-Bold.ttf", 40), fill=RED)
    f = fit(draw, title, "DejaVuSans-Bold.ttf", 28, SIZE - 120)
    draw.text((84, top + 2), title, font=f, fill=INK)
    draw.text((84, top + 40), summary,
              font=font("DejaVuSans.ttf", 21), fill=GREY)
    draw.line([32, top + 74, SIZE - 32, top + 74], fill=RULE, width=1)


def panel(draw):
    draw.rectangle([0, PANEL_TOP, SIZE, TICKER_TOP], fill=PAPER)
    top = PANEL_TOP + 14
    for number, (title, summary) in enumerate(STORIES, start=1):
        story(draw, number, title, summary, top)
        top += 79


def ticker(draw):
    draw.rectangle([0, TICKER_TOP, SIZE, SIZE], fill=INK)
    y = TICKER_TOP + 13
    for line in TICKER:
        f = fit(draw, line, "DejaVuSans.ttf", 19, SIZE - 64)
        draw.text((32, y), line, font=f, fill=WHITE)
        y += 27


LIMIT = 1_048_576


def save_within_limit(poster, out):
    """Save as PNG; if it ever exceeds the contest's 1 MiB, quantize."""
    poster.save(out, format="PNG", optimize=True)
    if os.path.getsize(out) > LIMIT:
        poster.quantize(colors=256).save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    if size > LIMIT:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB limit")
    return size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    poster = Image.new("RGB", (SIZE, SIZE), PAPER)
    hero_band(poster, here)
    draw = ImageDraw.Draw(poster)
    masthead(draw)
    panel(draw)
    ticker(draw)
    out = os.path.join(here, "entry.png")
    print("wrote", out, save_within_limit(poster, out), "bytes")


if __name__ == "__main__":
    main()
