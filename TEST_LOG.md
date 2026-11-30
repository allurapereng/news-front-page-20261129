# TEST LOG — news-image-20261129 (v1)

Program: `main.py` + `stories.json` (Python 3 + Pillow, no network, no
image assets — every scene is drawn by the program).

## Runs

| Check | Result |
|---|---|
| Run 1 `MAKEFUN_OUTPUT_DIR=. python3 main.py` (in build/) | OK — prints `stories=46 regions=9 fields=17` |
| Run 2 `MAKEFUN_OUTPUT_DIR=/tmp/ni29b python3 main.py` | OK — same counts line |
| Byte-identical | YES — md5 `b7c8c2e753de47850d6620727af556cc` for both runs |
| Dimensions | 1024 × 1024 px |
| File size | 764,148 bytes (limit 1,048,576) |
| Format | PNG (gate reads format from first bytes; name is entry.png) |

## Content checks (against the verified brief)

- 46 stories: 15 illustrated cards (1–15) + 31 briefs (16–46), numbering
  continuous, every brief carrying its source in parentheses.
- Header counts are computed from stories.json at render time:
  46 stories · 9 regions · 17 fields · 15 drawn scenes.
- Hero card (Spain): seat bar PP+UPN 134 / Vox 52 / Others 48 / PSOE 116,
  majority tick at 176, hemicycle labelled 186/350, WHY IT MATTERS line,
  99.7% counted, turnout over 79%, Congress 23 Dec.
- Day in Numbers: 186 of 350 · 3 tankers · 140 drones / 101 downed ·
  11 miners · 5,280 flights · 4th Davis Cup in a row.
- Timeline stops: 11:00 Swiss polls shut · 13:00 OPEC+ talks open ·
  15:47 Cygnus lifts off · 19:00 Spain's polls close · 21:21 Shenzhou
  lands · ≈22:00 Italy win Davis Cup.
- Every card carries its badge chip (OFFICIAL / CONFIRMED / REPORTED /
  CLAIM; Quito also PARTIAL COUNT) and a source line.
- Date Check box lists the Sat 28 and Mon 30 items from the brief, plus
  the badge legend and the "All scenes are drawings" line.

## Legibility check

Rendered a 300×300 downscale and inspected it, plus full-size crops of
the header/timeline/hero row, the card rows, the wide cards, the ALSO
block and the footer. At 300 px the date, the six stats, the hero
headline and the card headlines stay readable; no text overflows its
card; no two labels collide (the 21:21 / ≈22:00 timeline pair is split
above/below the axis).

## Fixes during the build (all verified in the final render)

1. PIL line widths must be ints — the scale helper now rounds.
2. Colour constant renamed so it no longer collides with the map's
   polygon list name.
3. Hero card restructured after the first render: WHY line moved under
   the headline, seat legend set as a 2×2 grid, detail tightened so the
   source line clears it.
4. Timeline labels moved to two tiers above the axis; the last stop
   (≈22:00) sits below the axis to clear the 21:21 stop.
5. Hemicycle "186 / 350" given a clean backing plate.
6. Map pins shrunk slightly so clustered pins stay separable.
