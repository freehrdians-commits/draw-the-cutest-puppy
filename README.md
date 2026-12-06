# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/freehrdians-commits/draw-the-cutest-puppy/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/freehrdians-commits/draw-the-cutest-puppy/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A program that draws one cute puppy, entirely with code, to
`/output/entry.png` — a sitting golden puppy with floppy ears, big shiny
eyes, its tongue sticking out, and a red polka-dot bandana, on a warm
pastel background with floating hearts.

## Run

```sh
python3 main.py   # writes /output/entry.png (1024x1024 PNG, < 1 MiB)
```

Pure Python standard library only (`math`, `os`, `struct`, `zlib`): a
tiny rasterizer (discs, ellipses, rotated ellipses, scanline polygons,
thick polylines, alpha blending) renders the scene supersampled 2x and
downsamples it for smooth edges, then encodes the PNG by hand. No
network, no third-party packages, no copied photo or artwork — every
pixel is drawn by this program.

## Entry

- Competition: [draw the cutest puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8) on make.fun
- License: MIT (see `LICENSE`)
