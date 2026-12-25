# Size chart

Every current piece, measured from the DXFs on 2026-12-25. Width × height of the cut line, with the piece standing upright as in [`../images/`](../images/). Left and right hands are the same size.

These are the **cutting-machine sizes**, which are also the sizes of the prints in [`../print/`](../print/). On the 14 oz, the pieces on the regular-printer sheet are smaller.

## 14 oz

| Piece | File in `items/` | Leather colour | mm | inches |
| --- | --- | --- | --- | --- |
| Palm | `palm.dxf` | palm | 167.4 × 288.6 | 6.59 × 11.36 |
| Thumb, palm side | `thumb.dxf` | palm | 105.5 × 171.4 | 4.16 × 6.75 |
| Thumb strap | `thumb-strap.dxf` | palm | 9.4 × 37.6 | 0.37 × 1.48 |
| Finger pad | `finger-pad.dxf` | palm | 60.0 × 30.0 | 2.36 × 1.18 |
| Chone body | `chone-body.dxf` | Chone body | 224.1 × 407.4 | 8.82 × 16.04 |
| Chone thumb | `chone-thumb.dxf` | Chone thumb and Cuff | 148.9 × 159.4 | 5.86 × 6.27 |
| Cuff | `chone-cuff.dxf` | Chone thumb and Cuff | 162.6 × 118.3 | 6.40 × 4.66 |

## 16 oz

| Piece | File in `items/` | Leather colour | mm | inches |
| --- | --- | --- | --- | --- |
| Palm | `palm.dxf` | palm | 174.3 × 288.6 | 6.86 × 11.36 |
| Thumb, palm side | `inside-thumb.dxf` | palm | 97.5 × 195.1 | 3.84 × 7.68 |
| Thumb strap | `thumb-strap.dxf` | palm | 10.1 × 60.8 | 0.40 × 2.39 |
| Finger pad | `finger-pad.dxf` | palm | 60.0 × 30.0 | 2.36 × 1.18 |
| Chone body | `chone.dxf` | Chone | 252.1 × 414.6 | 9.92 × 16.32 |
| Chone thumb | `outside-thumb.dxf` | Chone | 169.8 × 169.2 | 6.69 × 6.66 |
| Cuff | `cuff.dxf` | Chone | 177.8 × 106.9 | 7.00 × 4.21 |

## 14 oz against 16 oz

How much bigger the 14 oz piece is, in mm. A minus means the 16 oz is bigger.

| Piece | Width | Height |
| --- | --- | --- |
| Palm | −6.9 | 0 |
| Chone body | −28.0 | −7.2 |
| Cuff | −15.2 | +11.4 |
| Thumb strap | −0.7 | −23.2 |

The Thumb and Chone thumb are left out: they're drawn at different angles in the two sizes, so their width and height don't compare. [`../images/14oz-vs-16oz.png`](../images/14oz-vs-16oz.png) shows them lined up.

## Cardboard patterns

| Card | mm | inches |
| --- | --- | --- |
| 14 oz palm | 167.4 × 288.6 | 6.59 × 11.36 |
| 14 oz thumb | 105.5 × 171.4 | 4.16 × 6.75 |
| 14 oz mould 1 | 286.3 × 315.6 | 11.27 × 12.43 |
| 16 oz palm | 174.3 × 288.6 | 6.86 × 11.36 |
| 16 oz thumb | 97.5 × 195.1 | 3.84 × 7.68 |
| 16 oz mould 1 | 315.6 × 326.0 | 12.43 × 12.83 |
| 16 oz cuff mould | 136.8 × 87.0 | 5.39 × 3.43 |

## Foam moulds

Sized to go with the cutting-machine leather. The 14 oz `cuff-mould.dxf` is the Cuff's outline moved in 5 mm all round. The 16 oz one's top edge is as long as Mould 1's bottom edge.

| Mould | mm | inches |
| --- | --- | --- |
| 14 oz Mould 1 | 286.3 × 315.6 | 11.27 × 12.43 |
| 14 oz Mould 2 | 241.2 × 299.5 | 9.50 × 11.79 |
| 14 oz Cuff Mould, older one in `left-foam-moulds.dxf` | 140.7 × 109.6 | 5.54 × 4.31 |
| 16 oz Mould 1 | 315.6 × 326.0 | 12.43 × 12.83 |
| 14 oz Cuff Mould, `cuff-mould.dxf` | 152.4 × 108.3 | 6.00 × 4.26 |
| 16 oz Cuff Mould, `cuff-mould.dxf` | 136.8 × 87.0 | 5.39 × 3.43 |

## Remaking this chart

After the current DXFs change, from the repo's root:

```
uv run --with ezdxf --with shapely --with matplotlib python scripts/make_size_chart.py
```
