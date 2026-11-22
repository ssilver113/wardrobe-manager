"""Turn a JSON export of the wardrobe into data.js for the offline copy.

The app's "Sync offline copy to PC" button normally writes data.js straight to Google Drive.
Use this script instead when you have a JSON export (e.g. from "Copy JSON backup").

Usage: python build_offline.py <export.json> [outdir] [app_url]
  export.json = {"items":[...],"outfits":[...],"gaps":[...],"profile":{...},"photos":{assetId: "synced/x.jpg"}}
  outdir      = folder that holds index.html (default: the repo root, one level up from this script)
  app_url     = link to your claude.ai copy of the app, shown on the offline page (optional;
                config.js appUrl is used when this is empty)
"""
import datetime
import json
import os
import sys

if len(sys.argv) < 2:
    sys.exit(__doc__)

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
app_url = sys.argv[3] if len(sys.argv) > 3 else ""

with open(src, encoding="utf-8") as f:
    d = json.load(f)
d.setdefault("photos", {})
d["syncedAt"] = datetime.datetime.now().astimezone().isoformat(timespec="minutes")
if app_url:
    d["appUrl"] = app_url

os.makedirs(out, exist_ok=True)
js = "window.WARDROBE_OFFLINE=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n"
with open(os.path.join(out, "data.js"), "w", encoding="utf-8") as f:
    f.write(js)
print("items", len(d.get("items", [])), "outfits", len(d.get("outfits", [])), "photos", len(d["photos"]))
