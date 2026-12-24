# Pattern rules: no good side, no bad side, never turned over

Read this before touching, drawing or explaining any pattern piece. The user set these rules on 2026-12-24.

## The rules

1. **A pattern is only an outline.** A DXF, a printed sheet, a cardboard pattern or a foam mould has no good side and no bad side.
2. **A pattern piece is never turned over.** Not in a file, a picture, the Sewing Lab or an explanation. If two pieces only match after turning one over, the files are wrong: fix the files.
3. **In one hand's files, every thumb side is on the same side.**

| | Left hand's files | Right hand's files |
| --- | --- | --- |
| Chone's thumb, Chone thumb | right | left |
| Palm's thumb notch, Thumb | right | left |
| Foam moulds' thumb | right | left |
| Linings' thumb side | right | left |

4. **It's the same everywhere, for 14 oz and 16 oz:** DXFs, `items/`, `latest/`, colour mats, printer sheets, cardboard patterns, pictures, prints and the flat views in the Sewing Lab. The cardboard patterns and `print/` are drawn for the left hand only. The right hand needs its own mirrored files, not a card turned over.

## Check before saying it's right

Put the hand's palm straight on top of its Chone, without turning either. The notch must be at the Chone's thumb. `images/<size>/palm-over-chone-with-cuff.png` shows it done right.

## When the user says a piece is the wrong hand

- They're right. Don't argue, and don't explain it away with good sides or turning over.
- Answer their question first, before running anything.
- Fix every place in rule 4, both sizes, in one go. `scripts/swap_palm_hand.py` mirrors the palm and Thumb, the moulds and the cards.

## What went wrong

The palm and Thumb were drawn for the other hand from the Chone in each hand's files. Claude called that correct because the Chone would be "turned over behind the palm", blamed the user's seams, and argued. The user had to say it many times.

## Leather is not a pattern

Real leather has a smooth side, and that matters only when loading the cutting machine: one colour goes in smooth side up and the other smooth side down, so the cut palm and Chone match. Say that only when talking about cutting leather. It's never a reason to call a pattern right or to change one.
