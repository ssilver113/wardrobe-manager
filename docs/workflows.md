# Workflows you run with Claude

Some jobs are too big or too fiddly for a button, so you ask Claude for them in chat (Claude Code opened on
this folder, or a claude.ai chat that can reach the artifact). Claude reads and writes the artifact's database
(`items`, `outfits`, `gaps`, `meta/profile`, `meta/offline`) and its asset store directly. The field names are
in [data-model.md](data-model.md).

Say the phrase in bold and Claude follows the steps below. To give Claude these steps in your own copy, paste
this file into your project's `CLAUDE.md` or point it here.

Three rules hold for all of them:

- Anything Claude adds arrives as a **draft** (`status: "draft"`, items also `taggedBy: "claude"`). You approve
  it in the app, under **Needs review**. Wishlist items are the exception: they stay `wishlist` until you
  press **Bought it**.
- Claude never overwrites a value you set yourself, and never changes `mainId` / `cover` (the image shown
  everywhere) unless you ask.
- An outfit Claude writes holds only the clothes worn indoors in `itemIds`. A coat or jacket (`outerwear`) goes
  in `coatId` as the one to wear over it outside, never among the pieces.

## "Process the inbox"

For many garments at once. Drop loose photos into `inbox/`: several per garment (front, back, care label, details).

1. Claude looks at every photo and **groups them by garment**, then shows you the grouping (file names per
   proposed item, with a short name for each). Nothing is logged until you confirm or correct it.
2. For each group it describes the garment with the same fields the in-app tagger uses (`tagPrompt` /
   `cleanTag` in `index.html`), reading brand, size and material from any label photo.
3. It picks the main photo (whole garment, front) and a crop box around the garment with a small margin.
4. It uploads the photos (main first) and the cropped main to the artifact's assets, then writes the item as a
   draft: `photoIds` = main photo, its crop right after it, then the rest; `photoInfo` marks the crop
   (`{kind: "crop", src, box}`); `mainId` = the crop; `num` = the next free number.
5. It moves the processed files from `inbox/` into `items/NNN-slug/` and tells you how many drafts are waiting.

## "Process links"

For things you bought online. Paste product links into `inbox/links.txt`, one per line, optionally followed
by a note: `https://… size M, paid 39.95, bought 2026-10`. Lines starting with `#` are comments.

1. Claude reads each product page (structured data first: JSON-LD `Product`, `og:` tags): name, brand, colour,
   material, price and currency, SKU, and the photos **for the colourway you bought**. It asks when the
   colourway is unclear.
2. It matches each link to an item you already have, or marks it as a new draft, and shows you the list
   (link → `#NNN name` or "new draft", price, colourway). Nothing is written until you confirm.
3. Price = what you paid: the note's figure wins, else the page's price. `purchased` comes from the note only.
4. It saves up to 4 shop photos (packshots first) to the artifact's assets as `refIds`, never `photoIds`:
   your own photos stay the main image.
5. Existing item: it adds `source` and `refIds` and fills only empty fields. New item: a draft with the
   tagger's fields, `source` and `refIds`.
6. It keeps copies as `items/NNN-slug/shop-1.jpg`…, deletes the processed lines from `links.txt` and tells you
   what changed.

Things you haven't bought go on the wishlist instead: paste them in the app (Shopping → Wishlist → **Add to
wishlist** → From a link) and use "Process the wishlist".

## "Find options"

For gaps. The app can't search shops, so **Find options** on a gap only queues the request (`findReq`, with your
optional note); the gap shows "Waiting for Claude". Scope: every open gap with a `findReq`.

1. Claude reads the gap (`name`, `why`, `budget`, `plan`, the note) and searches shops that deliver to you for
   3-4 real pieces that fit: different takes where it can (a safe one, a sharper one, a cheaper one), in stock,
   in your size where the shop shows it, around the budget. If `secondHand` is set in `config.js` (e.g. `"Vinted"`),
   it also searches that marketplace in your size (its site usually blocks fetching, so in the browser) and adds
   1-2 good listings on top, unless your note says new only.
2. For each it reads the product page (structured data first, like "Process links") and saves **one** shop photo
   (the packshot) to the artifact's assets.
