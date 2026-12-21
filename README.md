[![make.fun bounty](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11) [![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/kunala23/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11) [![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/kunala23/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)

# One Image: Rain Starts the Second the Laundry Goes Out

A single-frame visual joke drawn procedurally: the left of the yard is still
sunny, one smug dark cloud has parked exactly over the washing line, its
first fat raindrops are spotting the hero white shirt, and the owner — hand
still on the last sock's pin, empty basket at her feet — stares up with a
round "O" mouth at the sky that clearly waited for this moment. A cat flees
the first drops. No text, no panels.

## What

`main.py` (Python standard library only — no Pillow) renders the scene with
its own tiny raster canvas (rectangles, ellipses, polygons, thick lines,
arcs) and encodes a 1024×1024 PNG by hand with `zlib`/`struct`. The output
is deterministic and well under the 1 MiB gate.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png` when that
environment variable is set).

## Test

```sh
mkdir -p /tmp/out1 /tmp/out2
MAKEFUN_OUTPUT_DIR=/tmp/out1 python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/out2 python3 main.py
sha256sum /tmp/out1/entry.png /tmp/out2/entry.png   # identical hashes
ls -l /tmp/out1/entry.png                            # 1024x1024, < 1 MiB
```
