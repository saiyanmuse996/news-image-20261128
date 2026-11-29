# World News — 28 November 2026

[![Bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/saiyanmuse996/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/saiyanmuse996/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

Pure-Python generator that renders a deterministic 1024x1024 newspaper front page summarising world news from Saturday, 28 November 2026 using only the Python standard library, a custom 5x7 bitmap font scaled at 1x/2x/3x/6x, metric-driven word wrapping, and a scratch-built PNG encoder.

## Run it

```bash
mkdir -p ./output
MAKEFUN_OUTPUT_DIR=./output python3 main.py
```

This writes `entry.png` inside `./output`. If `MAKEFUN_OUTPUT_DIR` is unset, `main.py` writes `/output/entry.png`.
