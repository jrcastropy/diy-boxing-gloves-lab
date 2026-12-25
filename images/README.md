# Images

Pictures of the current pattern only, one folder per size: [`14oz/`](14oz/) and [`16oz/`](16oz/). Older pictures and comparisons are in `../archives/renders/` (gitignored).

| Image | What it shows | Drawn from |
| --- | --- | --- |
| `items/` | Each leather piece on its own, left hand, with its size | `dxf/<size>/left/cutting-machine/items/` |
| `items/mould-1.png`, `cuff-mould.png` (and 14 oz `mould-2.png`) | Each foam mould on its own, left hand, with its size | `dxf/<size>/foam_moulds/`; 16 oz Mould 1: `dxf/16oz/cardboard_patterns/` |
| `palm-over-chone-with-cuff.png` | The palm over the joined Chone, Chone thumb and Cuff, left hand | 14 oz: the left-hand cutting-machine mats. 16 oz: `dxf/16oz/left/cutting-machine/items/` |
| `full-layout.png` | The whole pattern sheet, every piece, left hand | `dxf/<size>/left/regular-printer/` |
| `colours/` | One picture per leather colour and hand: the 12" x 24" mat as Silhouette Studio shows it | `dxf/<size>/<hand>/cutting-machine/` |
| `14oz-vs-16oz.png` | Both sizes over each other, true to scale within each panel: palm over Chone with Cuff, the palm, and the Thumb | The current cutting sizes of both |
| `chone-body-thumb-and-cuff.png` | The Chone body, Chone thumb and Cuff joined, without the palm, left hand | `dxf/<size>/left/cutting-machine/` |
| `mould-1-palm-over-chone.png` | Foam Mould 1 between the joined back and the palm, left hand. The bottom of its thumb crotch is on the palm's upper notch corner (blue dot) | `dxf/<size>/left/cutting-machine/`, and the mould from `dxf/14oz/foam_moulds/` or `dxf/16oz/cardboard_patterns/` |
| `cardboard/` | The palm, thumb and foam Mould 1 cardboard patterns, and the 16 oz Cuff Mould's | `dxf/<size>/cardboard_patterns/` |

The right hand is the mirror of the left. The 14 oz leather pieces are smaller on `full-layout.png` (printer size) than in the other pictures (cutting-machine size).

To redraw them all after the current DXFs change, from the repo's root:

```
uv run --with ezdxf --with shapely --with matplotlib python scripts/make_images.py
```
