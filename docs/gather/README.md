# Gathers: how to work out their size

A gather is a small upright fold in the longer edge, pressed against the next one. This works out how much Palm and Chone the gathers take, and how high they stand.

![3 gathers of the 14 oz top seam](gathers-14oz-top.png)

## Values you fill in

| Value | Meaning | 14 oz top seam |
|---|---|---|
| `t` | Leather thickness | 0.8 mm |
| `P` | Palm seam length | 263.7 mm |
| `C` | Chone seam length | 682.0 mm |
| `n` | Number of gathers | 3 |
| `g` | Gap per gather (0 when fully pressed together) | 0 mm |

Both seam lengths are measured along the stitch line, 5 mm in from the cut edge. They cover only the gathered part of the seam, with the Sewing Lab's usual seams: from 90 mm above the Cuff on the lace side, round to the thumb notch. The 90 mm is a guess. If the gathers start somewhere else, or a piece changes size, both lengths change.

## Formulas

```
Palm per gather        w = 2 × t + g
Chone per gather       c = w × C ÷ P

Palm for n gathers     = n × w
Chone for n gathers    = n × c
Gathers in whole seam  = P ÷ w

Inside height          i = c ÷ 2 − 0.2854 × w
Outside height         o = i + t
```

- `0.2854` is `π ÷ 4 − 0.5`, from the round bends at the top and bottom of each gather.
- **Inside height:** from the Palm up to the underside of the fold.
- **Outside height:** from the Palm to the top of the gather.

## Example: 14 oz top seam, 3 gathers

```
w = 2 × 0.8 + 0            = 1.6 mm
c = 1.6 × 682.0 ÷ 263.7    = 4.138 mm

Palm for 3 gathers   = 3 × 1.6      = 4.8 mm
Chone for 3 gathers  = 3 × 4.138    = 12.4 mm
Whole seam           = 263.7 ÷ 1.6  = 164.8, about 165 gathers

i = 4.138 ÷ 2 − 0.2854 × 1.6  = 1.6 mm
o = 1.612 + 0.8               = 2.4 mm
```

## Why 5 mm doesn't work

A gather 5 mm high uses 9.3 mm of Chone. With 682 mm there's enough for 73 of them, and pressed together they cover only 117 mm of the 263.7 mm Palm. To fill the whole Palm, the most is 2.4 mm. For 5 mm or more, use [ruffles](../ruffle/README.md).

![73 gathers, 5 mm high, on the 14 oz top seam](gathers-14oz-top-73.png)

## In a spreadsheet

For Excel or Google Sheets. Put `t`, `P`, `C`, `n` and `g` in cells B1 to B5, then paste these into B6 to B12:

| Cell | Formula | Result |
|---|---|---|
| B6 | `=2*B1+B5` | Palm per gather |
| B7 | `=B6*B3/B2` | Chone per gather |
| B8 | `=B4*B6` | Palm for n gathers |
| B9 | `=B4*B7` | Chone for n gathers |
| B10 | `=B2/B6` | Gathers in whole seam |
| B11 | `=B7/2-(PI()/4-0.5)*B6` | Inside height |
| B12 | `=B11+B1` | Outside height |

## When it doesn't work

The height formulas need `C ÷ P` to be 1.57 or more. Below that, there isn't enough extra leather for upright gathers pressed together like this.

| Seam | `C ÷ P` | Works? |
|---|---|---|
| 14 oz top | 2.59 | Yes |
| 16 oz top | 2.60 | Yes |
| 14 oz thumb | 1.20 | No |
| 16 oz thumb | 1.32 | No |

For the thumb seams, `C` is the Chone thumb's length and `P` is the Thumb's.

These are calculated sizes, not measured on a real glove. Real leather may not press completely flat; use `g` to match a sewn sample.
