# Data model

Everything lives in the artifact's `db` (a small document store), with images in its asset store. The offline
copy (`data.js`) and the JSON backup hold the same documents, with each document's `id` included.

| Where | What |
| --- | --- |
| `items/<id>` | One garment. |
| `outfits/<id>` | One outfit. |
| `gaps/<id>` | One shopping gap or suggestion. |
| `meta/profile` | Sizes, measurements, fit notes, style brief, palette, guru, reference photos. |
| `meta/offline` | Offline sync settings: Drive `folderId`, `syncedFolderId`, `photos` (asset id → `synced/…` path), `small` (asset id → Drive file id of a copy made smaller to fit, replaced by the original when the view can send files), `missing` (images the last sync couldn't copy), `lastSync`. |

Images are stored by asset id; the page shows one at `/_blob/<id>` (offline: the path in `data.js` `photos`).

## Items

| Field | Meaning |
| --- | --- |
| `num` | The number you see and search (`#012`). Never reused, even after a delete. |
| `name`, `category`, `subcategory` | `category` is one of `top`, `layer`, `outerwear`, `bottom`, `shoes`, `accessory`. `accessory` = a belt, tie, scarf or bag worth cataloguing (everyday plain belts aren't: see the profile's `belts`); it shows under All and can be one of an outfit's pieces. `outerwear` = coats and jackets you put on to go outside: the closet lists them under All and under their own **Outdoor** chip, and they are never an outfit's pieces (see `coatId`). |
| `brand`, `size`, `material`, `fit`, `pattern` | `pattern`: `solid`, `stripe`, `check`, `print`, `texture`, `other`. |
| `colors` | `[{name, hex}]`, primary first, at most two. |
| `formality`, `warmth` | 1-5. Formality: Lounge, Casual, Smart casual, Business, Formal. Warmth = how warm the piece keeps you (fabric, weight, lining), never its colour: Summer-light, Light, Medium, Warm, Winter-heavy. |
| `seasons`, `occasions`, `details`, `tags`, `notes` | Lists and free text. `occasions` = what you are doing (default list: `everyday`, `work`, `evening out`, `formal`, `active`; yours is in `config.js`). How dressed up is `formality`, never an occasion. Older names (`office`, `travel`, `date night`, `formal event`, `event`, `outdoor`, `smart casual`) are rewritten on load unless they are in your own list. `occasion-kept` in `tags` = never suggest retiring it. |
| `status` | `active` (In rotation), `draft` (Needs review), `wishlist`, `retired`. |
| `taggedBy` | `"claude"` when Claude filled it in. |
| `fav` | Favourite: the star beside the name in the item panel; also shows on its closet card. |
| `price`, `purchased` | Price **paid**, in your currency; month bought, `YYYY-MM`. |
| `wears` | Dates worn, `YYYY-MM-DD`. |
| `source` | Product page: `{url, store, sku, colorway}`. |
| `suggest` | A pending suggestion, e.g. `{type: "retire", why, by, at}`. `keptAt` = you chose to keep it. |
| `gapId` | Wishlist: the gap this piece would fix (optional). |
| `listPrice` | Wishlist: the shop's price now. `price` stays the price paid, set when you press **Bought it** (with `purchased`, `boughtAt`). |
| `wishReq` | Wishlist work waiting for Claude ("process the wishlist"): `link` = read the pasted link in `source.url`, `find` = find where to buy this exact piece. `wishNote` = your note (colourway, size, which piece in a post). |
| `worth` | Wishlist: **Style it**'s verdict, `{at, score 1-10, text, outfits}`. |
| `deletedAt` | Set when you press Delete: the item is hidden everywhere (and so is any outfit that uses it), but keeps its data. |
| `replacedBy` | Set by **Replace**: the item that took this one's place in its outfits. The item is retired at the same time, with `retiredWhy` naming the new one. |

### Item images

- `photoIds`: every image of the garment you have: your own photos plus crops, cut-outs and renders.
- `refIds`: the shop's photos, plus someone else's photos of the piece (influencer, model, street: `inspo`). Never
  mixed into `photoIds`.
- `photoInfo: {<id>: {kind, src, box}}` marks images that aren't plain photos: `kind` is `crop` (with `src` =
  the image it was cut from and `box: {x, y, w, h}` in fractions 0-1), `cutout`, `render` or `inspo`. No entry = your
  own photo (in `photoIds`) or a shop photo (in `refIds`). A crop or cut-out sits right after its source in the same list.
- `mainId`: the image shown everywhere. Unset or gone → `photoIds[0]`, else `refIds[0]`.
- `cutReq`: images waiting for a background removal ("process cut-outs").
- Legacy `cutoutId`, `cropId` + `crop` are still read and cleared on the next image change.

Photos sent to Claude (describing, fixing, reviews) are your own **uncropped** photos, the main image's source
first; else the shop photos; else the main image (`bestPhotos` in `index.html`).

## Outfits

