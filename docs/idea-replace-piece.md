# Idea: replace a piece in every outfit

Status: **design note, not built** (2026-12-09). Open decisions are at the end.

## The problem

Outfits are tied to the exact garments in them. When a piece wears out or you get rid of it (a white oxford,
black jeans, a pair of boots), you retire it, and every outfit that used it retires with it. Often you then
buy a near-identical replacement, but the old outfits stay retired. To get them back you have to rebuild them
one by one.

## What already exists

- Retiring an item retires every draft or active outfit that uses it, with `retiredBy` = that item's id and
  `prevStatus` = where the outfit was. Restoring the item restores those outfits (`upkeepOutfits` in `index.html`).
  So the app already knows which outfits a missing piece stranded.
- An outfit's `review` shows as stale when its `itemIds` no longer match `review.itemIds`, so a changed outfit
  asks for a new review without any extra work.
- A gap's `plan.outfits` already describes "closet pieces this missing piece completes", and **Bought it**
  already closes a gap and turns a wishlist item into a draft.

## Proposal

### 1. "Replace with…" on an item

In the item panel, on a live or retired item:

1. You pick the new piece. Closet items with the same `category` and `subcategory` come first, ordered by
   how close their `colors` are, so a white shirt is offered for a white shirt. Any item can still be picked.
2. The app lists every outfit that uses the old piece: in rotation, Needs review, and the ones it retired
   (`retiredBy` = the old item). All are ticked by default; you untick the ones to leave alone. Outfits you
   retired by hand (`retiredBy: null`) and deleted outfits are not listed.
3. On confirm, each ticked outfit gets the new id in place of the old one in `itemIds` (or in `coatId` when the
   piece is a coat), keeping its position. An outfit the old piece had retired goes back to its `prevStatus`
   with `retiredBy` and `prevStatus` cleared.
4. Each changed outfit records the swap so it can be undone and shown on the card ("#012 → #087"):

   ```
   outfit.swaps: [{at, from, to}]   // item ids, newest last
   ```

   Undo puts `from` back into `itemIds` (and re-retires the outfit if `from` is still retired).

The control is a write (`w` class, greyed out in the offline and demo modes, with a `title` saying what it does).

### 2. What follows from a swap

- **Review:** goes stale automatically, as above. No new code.
- **Photos and renders** still show the old piece. Mark them, e.g. `images[].before: <swap at>` or work it out from
  `image.at < swap.at`, show an "older version" badge, and stop using them as the cover. **Try on in Gemini**
  then makes a fresh render with the new piece.
- **Wear log:** `wears` stays on the items, so the old piece's history is kept and the new one starts fresh.

### 3. Other ways in (optional)

These reuse the same action with the outfit list pre-filled:

- **When a new item is approved** (draft → active): if a retired item has the same `subcategory` and a close
  primary colour, and that item stranded outfits, show "Replaces #012 white oxford? Brings back 6 outfits."
- **From Shopping:** retiring a piece that strands outfits can offer a gap "Replace: white oxford" with those
  outfits as its `plan`. **Bought it** on that gap runs the replacement with the bought item.
- **From the Retired tab:** an outfit retired by a piece shows "Replace #012…" next to its reason.

## Open decisions

1. **Where to start:** only the item-panel action, or also the "looks like a replacement" prompt on approval,
   the Shopping gap and the Retired tab?
2. **Status after a swap:** keep the outfit's status, or send it back to Needs review (`draft`) so you check
   it? A near-identical replacement can keep it; a merely similar one may change the look. Possibly: keep it
   when subcategory and colour match, otherwise Needs review.
3. **The old piece:** retire it automatically on replace, or leave it alone? Leaving it alone covers owning two
   white shirts and moving only some outfits.
4. **Interchangeable pieces** (out of scope for now): an outfit slot that accepts any of a set ("any white
   oxford"), so two equivalent pieces both count. Bigger change to `itemIds`, matching, and the wear log.
5. **Old images:** badge them and drop them as the cover, or keep them as they are?

## If built

- New field `swaps` (and any image marker) goes into `docs/data-model.md` and `tools/build_demo.py` (rebuild `demo/`).
- A chat version ("replace #012 with #087 in all outfits") would go into `docs/workflows.md`, doing the same
  writes as the button.
