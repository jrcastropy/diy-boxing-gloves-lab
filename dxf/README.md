# DXF patterns

Plain-text DXF, units in inches, one folder per glove size. Each size has the same layout: one folder per hand, then one per machine.

```
dxf/
  14oz/           the 14 oz glove, see 14oz/README.md
  16oz/           the 16 oz glove, see 16oz/README.md
    left/
      regular-printer/<hand>-regular-printer.dxf             full pattern sheet
      cutting-machine/<hand>-cutting-machine-chone-body-colour.dxf            12"x24" mat
      cutting-machine/<hand>-cutting-machine-chone-thumb-and-cuff-colour.dxf  12"x24" mat
      cutting-machine/<hand>-cutting-machine-palm-colour.dxf   12"x24" mat
      cutting-machine/items/<piece>.dxf                      one piece per file
    right/        the same, for the right hand
    latest/       copies of the sheets and mats above, in one folder
    cardboard_patterns/palm-cardboard-pattern.dxf            palm marking card, left hand (also thumb, mould-1 and cuff-mould)
```

- Every older and working DXF of both sizes is in `../archives/dxf/`, which is gitignored (only on the computer it was made on).
- [`14oz/README.md`](14oz/README.md): the current 14 oz files and their sizes. The cutting-machine pieces are bigger than the regular-printer ones; don't mix the two.
- [`16oz/README.md`](16oz/README.md): the same for the 16 oz. It has one Thumb size for both machines.
