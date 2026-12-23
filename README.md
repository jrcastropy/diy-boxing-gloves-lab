# DIY Boxing Gloves Lab

Tools for making a 14 oz lace-up boxing glove by hand.

The project has four parts:

- **Patterns.** DXF pattern files for the glove, plus scaled test versions.
- **Scripts.** Python scripts that measure, scale, render and print the pattern pieces.
- **Chone Fit Lab.** A 3D viewer in the browser. It bends the Chone (the leather back) over the foam moulds, so you can check that the leather still reaches the palm seam once the glove is curled into a fist.
- **Sewing Lab.** A page that sews the leather pieces around a bent foam mould in 3D, so you can try different moulds and seams.

## Folder layout

| Folder | What's in it |
| --- | --- |
| [`dxf/`](dxf/) | Pattern files (DXF, in inches): the current files per glove size and hand (`14oz/` and `16oz/`, each with `left/`, `right/` and copies in `latest/`) |
| [`scripts/`](scripts/) | Python scripts that read the DXFs and make renders, prints, scaled DXFs and the 3D data |
| [`viewer/`](viewer/) | The Chone Fit Lab: one HTML page and its mesh data |
| [`sewing-lab/`](sewing-lab/) | The Sewing Lab page ([how it works](docs/sewing-lab.md)) |
| [`images/`](images/) | Pictures of the current pattern, per glove size: each piece, palm over Chone, full layout, colours and cardboard patterns |
| `archives/` | Gitignored, so not on GitHub: every older DXF (`archives/dxf/`) and older pictures (`archives/renders/`) and prints (`archives/print/`) |
| [`print/`](print/) | True-size A4 PDFs of every current piece, per glove size |
| [`docs/`](docs/) | Longer write-ups |

## The current pattern files

There are two gloves, each in its own folder: the 14 oz in [`dxf/14oz/`](dxf/14oz/) and the 16 oz in [`dxf/16oz/`](dxf/16oz/). Each has `left/` and `right/`, and each hand has two folders:

- **`regular-printer/<hand>-regular-printer.dxf`**: the full pattern sheet for printing on a normal printer (A4).
- **`cutting-machine/`**: ready-to-cut leather for the Silhouette Cameo 4 Plus: one 12"×24" mat per leather colour, outer cut line only (14 oz: `<hand>-cutting-machine-chone-body-colour.dxf`, `...-chone-thumb-and-cuff-colour.dxf` and `...-palm-colour.dxf`; 16 oz: `...-chone-colour.dxf` and `...-palm-colour.dxf`), and `items/` with each piece on its own.

Each size's `latest/` has copies of its printer sheets and mats in one folder. On the 14 oz, the cutting-machine pieces are bigger than the regular-printer ones, so don't mix the two sets. The 16 oz uses the same sizes for both. The size of every piece is in [`docs/size-chart.md`](docs/size-chart.md). Older files are in `archives/dxf/` (not on GitHub).

## Quick start

The scripts need Python 3.10+ and [uv](https://docs.astral.sh/uv/). Run them from the repo root. `uv run --with …` installs the libraries for that one run.

Render each pattern piece on its own (swap in `dxf/14oz/right/regular-printer/right-regular-printer.dxf` for the current pattern):

```sh
uv run --with ezdxf --with matplotlib python scripts/render_pieces.py "archives/dxf/Laces Boxing 14OZ (1).dxf" archives/renders/
```

Rebuild the 3D viewer's data from the pattern:

```sh
uv run --with ezdxf --with shapely --with matplotlib --with scipy \
  python scripts/export_3d.py "archives/dxf/Laces Boxing 14OZ (1).dxf" viewer/glove-data.js
```

Open the 3D viewer. Serve the folder instead of opening the file directly, because the page loads `glove-data.js` and three.js modules:

```sh
cd viewer && python3 -m http.server 8000
# then open http://localhost:8000/chone-fit-lab.html
```

[`scripts/README.md`](scripts/README.md) has the command for every script.

## Documentation

- [`docs/chone-fit-lab.md`](docs/chone-fit-lab.md): how the Chone Fit Lab works
- [`docs/sewing-lab.md`](docs/sewing-lab.md): the Sewing Lab, how to use it and how it works
- [`viewer/TODO.md`](viewer/TODO.md): planned and in-progress viewer features
- [`docs/size-chart.md`](docs/size-chart.md): the size of every current piece
- [`dxf/14oz/README.md`](dxf/14oz/README.md) and [`dxf/16oz/README.md`](dxf/16oz/README.md): the current files; `archives/dxf/README.md` (not on GitHub): every older DXF

## Contributing

Anyone can contribute. These are the rules:

1. **Put each new feature on its own branch.** Don't commit to `main`. Name the branch after the change, for example `feature/gather-stitch`.
2. **Open a pull request into `main`.** Anyone can open one, including from a fork.
3. **Only the maintainer ([jrcastropy](https://github.com/jrcastropy)) can merge into `main`**, and only after the pull request is approved.
4. **No direct pushes to `main`.** The branch is protected.

When you change a script or the viewer, update the matching doc in the same pull request. If a pull request makes a new DXF current, it should also copy it into `dxf/<size>/<hand>/...` and `dxf/<size>/latest/`, and update `dxf/<size>/README.md`.
