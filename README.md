# Wardrobe manager

A single-page wardrobe catalogue with outfits, shopping gaps and an AI stylist. It runs as a
[Claude artifact](https://claude.ai) (live, editable, with Claude built in) and as a read-only
offline copy you open by double-clicking `index.html`. Downloaded fresh, it opens on a demo wardrobe
of made-up clothes, so you can look around before setting it up.

- **Outfits**: build them from your closet, from a photo of yourself, or ask the stylist for three
  ideas for an occasion and temperature. **Ask review** gives an honest score against your style brief.
- **Closet**: every garment with a cut-out photo, colours, formality, warmth, seasons and occasions.
  Add an item with several photos (front, label, details); Claude describes it, picks the main
  photo and crops it. Any image can be cropped in the app, or marked for Claude to take its
  background off with `tools/cutout.py`.
- **Shopping**: gaps worth filling, each with its plan (the outfits it would complete). **Find options**
  has Claude look for real pieces in shops; add the ones you like to your wishlist, or add your own from a
  shop or influencer link or a photo, each marked as the fix for a gap. **Style it** builds outfits with a
  wishlist piece from your closet (under Outfits → Potential) and says whether it is worth buying; **Try on
  in Gemini** hands Gemini the prompt and photos for an image of you wearing it. Also: suggestions for what
  to retire, orphans and unworn items.
- **Profile**: sizes, measurements, fit notes, style brief, colour palette and the "fashion guru"
  that reviews judge against.

The offline copy and the demo show every button the live app has, in the same place. The ones that need
Claude or the artifact's storage are greyed out; hover one to see what it does.

## What is in this repo, and what is not

The repo holds only the app. Everything personal is git-ignored and stays on your machine
(and in your artifact's private storage):

| File / folder | In git? | What it is |
| --- | --- | --- |
| `index.html` | yes | The app. |
| `config.example.js` | yes | Template for your personal details. |
| `demo/` | yes | The demo wardrobe: made-up data and drawn garments. |
| `docs/` | yes | [Workflows](docs/workflows.md) you run with Claude, the [data model](docs/data-model.md), and [running it outside claude.ai](docs/porting.md). |
| `tools/build_offline.py` | yes | Turns a JSON export into `data.js`. |
| `tools/build_demo.py` | yes | Rebuilds `demo/`. |
| `tools/cutout.py` | yes | Takes the background off photos (local model). |
| `config.js` | **no** | Your details: name, about, goals, sizes, occasions. |
| `data.js` | **no** | Your catalogue for the offline copy. |
| `items/`, `me/`, `synced/`, `inbox/` | **no** | Your photos. |

`.gitignore` is an allowlist: it ignores everything except the files above, so new personal files
never get committed by accident.

## Set it up for yourself

1. **Fill in your details.** Copy `config.example.js` to `config.js` and fill in the fields. Every
   field is optional; empty ones fall back to neutral wording. The stylist prompts use them, so the
   more specific your `about`, `goals` and `keepRules`, the better the suggestions.
2. **Publish the artifact.** In Claude (claude.ai or Claude Code), ask Claude to publish
   `index.html` as an artifact with `config.js` as a supporting file, with these capabilities:
   `db` (the catalogue), `assets` (photos), `sample` (Claude for tagging and the stylist, with
   images), `user`, and optionally `mcp` with Google Drive (for the offline sync button).
3. **Add clothes.** Open the artifact and use **+ Add item**: pick all the photos of one garment
   (the whole front on a plain background, plus the care label and any details). Claude reads them
   together, fills in the details, picks the main photo and crops it. The item lands in
   **Needs review**; you check it, adjust the crop if needed, and approve it. For many garments at
   once, or for product links, see [the workflows](docs/workflows.md).
4. **Offline copy (optional).** Keep this folder in Google Drive, set the Drive folder in the app's
   offline settings (ask Claude), and press **Sync offline copy to PC**. It writes `data.js` and new
   photos next to `index.html`, which you can then open without internet. It is also your backup.

## If the artifact is lost

Your offline copy (`data.js` plus the photo folders) holds everything: items, outfits, gaps, profile, reviews
and photos. Publish `index.html` as a new artifact (step 2), open it, and press **Restore from offline
copy** on the empty closet. Pick `data.js`, then the whole wardrobe folder. Details are in
[the workflows](docs/workflows.md#restore-into-a-new-artifact).

## Working on the app

Edit `index.html`, check it offline (it reads `config.js` and `data.js` if they exist), then
republish the artifact from the same file. Your data lives in the artifact's database, so
republishing the page does not touch it. Any new button that changes data needs the class `w` so the
offline copy shows it greyed out: see [keeping the modes aligned](docs/porting.md#keeping-the-modes-aligned).
