# news-image-20261128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/saiyanmuse996/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/saiyanmuse996/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Pure-Python generator that renders a deterministic 1024x1024 newspaper front page summarising 42 dated, sourced stories from Saturday, 28 November 2026 across 10 regions, complete with 13 illustrated story cards (each with a full-colour vector scene), a 13-pin world map, a UTC timeline, a numbers box, an ALSO ON SATURDAY continuation list, a date-check strip, and a HOW SURE legend. It uses Pillow with the bundled Liberation Serif fonts (Regular/Bold/Italic, loaded by relative path), and falls back to a pure-standard-library renderer (custom 5x7 bitmap font and scratch-built PNG encoder) when Pillow is unavailable.

## Run it

```sh
mkdir -p ./output
MAKEFUN_OUTPUT_DIR=./output python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref={referral_code}&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
