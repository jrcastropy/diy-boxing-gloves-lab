# Size chart

Every current piece, measured from the DXFs on 2026-12-25. Width × height of the cut line, with the piece standing upright as in [`../images/`](../images/). Left and right hands are the same size.

These are the **cutting-machine sizes**, which are also the sizes of the prints in [`../print/`](../print/). On the 14 oz, the pieces on the regular-printer sheet are smaller.

## 14 oz

| Piece | File in `items/` | Leather colour | mm | inches |
| --- | --- | --- | --- | --- |
| Palm | `palm.dxf` | palm | 167.4 × 288.6 | 6.59 × 11.36 |
| Thumb, palm side | `thumb.dxf` | palm | 105.5 × 171.4 | 4.16 × 6.75 |
| Thumb strap | `thumb-strap.dxf` | palm | 9.4 × 37.6 | 0.37 × 1.48 |
| Chone body | `chone-body.dxf` | Chone body | 224.1 × 407.4 | 8.82 × 16.04 |
| Chone thumb | `chone-thumb.dxf` | Chone thumb and Cuff | 148.9 × 159.4 | 5.86 × 6.27 |
| Cuff | `chone-cuff.dxf` | Chone thumb and Cuff | 162.6 × 118.3 | 6.40 × 4.66 |

## 16 oz

| Piece | File in `items/` | Leather colour | mm | inches |
| --- | --- | --- | --- | --- |
| Palm | `palm.dxf` | palm | 172.1 × 284.7 | 6.77 × 11.21 |
| Thumb, palm side | `inside-thumb.dxf` | palm | 96.2 × 192.5 | 3.79 × 7.58 |
| Thumb strap | `thumb-strap.dxf` | palm | 10.0 × 60.0 | 0.39 × 2.36 |
| Chone body | `chone.dxf` | Chone | 248.7 × 409.1 | 9.79 × 16.11 |
| Chone thumb | `outside-thumb.dxf` | Chone | 167.6 × 166.9 | 6.60 × 6.57 |
| Cuff | `cuff.dxf` | Chone | 175.5 × 105.5 | 6.91 × 4.15 |

## 14 oz against 16 oz

How much bigger the 14 oz piece is, in mm. A minus means the 16 oz is bigger.

| Piece | Width | Height |
| --- | --- | --- |
| Palm | −4.7 | +3.9 |
| Chone body | −24.6 | −1.7 |
| Cuff | −12.9 | +12.8 |
| Thumb strap | −0.6 | −22.4 |

The Thumb and Chone thumb are left out: they're drawn at different angles in the two sizes, so their width and height don't compare. [`../images/14oz-vs-16oz.png`](../images/14oz-vs-16oz.png) shows them lined up.

## Cardboard patterns

| Card | mm | inches |
| --- | --- | --- |
| 14 oz palm | 167.4 × 288.6 | 6.59 × 11.36 |
| 14 oz thumb | 105.5 × 171.4 | 4.16 × 6.75 |
| 14 oz mould 1 | 286.3 × 315.6 | 11.27 × 12.43 |
| 16 oz palm | 172.1 × 284.7 | 6.77 × 11.21 |
| 16 oz thumb | 96.2 × 192.5 | 3.79 × 7.58 |
| 16 oz mould 1 | 311.5 × 321.7 | 12.26 × 12.66 |

## Foam moulds

Sized to go with the cutting-machine leather. The 16 oz has only Mould 1.

| Mould | mm | inches |
| --- | --- | --- |
| 14 oz Mould 1 | 286.3 × 315.6 | 11.27 × 12.43 |
| 14 oz Mould 2 | 241.2 × 299.5 | 9.50 × 11.79 |
| 14 oz Cuff Mould | 140.7 × 109.6 | 5.54 × 4.31 |
| 16 oz Mould 1 | 311.5 × 321.7 | 12.26 × 12.66 |

## Remaking this chart

After the current DXFs change, from the repo's root:

```
uv run --with ezdxf --with shapely --with matplotlib python scripts/make_size_chart.py
```