| Field | Meaning |
| --- | --- |
| `num`, `name`, `itemIds` | `itemIds` = the pieces, the clothes worn indoors. Never a coat or jacket: the app moves one it finds there to `coatId` on load. |
| `coatId` | The coat or jacket pinned as its usual one to wear over it outside (optional). The outfit's **Outdoor** row shows it first, then the coats that suit the outfit, worked out from season, formality, warmth, occasions and the palette (`coatsFor` in `index.html`; none for summer-only outfits). **Wore it today** logs a wear on it too; **Try on in Gemini** adds it only when you tick it. |
| `status` | `draft` (Needs review), `active` (In rotation), `retired`. Older `idea` / `approved` / `favourite` are rewritten on load. |
| `fav`, `rating` | Favourite (the star beside the name in the outfit panel); 0-5. |
| `occasions`, `seasons`, `notes`, `wears` | As on items. |
| `retiredBy`, `prevStatus` | Retired because that item was retired; restoring the item puts it back to `prevStatus`, and so does replacing it (see `swaps`). Retired by hand: `retiredBy: null`. |
| `swaps` | `[{at, from, to}]` (item ids, newest last): pieces swapped in by **Replace**. Photos and renders from before the latest swap are badged Older in the gallery (they show the old piece); they stay, including as the cover. **Undo the last swap** in the outfit panel puts `from` back. |
| `images` | `[{id, kind, at, src?, box?, coat?, floor?}]`, kind `photo` (you wearing it), `render`, `crop`, `cutout`. `coat: true` = you wear a coat over the outfit in it (badged 🧥 in the gallery, set with **Shows a coat**); its crops and cut-outs count as with coat too. `floor: {x, y, w, h}` on a cut-out = where its floor shadow goes (centre and size as fractions of the cut-out's width and height), measured from the feet by `tools/cutout.py`; without it the app uses a default. |
| `cover` | The image id shown on the card, or `"board"` for the flat-lay. |
| `cutReq` | Images waiting for a background removal. |
| `review` | The latest **Ask review**: `{at, score 1-10, verdict wear/tweak/rethink, summary, lenses: {brief, taste, outside, fit}, weaknesses, fixes, drift, itemIds, photos, renders}`. Stale once `itemIds` change. |
| `source` | `manual`, `photo`, `stylist`, `fix`, `wishlist` (from **Style it**). |
| `deletedAt` | As on items. |

A **potential outfit** is one with a wishlist piece in `itemIds` (or a wishlist coat as `coatId`). It is worked out, not stored: it shows under
Outfits → Potential (never In rotation or Needs review) until that piece is bought, then it is an ordinary draft.

**Replace** (an item's panel, a retired outfit's panel, the toast after Retire, a "Replace:" gap) swaps a new piece in for an
old one in the outfits you tick: live outfits with the old piece (a coat: pinned as `coatId`) and the ones it retired.
A near-identical new piece (same type and a close colour: `sameKind` in `index.html`) keeps each outfit's status and
brings retired ones back to `prevStatus`; anything else sends them to Needs review. Each outfit gets a `swaps` entry, the
old item retires with `replacedBy`, and reviews go stale because `itemIds` changed. A draft item that looks like a retired
piece with outfits waiting offers **Replaces #NNN?** in its panel, and again after Approve.

## Gaps

`{name, why, priority 1-3, unlocks, budget, status, links: [{label, url, price}], source, suggestCover, boughtId, plan, findReq, options}`.
`status`: `suggested` (from a re-analysis), `open`, `bought`, `covered`, `dropped`. `boughtId` = the wishlist item
bought for it. The wishlist items meant to fix a gap are the ones whose `gapId` points at it.
`replaces` = a retired item: a **Replace:** gap (`source: "replace"`), made from the Replace panel when you have nothing to swap in
yet. **Bought it** on a wishlist item for it swaps the new piece into the outfits the old one left; **Use a piece I own** does the same
with something already in the closet and closes the gap.

| Field | Meaning |
| --- | --- |
| `plan` | `{at, outfits: [{itemIds, note}]}`: outfits from your closet the missing piece would complete (`itemIds` = the other pieces). Written by **Re-analyze** for new gaps and by **Work out the plan**. `unlocks` = how many. |
| `findReq` | `{at, note}`: you pressed **Find options**; waiting for Claude in chat ("find options"). |
| `options` | What Claude found: `[{id, name, brand, store, url, price, imageId, desc, sku, colorway, tag, at, addedId, secondHand, size, condition}]`. `secondHand: true` = a one-off listing on a second-hand marketplace (`config.js` `secondHand`), with `size` and `condition` as listed; the card shows them plus the date seen, and **Add to wishlist** carries the size and condition over. `price` in your currency; `imageId` = one shop photo in the asset store; `tag` = the tagger's fields (`category`, `subcategory`, `colors`, `pattern`, `material`, `details`, `formality`, `warmth`, `seasons`, `occasions`). **Add to wishlist** makes a wishlist item from it and sets `addedId`; **Dismiss** removes it. |

## Profile (`meta/profile`)

`sizes` and `measurements` are `[[label, value]]`; `measuredYear`; `fitNotes` (list); `styleBrief` (text);
`palette` (`[{name, hex}]`); `belts` (text: your everyday belts, e.g. "plain slim leather, black or brown". Renders
add a plain belt like these wherever the waist shows, coloured to the shoes, and reviews never ask for one; a special
belt is catalogued as an `accessory` item and added to the outfits it belongs in); `guru` (`{updatedAt, sources, taste, outside, drift}`); `refPhotoIds` (reference
photos of you, for renders); `lastReanalysis`; `migrations`.
