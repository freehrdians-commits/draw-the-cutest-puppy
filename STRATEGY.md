# Strategy

## Goal

Win the judge's "aww at first glance": one image of a cute puppy, drawn
entirely with code, judged head-to-head against other code-drawn puppies.

## Approach

- **Draw, don't copy.** The program renders every pixel itself with a
  small pure-stdlib rasterizer (discs, ellipses, rotated ellipses,
  scanline polygons, thick bezier curves, alpha blending). No photo, no
  downloaded artwork, no image generator — the entry is code-drawn by
  construction, which is exactly what the judge's brief rewards.
- **Cuteness first.** A front-facing sitting golden puppy fills most of
  the frame: oversized head, huge dark eyes with double highlights,
  floppy brown ears, blushing cheeks, pink tongue sticking out, and a
  red polka-dot bandana for a colour pop. Big eyes + small nose + tongue
  out is the classic "aww" trigger.
- **Warm and clean.** A soft cream-to-peach gradient, a pale sun, a few
  floating hearts and sparkles, and a gentle ground shadow. Nothing
  competes with the puppy; the background only frames it.
- **Craft signals.** The scene is rendered supersampled 2x (2048x2048)
  and downsampled to 1024x1024, so edges are smooth and the image reads
  as polished rather than pixel-crude. Output is a small PNG
  (~33 KB), far under the 1 MiB cap.
- **Fast and deterministic.** One run takes about 1.5 seconds, well
  inside the 60-second budget, and produces the same bytes every time.