3. It appends them to the gap's `options`: `{id, name, brand, store, url, price, imageId, desc, sku, colorway, tag,
   at}`. `price` is the current price in your currency; `desc` is one or two sentences on the cut and fabric and
   how it fits the gap; `tag` holds the tagger's fields (`tagPrompt` / `cleanTag`). It never touches options that
   are already there. A second-hand listing also gets `secondHand: true`, `size` and `condition` as listed, and
   its `price` includes the marketplace fee and shipping to you; listings sell fast, so `at` is the date seen.
4. It clears `findReq` and tells you which gaps got options.

You look them over under the gap (photo, price, link, description) and press **Add to wishlist** on the ones you
like (it becomes a wishlist item for that gap, with the photo, price and link) or **Dismiss**.

## "Process the wishlist"

Does the web work the app can't for single wishlist items: reading pages, finding shops, saving their photos.
Scope: every wishlist item (`status: "wishlist"`, not deleted) with a `wishReq`. The app shows them as
**Waiting**.

1. **`wishReq: "link"`, a shop page** (`source.url`): Claude reads it like "Process links" (structured data
   first) and fills the item: the tagger's fields (`tagPrompt` / `cleanTag`), a shop-style `name`, `brand`,
   `listPrice` (the current price, in your currency), `source` (`url`, `store`, `sku`, `colorway`) and up to 4
   shop photos as `refIds` (packshots first), with `mainId` = the best packshot. `wishNote` says which colourway
   or size you meant; it asks when that's unclear.
2. **`wishReq: "link"`, a post** (Instagram, Pinterest, TikTok, a blog, a lookbook): Claude opens it (the
   browser, signed in as you, when fetching is blocked), saves the photo to the item's `refIds` with
   `photoInfo[id] = {kind: "inspo"}`, crops the piece (`wishNote` says which one when there are several) as a
   `crop` right after it and makes the crop `mainId`. It describes the piece with the tagger's fields, then does
   step 3 for it.
3. **`wishReq: "find"`** (you pressed **Find where to buy**): Claude searches shops that deliver to you for this
   exact piece, or the closest match, and fills `listPrice`, `source` and the shop photos as in step 1. An inspo
   photo stays where it is. With `secondHand` set it checks that marketplace too and shows a clearly cheaper
   listing in your size next to the shop option, for you to pick.
4. It shows you what it found (item → product, price, shop) before writing.
5. It clears `wishReq` on each processed item. It never changes `status`, `gapId` or anything you typed, and
   never makes outfits: press **Style it** in the app for those (it starts from the gap's plan).
6. It saves the shop photos as `items/NNN-slug/shop-1.jpg`… and tells you what changed.

## "Process cut-outs"

Takes the background off images with `tools/cutout.py` (a local model, ~1 GB on first run, ~15-20 s per image).

Scope: every image you pressed **Remove background** on in the app (they show as "✂ Waiting"; their ids are in
the item's or outfit's `cutReq`). "Cut out the outfit renders" means every outfit render without a cut-out yet.

1. Claude saves each source image from the artifact's assets into an empty scratch folder.
2. It runs `uv run tools/cutout.py <files…> --out <scratch>/cut`.
3. It looks at every cut-out on a dark background (hair, gaps between arms and legs, light clothes, shoes,
   laces) and skips bad ones, leaving them in `cutReq`.
4. It uploads the good ones and inserts each right after its source: outfits get
   `{id, kind: "cutout", src, at, floor}` in `images` (`floor` = the `floor={…}` the tool printed for it: where
   the feet stand, so the shadow under the cut-out sits right); items get the id in the same list as the source (`photoIds` or
   `refIds`) plus `photoInfo[id] = {kind: "cutout", src}`. It removes the source from `cutReq`.
5. It tells you which items and outfits got one, and which were skipped. A cut-out never becomes the main
   image by itself: press **Make main** on it in the app.

## "Replace #NNN with #MMM"

For swapping a piece from chat, for example after logging a new pair of jeans. It does what **Replace** in the app does.

1. Claude reads the two items and lists the outfits that use the old one: live ones with it in `itemIds` (a coat: pinned as
   `coatId`) and the ones it retired (`retiredBy`). It shows them, says which keep their status (same type and a close
   colour) and which go to Needs review, and waits for you to confirm or leave some out.
2. For each confirmed outfit it puts the new id in place of the old one (keeping the order; a coat goes in `coatId`),
   recomputes `formality`, appends `{at, from, to}` to `swaps`, and sets the status: kept, or back to `prevStatus` for one the
   old piece retired (clearing `retiredBy`, `prevStatus`, `retiredAt`), or `draft` when the pieces differ. It never touches
   images, `cover` or `review`.
3. It retires the old item with `replacedBy` = the new id and `retiredWhy` naming it, and closes a live gap whose
   `replaces` is the old item as `bought` with `boughtId`.

## "Refresh the guru"

`meta/profile.guru` is what **Ask review** judges outfits against (shown on Profile). Claude re-reads your
inspiration sources (for example your Pinterest boards and an archive of looks you like) plus current-season
coverage, and rewrites three separate parts, in the second person:

- `taste`: what you are drawn to.
- `outside`: an outside eye that ignores your taste.
- `drift`: where your taste may be slipping.

It sets `updatedAt` and lists what it read in `sources`.

## "Sync the offline wardrobe"

The app's **Sync offline copy to PC** button (Profile → Data) writes `data.js` and every image the
offline copy doesn't have yet (photos, shop photos, crops, cut-outs, renders, shopping options, deleted items too)
into `synced/` through your Google Drive connector. Where the view can't send files, images over about 700 KB are
made smaller to fit; a later sync from a view that can replaces them. The button says how many photos failed and why, and retries them on the
next press. Claude can do the same from chat. Without Drive, export the JSON backup and run
`python tools/build_offline.py export.json`.

## Restore into a new artifact

If the artifact is lost, or you start a fresh one:

1. Publish `index.html` as a new artifact (see the README for the capabilities).
2. Open it. While the closet is empty it offers **Restore from offline copy** (on the empty closet and under
   Profile → Data).
3. Pick `data.js` (or a JSON backup), then the whole wardrobe folder, and press **Restore**. Photos are matched by
   their full path in the catalogue (`synced/…`, `items/…`, `outfits/…`, `me/…`); the panel says how many it found.
   Items, outfits, gaps,
   the profile, reviews and the guru come back. Photos are uploaded again and every reference is updated
   to the new ids.
4. Ask Claude to set the Drive folder for the offline sync again (`meta/offline.folderId`, `syncedFolderId`).

If a restore stops halfway, the closet is no longer empty and the button hides. Ask Claude to finish from
`data.js`: it writes the missing docs with the same ids.
