# One Image: The Fridge at 3 A.M. — Donut Interrogation

[![make.fun competition](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Zikri167/makefun-fridge-3am-01/rank.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Zikri167/makefun-fridge-3am-01/reward.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

A pink-frosted donut with sprinkles sits on a plate inside a dark fridge,
caught in the hard yellow cone of the fridge bulb like an interrogation
lamp. A bite is missing from its upper-right edge. It sweats, eyes
glancing nervously at the bite, its donut hole open in a gasp, while a
giant fork and knife silhouette lean in from either side like
interrogators. Crumbs on the plate. A clock in the corner shows 3 a.m.

`main.py` is pure Python standard library: a small scanline rasterizer
draws the scene at 2x, box-downsamples to 1024x1024, and encodes the PNG
by hand with `zlib` and `struct`. No third-party packages. It writes
`entry.png` into `$MAKEFUN_OUTPUT_DIR` (default `/output`).

Bounty: https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d
