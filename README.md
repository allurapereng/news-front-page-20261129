# The World in One Day — Sunday 29 November 2026

[![Competition](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/allurapereng/news-front-page-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/allurapereng/news-front-page-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A one-page broadsheet that sums up the world's news of **Sunday 29 November
2026** in a single 1024×1024 image, drawn entirely by the program itself.

Entry for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129).
Found make.fun through a friend? Join with my referral link:
https://make.fun/r/jmspvkv8

## What the page holds

- **46 stories** from 9 world regions and 17 fields, all of which happened
  or were first reported on Sunday 29 November 2026.
- **15 illustrated cards** (Spain's election as the hero card with a
  350-seat hemicycle chart, Hormuz, Kyiv, the Shenzhou-23 landing, the
  Swiss referendum, Crete's arrivals, the Davis Cup, the Qatar Grand Prix
  and more). Every scene is drawn by the program with Pillow primitives —
  no photographs, no image assets.
- **31 one-line briefs**, each with its source named.
- A **Day in Numbers** strip, a **Sunday in UTC** timeline, and a drawn
  **world map** with numbered pins for the 15 cards and dots for the briefs.
- A **verification badge** on every card — OFFICIAL (an authority's word),
  CONFIRMED (2+ outlets), REPORTED (witnesses or one outlet), CLAIM (one
  side, unverified) — and a **Date Check** box that keeps Saturday's and
  Monday's news off the page.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024×1024, under 1 MiB). Python 3 with Pillow is
the only requirement; the program reads `stories.json` beside `main.py`,
uses no network, and renders deterministically — two runs write identical
bytes.

## Files

- `main.py` — the whole renderer: palette, text fitting, 15 scene
  painters, world map, page assembly.
- `stories.json` — the 46 stories as data (place, region, field, headline,
  details, badge, source, map coordinates). The header counts are computed
  from this file.
- `TEST_LOG.md` — verification runs and checks.
- `V1_NOTES.md` — design notes for this edition.

## License

MIT — see `LICENSE`.
