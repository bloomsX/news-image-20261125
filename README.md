# THE WORLD TODAY — Wednesday 25 November 2026

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/bloomsX/news-image-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/bloomsX/news-image-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

Built for the [make.fun bounty "Sum up 25 November's world news in one image"](https://make.fun/bounty/news-image-20261125).

One image that sums up 25 November 2026's world news: a broadsheet-style
front page, 1024 x 1024, rendered from scratch with Pillow.

## What is on the page

- **Masthead** — THE WORLD TODAY, dated Wednesday 25 November 2026.
- **61 stories**, every one date-checked to that Wednesday. An item is
  only included when the event itself happened on 25 November, not when
  it was merely reported that day. Ten items that looked like 25 November
  news but belong to other days are listed in the DATE CHECK box at the
  foot of the page instead.
- **3 lead stories** — Trump hits 14 partners with new tariffs; Shenzhou-24
  carries Pakistan's first astronaut; Ukraine strikes Savasleyka air base.
- **10 further panels** — Nasdaq's intraday plunge, US GDP at 4.3%, Hera's
  Dimorphos images, the Cairo tanker fire, the Gaza strike, Poundland's
  collapse, Australia's Digital Duty of Care, the Ebola evacuation in
  Congo, the UK energy cap rise, and the postponed Macy's parade.
- **A pin map** of stories 1-13, plus the remaining **48 stories** in
  three columns.
- **Six big numbers** (14 tariff partners, 4.3% GDP, -4% Nasdaq, 31 killed
  in Cairo, 5 warplanes hit, 5,867 Ebola deaths), a **UTC timeline** of
  the day's five timed beats, and a **region bar** (N America 19, Europe
  16, Asia 9, Mideast 5, Oceania 4, Africa 4, LatAm 3, Global 1).
- **20 fields** across the 61 stories, from War and Trade to Sport and
  Culture.

## How it is built

- `stories-25nov.md` — the research file: all 61 stories, their regions,
  fields, sources, the UTC timeline, the big-number stats and the
  excluded-items list.
- `draw.py` — the renderer. It holds the story data and draws every part
  of the page with Pillow: masthead, stats, timeline strip, lead and
  panel illustrations (bar/line charts, a rocket, jets, a crater surface,
  a night skyline, a blast cloud, a domed parliament, a medical cross and
  a moonlit city), the stylised world map with numbered pins, the
  three-column list, the region bar and the date-check box. Run it with
  `python3 draw.py`; it writes `entry.png`.
- `main.py` — the entrypoint. It copies `entry.png` into
  `$MAKEFUN_OUTPUT_DIR` (default `/output`), byte for byte.
- `entry.png` — the submitted image (1024 x 1024).
- `self-grade.md` — a self-assessment of the entry (89/100).
- `judge-preview/` — the local judge preview notes and raw results.

## Reproduce

```sh
python3 draw.py                 # renders entry.png
python3 main.py                 # copies it to /output/entry.png
```

Only Pillow and the DejaVu fonts shipped with the system are needed.

## Sources

Reuters, AP, CNN, BBC, phys.org, Investopedia, Sky & Telescope,
Al Jazeera, Fast Company, Ofgem, AFP, USA Today and the other outlets
named per story in `stories-25nov.md`.
