# World News — 28 November 2026

[![Bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/saiyanmuse996/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/saiyanmuse996/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

Pure-Python generator that renders a deterministic 1024x1024 newspaper front page summarising 42 dated, sourced stories from Saturday, 28 November 2026 across 10 regions, complete with 13 illustrated story cards (each with a full-colour vector scene), a 13-pin world map, a UTC timeline, a numbers box, an ALSO ON SATURDAY continuation list, a date-check strip, and a HOW SURE legend. It uses Pillow with the bundled Liberation Serif fonts (Regular/Bold/Italic, loaded by relative path), and falls back to a pure-standard-library renderer (custom 5x7 bitmap font and scratch-built PNG encoder) when Pillow is unavailable.

## Run it

```bash
mkdir -p ./output
MAKEFUN_OUTPUT_DIR=./output python3 main.py
```

This writes `entry.png` inside `./output`. If `MAKEFUN_OUTPUT_DIR` is unset, `main.py` writes `/output/entry.png`.
