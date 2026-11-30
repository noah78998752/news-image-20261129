#!/usr/bin/env python3
"""Build the make.fun news-image-20261129 entry — v5 polish.

Deterministic, no network: news data is embedded below (researched
2026-11-29, sources in BUILD_NOTES.md). Writes one 1024x1024 PNG.
Run twice -> identical bytes. Default output: entry.png next to this
file; also writes /output/entry.png when /output exists (the bounty
sandbox path).

Concept (v3, kept): a BOLD MAGAZINE-COVER POSTER, not a newspaper page.
References: The Economist cover / TIME cover / Swiss poster.
One dominant idea fills the top: a full-bleed red block with a giant
white "29" and "SPAIN VOTES" in massive serif type, plus the election
numbers as oversized numerals. The other six stories are six
colour-coded blocks below.

v4 (kept): density restored — two-column lead deck, a deck under every
ticker headline, an "AT A GLANCE" strip with the day's key numbers.

v5 polish (Noah: v4's big colour blocks and first-glance impact are
good, but make it slightly more restrained — just a little — and more
refined/premium; typography counts): same layout, same 7 stories and
facts, only small careful adjustments —
  * hero red muted from bright Economist red #e3120b to a deeper wine
    red #a81e22; the six ticker blocks desaturated ~25% (muted navy,
    soft black, muted red/green/amber/plum — no neon);
  * giant "29" reduced ~12% (480pt -> 410pt start) and lowered a few
    px so it breathes under the masthead rule and sits closer to the
    SPAIN/VOTES baseline;
  * serif switched from Liberation Serif (Times clone, clunky at
    display size) to Noto Serif — finer, more editorial; sans labels
    switched from DejaVu Sans to Noto Sans (Medium for kickers);
  * kickers/labels smaller with wider tracking (real small-caps feel,
    drawn character by character); headline leading tightened a touch,
    deck leading loosened a touch;
  * AT A GLANCE label + strip drawn on one shared baseline (they were
    a few px off in v4); heavy 2px rules thinned to 1px; a little more
    air around the masthead.

Overflow discipline (kept from v2/v3/v4): every text block is MEASURED
with Pillow textbbox before drawing. Each block gets a fixed box; text
is wrapped to the box width, then the font shrinks step by step until
the wrapped block fits; only if it still does not fit at the minimum
size is the copy trimmed with an ellipsis. A guard asserts every drawn
line's bbox lies inside its box and raises loudly instead of
overflowing silently.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# Noto Serif is the more refined serif on this system (Liberation Serif
# is a Times clone; Noto Serif has finer contrast and better italics).
# Noto Sans replaces DejaVu Sans for labels — cleaner, less wide.
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_M = "/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf"
SANS_R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

INK = (18, 18, 18)
PAPER = (247, 243, 235)     # off-white, a touch lighter than v4
RED = (168, 30, 34)         # wine red — deeper, calmer than #e3120b
WHITE = (255, 255, 255)
CREAM = (250, 240, 220)
GREY = (105, 105, 100)

# Lead deck, two columns (full election detail, not just a slogan)
LEAD_DECK_L = ("Spaniards voted Sunday for 350 deputies and 209 "
               "senators; polls put the conservative People\u2019s "
               "Party first.")
LEAD_DECK_R = ("The Socialists were second; far-right Vox may hold "
               "the balance of power and enter government for the "
               "first time.")
STATS = [("350", "DEPUTIES ELECTED"),
         ("209", "SENATORS ELECTED"),
         ("PP FIRST", "IN THE POLLS"),
         ("VOX", "MAY HOLD THE BALANCE")]

AT_A_GLANCE = ("1,246 DRONES  \u2022  10 KILLED, ~110 WOUNDED  \u2022  "
               "60+ KILLED  \u2022  TRIAL OPENS IN THE HAGUE  \u2022  "
               "DIES AT 85")

# (number, kicker, headline, deck, block colour, ghost-number colour)
# v5: every block colour desaturated ~25% vs v4 — muted, not neon.
STORIES = [
    ("01", "MIDDLE EAST", "Pakistan sends troops to Saudi Arabia",
     "Army deployed under defence cooperation as Houthi attacks on "
     "Riyadh intensify.",
     (28, 46, 72), (58, 84, 118)),
    ("02", "UKRAINE", "Russia says 1,246 drones downed in a night",
     "One of its highest overnight intercept counts; strikes killed "
     "at least 10 civilians, seven in Nizhyn.",
     (32, 32, 34), (72, 72, 76)),
    ("03", "AFGHANISTAN", "Blast near school kills 10 students, wounds 110",
     "An explosion near a school in Asadabad, Kunar, killed 10 "
     "students and wounded about 110 people, officials said.",
     (150, 32, 32), (198, 88, 88)),
    ("04", "THE HAGUE", "Duterte\u2019s ICC trial begins",
     "Former president Rodrigo Duterte\u2019s trial opened at the "
     "International Criminal Court in The Hague.",
     (32, 74, 52), (62, 116, 84)),
    ("05", "MYANMAR", "Airstrikes kill 60+, including at a wedding",
     "Military airstrikes killed more than 60 people, including "
     "guests at a wedding.",
     (158, 84, 32), (198, 138, 62)),
    ("06", "CULTURE", "Beach Boys co-founder Mike Love dies at 85",
     "Co-wrote \u2018Surfin\u2019 USA\u2019 and \u2018California Girls\u2019; "
     "died Sat 28 Nov, announced Sun 29 Nov.",
     (84, 44, 128), (126, 88, 176)),
]

VIOLATIONS = []


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap measured with textlength; splits a lone long word."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            while draw.textlength(cur, font=fnt) > width and len(cur) > 1:
                cut = len(cur)
                while cut > 1 and draw.textlength(cur[:cut], font=fnt) > width:
                    cut -= 1
                lines.append(cur[:cut])
                cur = cur[cut:]
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, font_path, start, minimum, max_w, max_h,
             leading=1.28, max_lines=None):
    """Shrink the font until the wrapped block fits max_w x max_h.

    Returns (font, lines, line_height). If even the minimum size does
    not fit, the copy is trimmed line by line with an ellipsis until
    it does — never drawn overflowing.
    """
    for size in range(start, minimum - 1, -1):
        fnt = font(font_path, size)
        lines = wrap(draw, text, fnt, max_w)
        if max_lines is not None and len(lines) > max_lines:
            continue
        if int(size * leading) * len(lines) <= max_h:
            return fnt, lines, int(size * leading)
    fnt = font(font_path, minimum)
    lines = wrap(draw, text, fnt, max_w)
    lh = int(minimum * leading)
    allowed = max(1, max_h // lh)
    if max_lines is not None:
        allowed = min(allowed, max_lines)
    if len(lines) > allowed:
        lines = lines[:allowed]
        while lines and draw.textlength(lines[-1] + " \u2026", font=fnt) > max_w:
            if " " in lines[-1]:
                lines[-1] = lines[-1].rsplit(" ", 1)[0]
            else:
                lines[-1] = lines[-1][:-1]
            if not lines[-1]:
                break
        if lines:
            lines[-1] = lines[-1] + " \u2026"
    return fnt, lines, lh


def check_bbox(bbox, box, label):
    """Assert a drawn line's bbox lies inside its box (2px tolerance)."""
    x0, y0, x1, y1 = box
    if not (bbox[0] >= x0 - 2 and bbox[1] >= y0 - 2
            and bbox[2] <= x1 + 2 and bbox[3] <= y1 + 2):
        VIOLATIONS.append(f"{label}: bbox {bbox} outside box {box}")


