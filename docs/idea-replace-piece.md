# Replace a piece in every outfit

Status: **built** (2026-12-09). Field details are in [data-model.md](data-model.md); the chat version is in
[workflows.md](workflows.md) ("Replace #NNN with #MMM").

## The problem

Outfits are tied to the exact garments in them. When a piece wears out or you get rid of it (a white oxford,
black jeans, a pair of boots), you retire it, and every outfit that used it retires with it. Often you then
buy a near-identical replacement, but the old outfits stayed retired and had to be rebuilt one by one.

## How it works

**Replace…** on an item opens one panel:

1. You pick the new piece. Closet items of the same category are listed, the same type first, closest colour first.
2. The outfits that use the old piece are listed and ticked: live ones (in rotation, in review, potential) and the
   ones it retired (`retiredBy`). Untick any to leave them as they are. For a coat it is the outfits it is pinned on.
3. **Replace** swaps the new piece in, keeping its position, records `swaps: [{at, from, to}]` on each outfit and
   retires the old piece with `replacedBy`. Undo appears in the toast.

If nothing in the closet can take its place, **Not got one yet: add to Shopping** makes a "Replace:" gap
(`replaces` = the old piece, plan = the outfits it left). **Bought it** on a wishlist item for that gap swaps the new
piece in; **Use a piece I own…** on the gap does the same with something you already have.

## Where it starts

- The item panel: **Replace…** next to Retire, on any item that is in outfits (live or retired).
- The toast after **Retire**, when outfits retired with the piece.
- A draft item that looks like a retired piece with outfits waiting: **Replaces #NNN?** in its panel, and the toast
  after Approve.
- A retired outfit's panel: **Replace #NNN…** under "Retired with".
- A "Replace:" gap on Shopping (above).

## Decisions (2026-12-09)

- **Status after a swap depends on the match.** Same type and a close colour (`sameKind` in `index.html`): outfits
  keep their status and retired ones come back to `prevStatus`. Otherwise they go to Needs review.
- **The old piece is always retired** when it is replaced.
- **Older images are badged, the cover stays.** Photos and renders from before the latest swap show "Older" in the
  gallery; the outfit panel notes when the main image is older and points to Try on in Gemini.
- **Undo** per outfit: **Undo the last swap** in the outfit panel puts the old piece back (a retired one retires the
  outfit again).
- Reviews go stale on their own, because `itemIds` changed.

## Not built

- **Interchangeable pieces**: an outfit slot that accepts any of a set ("any white oxford"), so two equivalent pieces
  both count. A bigger change to `itemIds`, matching and the wear log.
- A swap marker on outfit cards: swaps show in the outfit panel only.
