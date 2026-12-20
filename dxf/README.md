# DXF patterns

Plain-text DXF, units in inches, one folder per glove size. Each size has the same layout: one folder per hand, then one per machine.

```
dxf/
  14oz/           the 14 oz glove, see 14oz/README.md
  16oz/           the 16 oz glove, see 16oz/README.md
    left/
      regular-printer/<hand>-regular-printer.dxf             full pattern sheet
      cutting-machine/<hand>-cutting-machine-chone-colour.dxf  12"x24" mat (14 oz: two, chone-body-colour and chone-thumb-and-cuff-colour)
      cutting-machine/<hand>-cutting-machine-palm-colour.dxf   12"x24" mat
      cutting-machine/items/<piece>.dxf                      one piece per file
    right/        the same, for the right hand
    latest/       copies of the sheets and mats above, in one folder
    cardboard_patterns/palm-cardboard-pattern.dxf            palm marking card, both hands
  archives/       every older and working DXF of both sizes, see archives/README.md
```

- [`14oz/README.md`](14oz/README.md): what each 14 oz file is a copy of and what changed. Since 2026-12-19 the 14 oz cutting-machine files are bigger than the printer ones (palm 108.3%, Chone and Cuff 109.6%, Thumb 106.3%); don't mix the two.
- [`16oz/README.md`](16oz/README.md): the same for the 16 oz. It has one Thumb size for both machines.
- The `.studio3` files here are Silhouette Studio documents for the 14 oz.