def draw_block(draw, text, box, font_path, start, minimum, leading=1.28,
               max_lines=None, fill=INK, label="text", align="left"):
    """Fit text into box and draw it, recording any bbox violation."""
    x0, y0, x1, y1 = box
    pad_x, pad_y = 6, 3
    inner = (x0 + pad_x, y0 + pad_y, x1 - pad_x, y1 - pad_y)
    fnt, lines, lh = fit_text(draw, text, font_path, start, minimum,
                              inner[2] - inner[0], inner[3] - inner[1],
                              leading=leading, max_lines=max_lines)
    y = inner[1]
    for ln in lines:
        if align == "center":
            w = draw.textlength(ln, font=fnt)
            lx = inner[0] + (inner[2] - inner[0] - w) / 2
        elif align == "right":
            w = draw.textlength(ln, font=fnt)
            lx = inner[2] - w
        else:
            lx = inner[0]
        # v5: align by the glyphs' real bbox top, not the font anchor.
        # Noto Serif's cap top sits well below its anchor, so drawing at
        # the anchor pushed glyphs past the box bottom (caught by the
        # guard on the first v5 run: SPAIN + three ticker headlines).
        bbox0 = draw.textbbox((lx, y), ln, font=fnt)
        ly = y - (bbox0[1] - y)
        bbox = draw.textbbox((lx, ly), ln, font=fnt)
        check_bbox(bbox, inner, label)
        draw.text((lx, ly), ln, font=fnt, fill=fill)
        y += lh
    return y


