# Ruffles: how to work out their size

A ruffle is a fold in the longer edge, laid down flat on the leather. Each fold is 3 layers thick. The ruffles are spread evenly over the shorter edge, and between them the leather is one layer.

![3 ruffles of the 14 oz top seam, 5 mm](ruffles-5mm.png)

The **height** of a ruffle is the length of its fold, lying down. A longer fold isn't any thicker: it's always 3 layers.

On a real glove, ruffles look like this:

![Ruffles on a real boxing glove](real-glove-ruffles.png)

**Gathers or ruffles?** [Gathers](../gather/README.md) stand up and touch, so their height is limited by how much Chone there is: 2.4 mm on the 14 oz top seam. Ruffles lie down and can be spaced out, so 5 mm or 10 mm works with the same Chone.

## Values you fill in

| Value | Meaning | 14 oz top seam |
|---|---|---|
| `A` | Length of the shorter edge | Palm, 263.7 mm |
| `B` | Length of the longer edge, the one that gets ruffled | Chone, 682.0 mm |
| `t` | Leather thickness | 0.8 mm |
| `h` | Height of a ruffle | 5 mm |

Both edges are measured along the stitch line, 5 mm in from the cut edge. The lengths here are for the Sewing Lab's usual top seam, which starts 90 mm above the Cuff on the lace side. The 90 mm is a guess; other ends give other lengths.

## Formulas

```
Number of ruffles          n = (B − A) ÷ (2 × h)      rounded to a whole number
Exact height               h = (B − A) ÷ (2 × n)

Shorter edge per ruffle    a = A ÷ n
Longer edge per ruffle     b = B ÷ n
Space between ruffles      s = a − h
Thickness at the folds       = 3 × t
```

The number has to be whole, so work the height out again from it. That's the exact height, and the one to use for the space.

## Example: 14 oz top seam, 5 mm

```
n = (682.0 − 263.7) ÷ (2 × 5)   = 41.8, so 42 ruffles
h = 418.3 ÷ (2 × 42)            = 4.98 mm

a = 263.7 ÷ 42                  = 6.28 mm of Palm
b = 682.0 ÷ 42                  = 16.24 mm of Chone
s = 6.28 − 4.98                 = 1.3 mm
Thickness = 3 × 0.8             = 2.4 mm
```

**To mark it:** a mark every 6.28 mm on the Palm and every 16.24 mm on the Chone, along the stitch lines. Sew each Chone mark to its Palm mark and lay the leather in between down as one fold, all in the same direction.

## Why there is space between them

Each fold uses 3 times as much Chone as the Palm it covers. With no space, the 682 mm of Chone would run out after 227 mm and leave 36 mm of Palm bare. Spread out, the ruffles reach the end. The spaces aren't holes: one layer of Chone covers them.

![Why there is space, 5 mm](why-space-5mm.png)

At 10 mm there are half as many ruffles, with spaces twice as wide:

![Why there is space, 10 mm](why-space-10mm.png)

## All the seams

| Seam | `A` | `B` | 3 mm | 5 mm | 10 mm |
|---|---|---|---|---|---|
| 14 oz top (Chone into Palm) | 263.7 mm | 682.0 mm | 70, space 0.8 mm | 42, space 1.3 mm | 21, space 2.6 mm |
| 16 oz top (Chone into Palm) | 282.9 mm | 736.7 mm | 76, space 0.7 mm | 45, space 1.2 mm | 23, space 2.4 mm |
| 14 oz thumb (Chone thumb into Thumb) | 270.6 mm | 324.9 mm | 9, space 27.1 mm | 5, space 48.7 mm | 3, space 81.2 mm |
| 16 oz thumb (Chone thumb into Thumb) | 271.0 mm | 377.6 mm | 18, space 12.1 mm | 11, space 19.8 mm | 6, space 36.3 mm |

The thumb seams have little extra leather, so their ruffles are far apart.

## Limits

- `B` can't be more than 3 × `A`, or the folds would lie on top of each other.
- A fold can't be shorter than 2 × `t`, which is just its two round bends.
- When the space is less than `t`, the leather has little room to come back down between the folds. On the 14 oz top seam that's below about 3 mm.
- The needle goes through 3 layers of Chone and the Palm at the folds: about 3.2 mm if both are 0.8 mm.

## In a spreadsheet

For Excel or Google Sheets. Put `A`, `B`, `t` and `h` in cells B1 to B4, then paste these:

| Cell | Formula | Result |
|---|---|---|
| B5 | `=MAX(1,ROUND((B2-B1)/(2*B4),0))` | Number of ruffles |
| B6 | `=(B2-B1)/(2*B5)` | Exact height |
| B7 | `=B1/B5` | Shorter edge per ruffle |
| B8 | `=B2/B5` | Longer edge per ruffle |
| B9 | `=B7-B6` | Space between ruffles |
| B10 | `=3*B3` | Thickness at the folds |

The formulas leave out the round bends. Compared with the drawings, the leather comes out about 1% off at 5 mm and 4% off at 3 mm. Nothing has been measured on a real glove, so try it on scrap first.
