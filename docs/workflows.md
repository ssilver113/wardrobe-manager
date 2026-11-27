# Workflows you run with Claude

Some jobs are too big or too fiddly for a button, so you ask Claude for them in chat (Claude Code opened on
this folder, or a claude.ai chat that can reach the artifact). Claude reads and writes the artifact's database
(`items`, `outfits`, `gaps`, `meta/profile`, `meta/offline`) and its asset store directly. The field names are
in [data-model.md](data-model.md).

Say the phrase in bold and Claude follows the steps below. To give Claude these steps in your own copy, paste
this file into your project's `CLAUDE.md` or point it here.

Two rules hold for all of them:

- Anything Claude adds arrives as a **draft** (`status: "draft"`, items also `taggedBy: "claude"`). You approve
  it in the app, under **Needs review**.
- Claude never overwrites a value you set yourself, and never changes `mainId` / `cover` (the image shown
  everywhere) unless you ask.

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

## "Process cut-outs"

Takes the background off images with `tools/cutout.py` (a local model, ~1 GB on first run, ~15-20 s per image).

Scope: every image you pressed **Remove background** on in the app (they show as "✂ Waiting"; their ids are in
the item's or outfit's `cutReq`). "Cut out the outfit renders" means every outfit render without a cut-out yet.

1. Claude saves each source image from the artifact's assets into an empty scratch folder.
2. It runs `uv run tools/cutout.py <files…> --out <scratch>/cut`.
3. It looks at every cut-out on a dark background (hair, gaps between arms and legs, light clothes, shoes,
   laces) and skips bad ones, leaving them in `cutReq`.
4. It uploads the good ones and inserts each right after its source: outfits get
   `{id, kind: "cutout", src, at}` in `images`; items get the id in the same list as the source (`photoIds` or
   `refIds`) plus `photoInfo[id] = {kind: "cutout", src}`. It removes the source from `cutReq`.
5. It tells you which items and outfits got one, and which were skipped. A cut-out never becomes the main
   image by itself: press **Make main** on it in the app.

## "Refresh the guru"

`meta/profile.guru` is what **Ask review** judges outfits against (shown on Profile). Claude re-reads your
inspiration sources (for example your Pinterest boards and an archive of looks you like) plus current-season
coverage, and rewrites three separate parts, in the second person:

- `taste`: what you are drawn to.
- `outside`: an outside eye that ignores your taste.
- `drift`: where your taste may be slipping.

It sets `updatedAt` and lists what it read in `sources`.

## "Sync the offline wardrobe"

The app's **Sync offline copy to PC** button (Profile → Data) writes `data.js` and any new photos into
`synced/` through your Google Drive connector. Claude can do the same from chat, or copy photos the button
skipped (the offline page tells you how many are missing). Without Drive, export the JSON backup and run
`python tools/build_offline.py export.json`.

## Restore into a new artifact

If the artifact is lost, or you start a fresh one:

1. Publish `index.html` as a new artifact (see the README for the capabilities).
2. Open it. While the closet is empty it offers **Restore from offline copy** (on the empty closet and under
   Profile → Data).
3. Pick `data.js` (or a JSON backup), then the `synced/` folder, and press **Restore**. Items, outfits, gaps,
   the profile, reviews and the guru come back. Photos are uploaded again and every reference is updated
   to the new ids.
4. Ask Claude to set the Drive folder for the offline sync again (`meta/offline.folderId`, `syncedFolderId`).

If a restore stops halfway, the closet is no longer empty and the button hides. Ask Claude to finish from
`data.js`: it writes the missing docs with the same ids.