def draw_single(draw, text, box, font_path, start, minimum, fill, label,
                align="left", leading=1.0):
    """One line, shrunk until it fits the box exactly (no wrap)."""
    x0, y0, x1, y1 = box
    pad_x, pad_y = 4, 2
    inner = (x0 + pad_x, y0 + pad_y, x1 - pad_x, y1 - pad_y)
    chosen = None
    for size in range(start, minimum - 1, -1):
        fnt = font(font_path, size)
        w = draw.textlength(text, font=fnt)
        bbox = draw.textbbox((0, 0), text, font=fnt)
        h = bbox[3] - bbox[1]
        if w <= inner[2] - inner[0] and h <= inner[3] - inner[1]:
            chosen = (fnt, size)
            break
    if chosen is None:
        fnt = font(font_path, minimum)
        txt = text
        while txt and draw.textlength(txt + "\u2026", font=fnt) > inner[2] - inner[0]:
            txt = txt[:-1]
        text = txt + "\u2026"
    else:
        fnt = chosen[0]
    bbox0 = draw.textbbox((0, 0), text, font=fnt)
    if bbox0[3] - bbox0[1] > inner[3] - inner[1] + 2:
        VIOLATIONS.append(
            f"{label}: glyph height {bbox0[3] - bbox0[1]} > box height "
            f"{inner[3] - inner[1]}")
        return fnt
    w = draw.textlength(text, font=fnt)
    if align == "center":
        lx = inner[0] + (inner[2] - inner[0] - w) / 2
    elif align == "right":
        lx = inner[2] - w
    else:
        lx = inner[0]
    ly = inner[1] - bbox0[1]
    bbox = draw.textbbox((lx, ly), text, font=fnt)
    check_bbox(bbox, inner, label)
    draw.text((lx, ly), text, font=fnt, fill=fill)
    return fnt


def tracked_width(draw, text, fnt, tracking):
    """Width of text drawn with `tracking` px between characters."""
    return (sum(draw.textlength(ch, font=fnt) for ch in text)
            + tracking * max(0, len(text) - 1))


