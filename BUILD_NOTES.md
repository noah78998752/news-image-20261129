# Build notes — news-image-20261129

Bounty: "Sum up 29 November's world news in one image" — https://make.fun/bounty/news-image-20261129
Prize: $100 total, 1st $20, 50 places paid ($20 / $12 / $6 / $2 ×7 / $1.20 ×40).
Deadline: 2026-12-01 08:00 Beijing (Tue, Dec 1, 2026, 00:00 UTC).
Entry fee: none. Submissions at last check (2026-11-29 ~19:29 Beijing): ~5,689.
Status: **Built locally only. NOT submitted. No payment made.**

## Requirements (from the bounty page + /api/competitions/news-image-20261129/requirements)
- Program writes one image to `/output/entry.png`; image is a whole PNG or JPEG,
  at most 1 MiB and 1024×1024 px.
- No network; the program runs twice and both runs must write the same bytes.
- Deliverables for a real submission: a public GitHub repo (created after the
  competition opened, OSI-approved licence) with the program at `main.py`
  (Python 3.13) in its root, plus the AI coding-agent transcript bundle.
- AI judge (no news feed) compares images two at a time and ranks by win rate;
  the 50 best share $100. At most 10 submissions a day, 20 in all.

## v2 redo (2026-11-29 ~21:40 Beijing) — Noah's feedback, and he was right

The v1 image really did overflow: body text ran past the bottom edge
of its cards (Spain, Pakistan, Afghanistan). The v1 notes claimed "no
clipping" — that visual check was wrong. v2 is a from-scratch rewrite
of `main.py`, same 7 stories and facts, no new stories invented.

### Broadsheet references copied (not a generic card grid)
- **NYT / FT / Guardian / Bloomberg front-page grammar:** serif
  nameplate masthead ("The World Today", Liberation Serif Bold) with
  a dateline row above it and a thick-over-thin double rule below;
  large lead headline with an italic deck and a two-column body;
  a "THE WORLD" section header with rules; secondary stories in
  three columns separated by vertical rules, each with a red
  small-caps kicker, serif headline and serif body; a sources footer
  under a heavy rule.
- **Lead image-block:** no photos exist, so the lead's right third
  is a large typographic panel — navy block, "SPAIN / VOTES" in
  74pt serif, then the election numbers (350 deputies, 209
  senators, PP first in polls, Vox may hold the balance).
- Type: Liberation Serif Bold (headlines), Liberation Serif
  Regular (bodies), Liberation Serif Italic (deck), DejaVu Sans
  Bold (kickers/labels, small caps style).

### How the overflow bug was fixed
- Every text block is **measured with Pillow `textbbox` before
  drawing**. Each story gets a fixed box; text is wrapped to the
  box width, then the font shrinks step by step until the wrapped
  block fits the box height; only if it still does not fit at the
  minimum size is the copy trimmed with an ellipsis.
