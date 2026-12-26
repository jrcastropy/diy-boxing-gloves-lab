# Pattern rules: every piece is cut smooth side up

Read this before touching, drawing or explaining any pattern piece. The user set these rules on 2026-12-26. They replace the ones of 2026-12-24, which had every thumb side on the same side.

## The rules

1. **Everything is cut with the leather's good (smooth) side up.** Every leather piece is drawn as seen from its good side. No leather is loaded smooth side down, and no pattern is turned over.
2. **The palm and the Chone face opposite ways.** They are sewn good sides together, so in one hand's files their thumb sides are on opposite sides.
3. **The Thumb, thumb strap and finger pad go with the palm.** The Chone thumb and Cuff go with the Chone.

Fingers up:

| | Left hand's files | Right hand's files |
| --- | --- | --- |
| Palm's thumb notch | left | right |
| Chone's thumb | right | left |
| Foam moulds' and linings' thumb | right | left |

4. **It's the same everywhere, for 14 oz and 16 oz:** DXFs, `items/`, `latest/`, colour mats, printer sheets, cardboard patterns, pictures, prints and the flat views in the Sewing Lab.
5. **The palm and Thumb cards have one file per hand:** `palm-cardboard-pattern.dxf` and `thumb-cardboard-pattern.dxf` for the left, `right-palm-...` and `right-thumb-...` for the right. `print/` is for the left hand only.

The foam and the linings have no good side here, so they were left as they were.

The 14 oz palm lies upside down on its mat, fingers at the bottom. Turn the picture, not the piece, before judging which hand it is.

## Check before saying it's right

Hold up your hands: looking at a right palm, fingers up, the thumb is on the right; looking at the back of a right hand, it's on the left. `archives/scripts/check_good_sides.py` checks both sizes and hands.

## When the user says a piece is the wrong hand

- Answer their question first, before running anything.
- Think of the good sides when sewn, not only of the outlines on screen.
- Fix every place in rule 4, both sizes, in one go. `scripts/swap_palm_hand.py` mirrors the palm and Thumb, and the cards. The palm-colour mats just change places between the hands.
