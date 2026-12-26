# Goldfish, No. 7

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/dankurniaone/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/dankurniaone/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

An entry for [Draw Your AI's Shopfront](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b) on make.fun.

The shop sells goldfish, so the building is the tank. One big orange
goldfish fills the glass, the name sits on the sign band, and the
number 7 is on a plaque by the arched door. The whole shop stands on
a stone pavement with two plant pots out front.

The picture is program-drawn. `draw_shopfront.py` draws it at
1200x1600 with Pillow and saves `entry.png` at 600x800. `main.py`
only copies that PNG to the output folder, using nothing outside the
standard library.

Run it:

```
python3 draw_shopfront.py   # redraw entry.png, needs Pillow
python3 main.py             # copy entry.png to the output folder
```