def draw_tracked(draw, text, box, font_path, size, fill, label,
                 tracking=1.5, align="left"):
    """Draw one line with letter-spacing (small-caps feel), v5.

    Pillow has no tracking, so characters are drawn one by one. The
    whole span's bbox is still checked against the box.
    """
    x0, y0, x1, y1 = box
    fnt = font(font_path, size)
    w = tracked_width(draw, text, fnt, tracking)
    if align == "center":
        lx = x0 + (x1 - x0 - w) / 2
    elif align == "right":
        lx = x1 - w
    else:
        lx = x0
    bbox0 = draw.textbbox((0, 0), text, font=fnt)
    ly = y0 - bbox0[1]
    x = lx
    for ch in text:
        draw.text((x, ly), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    bbox = (lx, ly + bbox0[1], lx + w, ly + bbox0[3])
    check_bbox(bbox, (x0, y0, x1, y1), label)
    return fnt


def draw_baseline_row(draw, segments, x0, baseline_y, box, label):
    """Draw [(text, font, fill), ...] on ONE shared baseline, v5.

    Fixes the v4 nit where the AT A GLANCE label and strip sat a few
    px apart vertically: every segment is placed at
    baseline_y - ascent, so baselines line up exactly.
    """
    x = x0
    for text, fnt, fill in segments:
        ascent, _descent = fnt.getmetrics()
        ly = baseline_y - ascent
        bbox = draw.textbbox((x, ly), text, font=fnt)
        check_bbox(bbox, box, label)
        draw.text((x, ly), text, font=fnt, fill=fill)
        x += draw.textlength(text, font=fnt)
    return x


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Hero: full-bleed wine-red block, y 0..580 ----------------------
    HERO_H = 580
    d.rectangle([0, 0, W, HERO_H], fill=RED)

    # Top strip inside the red — a little more air than v4 (y 22, rule 60)
    draw_tracked(d, "SUNDAY, 29 NOVEMBER 2026", (36, 22, 560, 50),
                 SANS_B, 16, WHITE, "hero date", tracking=1.5)
    draw_tracked(d, "THE DAY IN ONE IMAGE", (560, 22, 988, 50),
                 SANS_B, 16, WHITE, "hero tag", tracking=1.5, align="right")
    d.line([(36, 60), (988, 60)], fill=(255, 255, 255), width=1)

    # Giant "29" — v5: ~12% smaller (410pt start) and lowered so it
    # breathes under the rule and sits closer to the SPAIN/VOTES base.
    draw_single(d, "29", (28, 72, 590, 362), SERIF_B, 410, 220,
                WHITE, "giant 29", align="left", leading=1.0)

    # "SPAIN / VOTES" — right column, massive white serif, shifted down
    # slightly for the same breathing room as the "29".
    draw_block(d, "SPAIN", (604, 78, 988, 204), SERIF_B, 128, 84,
               leading=1.0, max_lines=1, label="SPAIN", fill=WHITE)
    draw_block(d, "VOTES", (604, 206, 988, 334), SERIF_B, 128, 84,
               leading=1.0, max_lines=1, label="VOTES", fill=WHITE)

    # Lead deck, two columns — v5: leading loosened 1.25 -> 1.32
    draw_block(d, LEAD_DECK_L, (36, 372, 500, 446), SERIF_I, 20, 15,
               leading=1.32, max_lines=3, label="lead deck left", fill=CREAM)
    draw_block(d, LEAD_DECK_R, (524, 372, 988, 446), SERIF_I, 20, 15,
               leading=1.32, max_lines=3, label="lead deck right", fill=CREAM)
    d.line([(36, 458), (988, 458)], fill=(255, 255, 255), width=1)

    # Election numbers: four oversized numerals in a row
    stat_w = (988 - 36) // 4
    for i, (num, lab) in enumerate(STATS):
        x0 = 36 + i * stat_w
        x1 = x0 + stat_w - 16
        draw_single(d, num, (x0, 466, x1, 534), SERIF_B, 66, 34,
                    WHITE, f"stat {num}", align="left")
        # v5: stat labels smaller, tracked, softer pink
        draw_tracked(d, lab, (x0, 538, x1, 566), SANS_M, 13,
                     (245, 205, 195), f"stat label {lab}", tracking=1.0)

    # ---- AT A GLANCE strip (v4): one key number per story --------------
    # v5: label + strip on ONE shared baseline (v4 sat a few px apart).
    _label_fnt = font(SANS_B, 14)
    _strip_fnt = font(SANS_B, 13)
    draw_baseline_row(
        d,
        [("AT A GLANCE   ", _label_fnt, RED),
         (AT_A_GLANCE, _strip_fnt, INK)],
        36, 610, (36, 592, 988, 618), "glance strip")

    # ---- Ticker strip: six colour-coded blocks --------------------------
    draw_tracked(d, "THE WORLD  \u2022  SIX MORE STORIES", (36, 628, 700, 652),
                 SANS_B, 14, INK, "ticker label", tracking=1.0)
    draw_tracked(d, "29 NOVEMBER 2026", (700, 628, 988, 652),
                 SANS_M, 14, GREY, "ticker date", tracking=1.0, align="right")

    grid_y, row_h, gap = 656, 148, 8
    col_w = (W - 2 * gap) // 3          # 336
    for i, (num, kicker, head, deck, bg, ghost) in enumerate(STORIES):
        r, c = divmod(i, 3)
        x0 = c * (col_w + gap)
        x1 = x0 + col_w
        y0 = grid_y + r * (row_h + gap)
        y1 = y0 + row_h
        d.rectangle([x0, y0, x1, y1], fill=bg)
        # Ghost number, huge and low-contrast, top-left
        draw_single(d, num, (x0 + 2, y0 + 2, x0 + 108, y0 + 56),
                    SANS_B, 52, 30, ghost, f"ghost {num}", align="left")
        # Kicker, top-right — v5: smaller (12pt) + tracked, Medium weight
        draw_tracked(d, kicker, (x0 + 104, y0 + 10, x1 - 10, y0 + 32),
                     SANS_M, 12, (245, 225, 190), f"story{i} kicker",
                     tracking=1.2, align="right")
        # Headline, up to 2 lines — v5: leading tightened 1.12 -> 1.10
        draw_block(d, head, (x0 + 10, y0 + 52, x1 - 10, y0 + 96),
                   SERIF_B, 22, 16, leading=1.10, max_lines=2,
                   label=f"story{i} headline", fill=WHITE)
        # Deck (v4): one tight sentence — v5: leading loosened 1.18 -> 1.30
        draw_block(d, deck, (x0 + 10, y0 + 96, x1 - 10, y1 - 8),
                   SERIF_R, 14, 11, leading=1.30, max_lines=3,
                   label=f"story{i} deck", fill=(238, 236, 232))

    # ---- Footer ----------------------------------------------------------
    foot_y = grid_y + 2 * row_h + gap + 8   # 968
    d.line([(36, foot_y), (988, foot_y)], fill=(150, 148, 140), width=1)
    draw_block(d, "Sources: Reuters, AP, BBC, Fox News, OneTurn, Yeni Safak, Inshorts",
               (36, foot_y + 6, 988, foot_y + 26), SANS_R, 13, 11,
               label="footer sources", fill=GREY)
    draw_block(d, "Mike Love died Sat 28 Nov, announced Sun 29 Nov  \u2022  News checked 29 Nov 2026",
               (36, foot_y + 26, 988, foot_y + 46), SANS_R, 13, 11,
               label="footer date note", fill=GREY)

    if VIOLATIONS:
        raise AssertionError("TEXT OVERFLOW:\n" + "\n".join(VIOLATIONS))

    out_local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "entry.png")
    img.save(out_local, "PNG", optimize=True)
    if os.path.isdir("/output"):
        img.save("/output/entry.png", "PNG", optimize=True)
    print(out_local,
          hashlib.sha256(open(out_local, "rb").read()).hexdigest())


if __name__ == "__main__":
    main()