- A programmatic guard collects every drawn line's `textbbox` and
  asserts it lies inside its box (2px tolerance); `main.py` raises
  `AssertionError("TEXT OVERFLOW: ...")` instead of silently
  overflowing. This caught a real bug during the rewrite (the
  guard's own vertical padding made 30px kicker boxes unfittable),
  which was fixed by reducing the block padding to 3px vertical.
- Lead body is two measured columns with the same shrink-until-fits
  loop; the panel stat rows put number and label on one baseline so
  rows cannot overlap.

## How the image was generated (v2)
- Program: `main.py` (Python + Pillow only, no network, no API calls).
  News data is embedded in the script; it draws the 1024×1024
  broadsheet front page described above. Run with `python3 main.py`
  in this directory.
- Fonts: Liberation Serif (Bold/Regular/Italic) + DejaVu Sans Bold
  (system fonts), no downloaded assets.

## Verification (v2, 2026-11-29 ~21:40 Beijing)
- Ran `python3 main.py` twice: identical SHA-256 both times —
  `91aeabaaa2522848e5bc6380a9d4ad81a70b658fe97d944e589ea13115abc937`
- Output: `entry.png`, 1024×1024 px, PNG, RGB, 139,206 bytes (< 1 MiB) ✓
- Guard: no `AssertionError`, no overflow violations on either run.
- Visual check: read `entry.png` back — masthead straight, double
  rule clean, lead headline/deck/body all inside their areas, the
  "SPAIN VOTES" panel complete with all four stat rows, all six
  secondary headlines and bodies inside their columns with no text
  crossing a rule or border, footer legible, Mike Love date wording
  ("died Sat 28 Nov, announced Sun 29 Nov") intact.
- Caveat: local Python is 3.12.3 / Pillow 10.2.0; the bounty specifies
  Python 3.13. The program uses only stdlib + Pillow, so it should run on
  3.13, but it has not been run under 3.13 here.

## News items included (all reported on Sunday 29 November 2026)
News researched 2026-11-29 via web search (news vertical); dates checked
against the 29 Nov day pages, not the 28 Nov edition.

1. **Spain — snap election** (lead). Spaniards voted Sunday for 350 deputies
   and 209 senators; polls put the conservative People's Party first, Socialists
   second; far-right Vox may hold the balance of power.
   Sources: https://oneturn.news/day/2026-11-29/ ;
   https://foxnews.com/world/spains-right-eyes-election-victory-end-socialist-pm-sanchezs-eight-year-rule
2. **Pakistan sends troops to Saudi Arabia.** Deployed under defence
   cooperation as Houthi attacks on Riyadh intensify.
   Sources: https://en.yenisafak.com/world ; https://oneturn.news/day/2026-11-29/
3. **Ukraine.** Russia said it shot down 1,246 Ukrainian drones overnight
   (one of the highest counts of the war); Russian strikes killed at least
   10 civilians, seven in Nizhyn.
   Sources: https://oneturn.news/day/2026-11-29/ ; https://inshorts.com/en/tags/world
4. **Afghanistan, Kunar.** Explosion near a school in Asadabad killed
   10 students and wounded about 110 people.
   Source: https://oneturn.news/day/2026-11-29/
5. **Duterte's ICC trial begins.** Former Philippine president Rodrigo
   Duterte's trial opened at the International Criminal Court in The Hague.
   Source: https://oneturn.news/day/2026-11-29/
6. **Myanmar.** Military airstrikes killed more than 60 people, including
   guests at a wedding.
   Source: https://oneturn.news/day/2026-11-29/
7. **Mike Love dies at 85.** Beach Boys co-founder; died Saturday 28 Nov,
   death announced Sunday 29 Nov — the image and footer say this explicitly
   so the date is not mis-stated.
   Sources: https://www.reuters.com/business/media-telecom/mike-love-beach-boys-vocalist-classic-hits-endless-summer-dies-85-2026-11-29/ ;
   https://www.cnn.com/2026/11/29/entertainment/mike-love-beach-boys-dies-hnk

Items deliberately left out (also in the 29 Nov news, but 7 was the legible
limit): Taiwan local elections (opposition held Taipei mayoralty), Albania
protests in Tirana, Putin commissioning a nuclear-powered submarine,
Iran/US messages via Qatar and Pakistan, the Strait of Hormuz tanker incidents.

## v3 redo (2026-11-29 ~22:30 Beijing) — Noah's feedback: v2 was well laid out but too ordinary, no memorable hook

v3 is a from-scratch rewrite of `main.py`, same 7 stories and facts, no new stories invented. The composition is completely different, not a recolour of v2.

### Concept: bold magazine-cover poster
- **References:** The Economist cover / TIME cover / Swiss poster — one dominant visual idea, type as the image.
- **Hero (top two-thirds, full-bleed Economist red #e3120b):** a giant white serif "29" (Liberation Serif Bold, ~480pt, filling the left half) next to "SPAIN / VOTES" in massive white serif type on the right; an italic deck line across the full width ("Far right in reach of power as polls put the People's Party first"); then the election numbers as oversized numerals in a row — 350 DEPUTIES ELECTED / 209 SENATORS ELECTED / PP FIRST IN THE POLLS / VOX MAY HOLD THE BALANCE. Committed to red-on-off-white with white type, not black-on-red.
- **Ticker strip (bottom third):** six colour-coded blocks (navy, black, red, deep green, amber, plum), 2 rows x 3. Each block: a huge ghost number (01–06) in a lighter tint of the block colour, a small-caps kicker top-right, and a one-line headline in bold white serif (max 2 lines). No small grey body text anywhere — the whole image reads as a poster from 3 metres away.
- **Footer:** sources line + the exact Mike Love date wording ("died Sat 28 Nov, announced Sun 29 Nov").

### Overflow discipline (kept from v2, plus one real fix)
- Same as v2: every text block measured with Pillow `textbbox` before drawing, wrap to box width, auto-shrink font until it fits, ellipsis trim only as a last resort, guard asserts every drawn line's bbox inside its box and raises `AssertionError("TEXT OVERFLOW: …")`.
- The guard caught a real bug in v3: at ~480pt the serif glyphs' visible top sits ~110px below the font anchor, so the first "29" render was flagged as overflowing its box even though the width fit. Fixed `draw_single` to align by the glyphs' real bbox (measure at the origin, shift so the bbox top meets the box top) instead of trusting the anchor.
- New helper `draw_single` for one-line display type: shrink until the single line fits the box exactly (width and real glyph height), ellipsis trim only as a last resort.

## Verification (v3, 2026-11-29 ~22:30 Beijing)
- Ran `python3 main.py` twice: identical SHA-256 both times —
  `2d9bc6726b3201a3f60986fcbd67bdf28a51ff6edc6ef9ae91c22dd899be8a11`
- Output: `entry.png`, 1024×1024 px, PNG, RGB, 116,075 bytes (< 1 MiB) ✓
- Guard: no `AssertionError`, no overflow violations on either run (after the draw_single bbox fix above).
- Visual check: read `entry.png` back — at a glance it is a cover/poster, not a newspaper page: the giant "29" and "SPAIN VOTES" dominate the red block, deck and all four stat numerals/labels inside the block, all six ticker headlines inside their colour blocks with nothing crossing a border, ghost numbers and kickers legible, footer legible, Mike Love date wording intact.
- Caveat: local Python is 3.12.3 / Pillow 10.2.0; the bounty specifies Python 3.13. The program uses only stdlib + Pillow, so it should run on 3.13, but it has not been run under 3.13 here.

## v4 density redo (2026-11-29 ~22:32 Beijing) — Noah's feedback: v3's look was right, but information density dropped (v2 had a body under every headline, v3 only one-line headlines)

v4 keeps v3's composition and colours exactly — full-bleed red hero, giant "29" + "SPAIN VOTES", six colour blocks — and restores density inside that poster, not by going back to a newspaper page:
- **Lead deck, two columns:** the hero now carries the full election detail — left column: Spaniards voted Sunday for 350 deputies and 209 senators, polls put the conservative People's Party first; right column: Socialists second, far-right Vox may hold the balance of power and enter government for the first time. (v3 had a single slogan deck line.)
- **A deck under every ticker headline:** each of the six blocks now has a short 2–3 line deck in light serif (one tight sentence, numbers included): Pakistan — army deployed under defence cooperation as Houthi attacks on Riyadh intensify; Ukraine — one of the highest overnight intercept counts, strikes killed at least 10 civilians, seven in Nizhyn; Afghanistan — explosion near a school in Asadabad, Kunar, killed 10 students, wounded about 110; Duterte — former president's trial opened at the ICC in The Hague; Myanmar — airstrikes killed more than 60, including wedding guests; Mike Love — co-wrote 'Surfin' USA' and 'California Girls', died Sat 28 Nov, announced Sun 29 Nov (wording kept exact).
- **"AT A GLANCE" strip:** a thin strip between hero and ticker — "1,246 DRONES • 10 KILLED, ~110 WOUNDED • 60+ KILLED • TRIAL OPENS IN THE HAGUE • DIES AT 85" — so the day's key numbers are visible without reading any block.
- **Room made by compressing the hero** (672 → 580px: smaller "29"/headline boxes, tighter stats row), not by shrinking the ticker blocks — blocks are taller in v4 (148px vs 116px) to hold headline + deck.
- Overflow discipline unchanged: every block measured with Pillow `textbbox`, auto-shrink, ellipsis only as last resort, guard raises `AssertionError` instead of overflowing.

## Verification (v4, 2026-11-29 ~22:32 Beijing)
- Ran `python3 main.py` twice: identical SHA-256 both times —
  `efa51f50963bbd1a8051695f24f167edb718d72c4f65ad589fc38b604bf1b4d6`
- Output: `entry.png`, 1024×1024 px, PNG, RGB, 150,348 bytes (< 1 MiB) ✓
- Guard: no `AssertionError`, no overflow violations on either run.
- Visual check: read `entry.png` back — still reads as a bold poster at a glance (giant "29", "SPAIN VOTES", red hero); every headline AND deck sits inside its colour block, AT A GLANCE strip legible, footer legible, nothing clipped, cut off, or crossing a border; a reader now learns the actual news (who, where, numbers) from the image alone.
- Caveat: local Python is 3.12.3 / Pillow 10.2.0; the bounty specifies Python 3.13. The program uses only stdlib + Pillow, so it should run on 3.13, but it has not been run under 3.13 here.

## v5 polish (2026-11-29 ~23:15 Beijing) — Noah's feedback: v4's big colour blocks and first-glance impact are good, but make it slightly more restrained — just a little — and more refined/premium; typography counts

v5 keeps v4's layout, composition and all 7 stories/facts exactly — same hero, same AT A GLANCE strip, same six blocks, same density. Only small careful adjustments:

- **Colour, muted a little:** hero red #e3120b (bright Economist red) → wine red #a81e22, deeper and calmer; the six ticker blocks desaturated ~25% — navy (18,40,75)→(28,46,72), black→soft black (32,32,34), red (185,28,28)→(150,32,32), green (20,83,45)→(32,74,52), amber (180,83,9)→(158,84,32), plum (76,29,149)→(84,44,128); ghost numbers, kicker cream and deck off-white softened to match. No neon left.
- **"29", smaller and lower:** 480pt start → 410pt start (~12% smaller), box top 62 → 72, so it breathes under the masthead rule and its base sits closer to the SPAIN/VOTES baseline (the v4 nit where it sat slightly high).
- **Typography, the main refinement:** serif switched Liberation Serif (Times clone, clunky at display size) → **Noto Serif** (Bold/Regular/Italic, checked installed on this system — finer contrast, better italics); sans labels switched DejaVu Sans → **Noto Sans** (Bold/Medium/Regular, cleaner and less wide). Kickers and masthead/stat labels are now drawn character-by-character with real letter-spacing (new `draw_tracked` helper, 1.0–1.5px tracking) and kickers dropped 13pt → 12pt Medium — a small-caps feel instead of shouting bold. Headline leading tightened 1.12 → 1.10; deck leading loosened 1.18 → 1.30 (lead deck 1.25 → 1.32).
- **Baseline alignment:** new `draw_baseline_row` helper draws the AT A GLANCE label and strip on one shared baseline (each segment placed at baseline − ascent, via `getmetrics()`); in v4 they sat a few px apart. Heavy 2px rules thinned to 1px (masthead rule, deck rule, footer rule); masthead moved down 4px for more air.
- **Real bug the font switch exposed:** Noto Serif's cap top sits well below its font anchor, so the first v5 run's guard flagged 4 overflows (SPAIN + three ticker headlines) that Liberation never triggered. Fixed `draw_block` to align every line by its glyphs' real bbox top (the trick `draw_single` already used) instead of trusting the anchor — the guard did its job, nothing was shipped overflowing.

## Verification (v5, 2026-11-29 ~23:15 Beijing)
- Ran `python3 main.py` twice: identical SHA-256 both times —
  `6dfe624273f9151b5c4af3cda533bc2e74c73906bc39402f7b384e52d51ae741`
- Output: `entry.png`, 1024×1024 px, PNG, RGB, ~165 KB (< 1 MiB) ✓
- Guard: no `AssertionError`, no overflow violations on either run (after the draw_block bbox-top fix above).
- Visual check: read `entry.png` back and compared with v4 — same bold poster at a glance (giant "29", "SPAIN VOTES", red hero, six colour blocks, same density), but calmer up close: wine red, muted blocks, finer Noto Serif, tracked small-caps kickers, AT A GLANCE on one baseline, thinner rules; every headline and deck inside its block, nothing clipped, cut off, or crossing a border; Mike Love date wording intact.
- Caveat: local Python is 3.12.3 / Pillow 10.2.0; the bounty specifies Python 3.13. The program uses only stdlib + Pillow, so it should run on 3.13, but it has not been run under 3.13 here.

## Still missing before submission (do NOT submit until Noah decides)
1. A public GitHub repo in Noah's name, created after the competition opened,
   with an OSI-approved licence and `main.py` at its root.
2. A Solana wallet (payout wallet / account for make.fun sign-in).
3. Noah's personal confirmation that he is not a US tax resident
   (claim/clearance requirement).
4. The transcript bundle of the agent sessions that built the entry
   (`node cli/makefun.mjs bundle`) — the build sessions for this entry need
   to be bundled at submission time; a handed-over session takes no paid
   place by default, so check the harness/bundle route before submitting.
5. Re-run `main.py` under Python 3.13 if possible, and confirm the entry
   still writes identical bytes twice in the submission sandbox.
