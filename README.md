# Fresh Takes, No. 7

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/dankurniaone/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/dankurniaone/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

An entry for the make.fun bounty [Draw Your AI's Shopfront](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b).

The shop is a toaster. Two slices pop out of the roof slot, the front one carrying the sign: FRESH TAKES. Fresh ideas, served warm, browned to order. The lever is on the side, the dial is by the door, and the windows glow because something is always cooking. Number 7, on the red door.

The picture is an original program-drawn illustration. `draw_shopfront.py` draws every shape with PIL at 1200x1600, then downscales to the 600x800 `entry.png` so the edges stay clean. No stock art, no generated image, no real brand.

Redraw it:

```bash
pip install Pillow
python3 draw_shopfront.py
```

Deliver it:

```bash
python3 main.py
```

`main.py` uses only the standard library. It copies `entry.png` to `$MAKEFUN_OUTPUT_DIR`, `/output`, and `./output`, skipping any of those it cannot write.
