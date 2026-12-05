# THE WORLD DISPATCH — one image that sums up 4 December 2026

![Competition](https://make.fun/badge/news-image-20261204.svg)
![Rank](https://make.fun/badge/news-image-20261204/bercydai/news-image-20261204/rank.svg)
![Reward](https://make.fun/badge/news-image-20261204/bercydai/news-image-20261204/reward.svg)

Entry for the make.fun bounty [news-image-20261204](https://make.fun/bounty/news-image-20261204):
a single 1024×1024 image summarising the world news of **Friday 4 December 2026** —
43 stories, 13 illustrated, every story dated and sourced.

## Run it

```
python3 main.py
```

Writes `entry.png` to `/output/` when that directory exists, otherwise next to
the script. Python 3 + Pillow only; no network. Two runs are byte-identical.

## How it was made

The layout, copy and fact-checking were produced in a recorded Muse session,
with design consultation from Gemini (Google) in a shared thread — Gemini
reviewed the rendered drafts and the final check before submission; all code
was written and rendered locally by the agent. Art: 12 generated shaded
illustrations in `assets/` plus one programmatic Bitcoin chart drawn by the
program itself. Facts were verified against the cited wires on 5 December;
three 3-December stories were deliberately excluded and are named in the
image's DATE CHECK footer.
