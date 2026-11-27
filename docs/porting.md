# Running it outside claude.ai

The app is one file, `index.html`, and it runs in three modes:

| Mode | When | What works |
| --- | --- | --- |
| **Live** | Published as a Claude artifact | Everything. |
| **Offline copy** | `data.js` next to `index.html` (written by **Sync offline copy to PC**) | Browsing, search, filters, panels, weather (Open-Meteo). Read-only. |
| **Demo** | No `data.js` and not on claude.ai (a fresh download) | The offline mode, showing a made-up wardrobe from `demo/`. |

The offline and demo modes show every control the live app has, in the same place. The ones that need the
artifact are greyed out; hovering shows what they do, and tapping says they work in the Claude app.

## What the artifact provides

Everything the page needs from claude.ai goes through `window.claude.use(name)`. To run the full app
somewhere else, replace these five with your own:

| Capability | Used for | In `index.html` | A replacement |
| --- | --- | --- | --- |
| `db` | All documents: `collection(name).onSnapshot`, `doc(id).get/set/update`, `doc("meta/profile")` | `init()`, every save | Firestore (same API shape), PocketBase, or IndexedDB with a small wrapper |
| `assets` | Photo uploads: `upload(blob)` → `{id}`; images served at `/_blob/<id>` | `uploadImage`, crops, restore | Any object storage; change `blob()` to build the URL |
| `sample` | Claude calls: `sample.json(prompt, {images, modelTier})` for tagging, crops, the stylist, fixes, re-analysis and reviews; `sample.limits()` | `describeItem`, `reviewOutfit`, stylist, `reanalyze` | The Claude API (Messages, JSON output, image input), called from a small backend that holds the key |
| `mcp` → Google Drive | **Sync offline copy to PC** (`create_file`, `search_files`, `update_file`, `trash_file`) | `gd()`, sync handler | Write `data.js` and `synced/` to disk directly, or keep using `tools/build_offline.py` |
| `mcp` → Xweather | The weather strip | `wxXweather` | The offline mode already uses Open-Meteo (free, no key) |

`user` is declared but only identifies the viewer. The prompts are in the page next to each feature, so they
come with the file.

A port that keeps the db and assets shapes can load an existing catalogue straight from `data.js` (the format is
`window.WARDROBE_OFFLINE = {items, outfits, gaps, profile, photos, syncedAt}`) and the `synced/` photos.

## Keeping the modes aligned

When you add a control that writes anything (to the db, the assets, or Claude):

- Give it the class `w`, or put it inside an element with class `w`. The read-only modes then show it greyed out
  with its `title` as the explanation. Retire/keep decisions (`data-dec`) are covered too.
- Give it a `title` that says what it does in one sentence. That is the tooltip in all modes and the message
  in the read-only ones.
- Render it in every mode. Don't wrap it in `OFF ? "" : …`; let the handler ignore clicks when `OFF` is set.
- If a new field matters, add it to [data-model.md](data-model.md) and to `tools/build_demo.py`, then rebuild
  the demo with `python tools/build_demo.py`.
- A new chat workflow goes in [workflows.md](workflows.md).
