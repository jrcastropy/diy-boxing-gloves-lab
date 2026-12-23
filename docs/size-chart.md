# Size chart

Every current piece, measured from the DXFs on 2026-12-23. Width × height of the cut line, with the piece standing upright as in [`../images/`](../images/). Left and right hands are the same size.

These are the **cutting-machine sizes**, which are also the sizes of the prints in [`../print/`](../print/). On the 14 oz, the pieces on the regular-printer sheet are smaller.

## 14 oz

| Piece | File in `items/` | Leather colour | mm | inches |
| --- | --- | --- | --- | --- |
| Palm | `palm.dxf` | palm | 178.0 × 307.0 | 7.01 × 12.09 |
| Thumb, palm side | `thumb.dxf` | palm | 112.3 × 182.4 | 4.42 × 7.18 |
| Thumb strap | `thumb-strap.dxf` | palm | 10.0 × 40.0 | 0.39 × 1.57 |
| Chone body | `chone-body.dxf` | Chone body | 238.4 × 433.4 | 9.39 × 17.06 |
| Chone thumb | `chone-thumb.dxf` | Chone thumb and Cuff | 158.4 × 169.5 | 6.24 × 6.67 |
| Cuff | `chone-cuff.dxf` | Chone thumb and Cuff | 172.9 × 125.8 | 6.81 × 4.95 |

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
| Palm | +5.9 | +22.3 |
| Chone body | −10.3 | +24.3 |
| Cuff | −2.6 | +20.3 |
| Thumb strap | 0 | −20.0 |

The Thumb and Chone thumb are left out: they're drawn at different angles in the two sizes, so their width and height don't compare. [`../images/14oz-vs-16oz.png`](../images/14oz-vs-16oz.png) shows them lined up.

## Cardboard patterns

| Card | mm | inches |
| --- | --- | --- |
| 14 oz palm | 178.0 × 307.0 | 7.01 × 12.09 |
| 14 oz thumb | 112.3 × 182.4 | 4.42 × 7.18 |
| 16 oz palm | 172.1 × 284.7 | 6.77 × 11.21 |
| 16 oz thumb | 96.2 × 192.5 | 3.79 × 7.58 |

## Foam moulds

14 oz only, at 108.3% to go with the cutting-machine leather. The 16 oz pattern has none.

| Mould | mm | inches |
| --- | --- | --- |
| Mould 1 | 304.6 × 335.8 | 11.99 × 13.22 |
| Mould 2 | 256.6 × 318.6 | 10.10 × 12.54 |
| Cuff Mould | 149.7 × 116.5 | 5.89 × 4.59 |

## Remaking this chart

After the current DXFs change, from the repo's root:

```
uv run --with ezdxf --with shapely --with matplotlib python scripts/make_size_chart.py
```
