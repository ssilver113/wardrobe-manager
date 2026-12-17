"""Build the demo wardrobe in demo/: a made-up catalogue (demo/data.js) with simple drawn garments (demo/img/*.svg).

index.html shows it when there is no data.js and the page is not running on claude.ai, so a fresh download
from GitHub opens on a full, browsable app instead of an empty page. Nothing in it is real.

Usage: python tools/build_demo.py   (rewrites demo/ next to index.html)
"""
import datetime
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "demo")
IMG = os.path.join(OUT, "img")
TODAY = datetime.date(2026, 11, 20)
NOW_MS = int(datetime.datetime(2026, 11, 20, 12, 0).timestamp() * 1000)
DAY = 86400000


def days_ago(n):
    return (TODAY - datetime.timedelta(days=n)).isoformat()


def darker(hex_, f=0.72):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    if r + g + b > 600:  # white-ish: a grey outline so it shows on light backgrounds
        return "#a9a9a2"
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


# ---- garment drawings (viewBox 400 x 480, transparent background, like a cut-out) ----
TEE = "M140 70 L98 82 L40 142 L82 190 L112 162 L112 420 L288 420 L288 162 L318 190 L360 142 L302 82 L260 70 Q200 112 140 70Z"
LONG = "M140 70 L96 82 L62 150 L44 360 L90 366 L112 200 L112 420 L288 420 L288 200 L310 366 L356 360 L338 150 L304 82 L260 70 Q200 106 140 70Z"
COAT = "M140 50 L94 62 L60 132 L42 380 L88 386 L110 190 L106 460 L294 460 L290 190 L312 386 L358 380 L340 132 L306 62 L260 50 L200 130Z"
TROUSERS = "M118 40 L282 40 L298 450 L214 450 L200 150 L186 450 L102 450Z"
SNEAKER = "M46 330 L46 296 Q52 236 132 226 L196 214 Q238 168 280 184 L334 250 Q360 266 356 300 L356 330Z"
BOOT = "M92 110 L194 110 L202 236 Q268 248 326 282 Q354 300 350 330 L92 330Z"


def svg(shape, fill, extra=""):
    s = darker(fill)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 480" width="800" height="960">'
            '<path d="%s" fill="%s" stroke="%s" stroke-width="5" stroke-linejoin="round"/>%s</svg>\n'
            % (shape, fill, s, extra.replace("STROKE", s)))


LINE = '<path d="%s" fill="none" stroke="STROKE" stroke-width="4" stroke-linecap="round"/>'
DRAW = {
    "tee": lambda c: svg(TEE, c, LINE % "M150 76 Q200 104 250 76"),
    "polo": lambda c: svg(TEE, c, LINE % "M160 74 L200 120 L240 74 M200 120 L200 170"),
    "shirt": lambda c: svg(LONG, c, LINE % "M150 74 L200 118 L250 74 M200 118 L200 416 M44 336 L90 342 M310 342 L356 336"),
    "sweater": lambda c: svg(LONG, c, LINE % "M146 76 Q200 112 254 76 M112 396 L288 396 M48 334 L92 340 M308 340 L352 334"),
    "overshirt": lambda c: svg(LONG, c, LINE % "M200 104 L200 416 M128 170 L176 170 L176 214 L128 214Z M224 170 L272 170 L272 214 L224 214Z"),
    "jacket": lambda c: svg(LONG, c, LINE % "M160 72 L200 140 L240 72 M200 140 L200 416 M128 300 L180 300 L180 360 L128 360Z M220 300 L272 300 L272 360 L220 360Z"),
    "coat": lambda c: svg(COAT, c, LINE % "M150 54 L200 130 L250 54 M200 130 L200 456 M214 200 L214 200 M214 260 L214 260"),
    "trousers": lambda c: svg(TROUSERS, c, LINE % "M120 70 L280 70 M150 90 L170 130 M250 90 L230 130"),
    "jeans": lambda c: svg(TROUSERS, c, LINE % "M120 70 L280 70 M140 80 Q150 120 182 124 M260 80 Q250 120 218 124 M200 70 L200 150"),
    "sneaker": lambda c: svg(SNEAKER, c, '<rect x="46" y="306" width="310" height="24" rx="6" fill="#e9e7e0" stroke="#a9a9a2" stroke-width="4"/>'
                                          + LINE % "M196 214 L214 262 M222 204 L240 254 M248 196 L262 240"),
    "boot": lambda c: svg(BOOT, c, '<rect x="92" y="310" width="258" height="22" rx="5" fill="#3a2a22"/>' + LINE % "M150 130 L150 230 M120 150 L180 150 M120 180 L180 180"),
}

# ---- items ----
# (slug, name, category, subcategory, drawing, colours, extra fields)
ITEMS = [
    ("white-oxford", "White oxford shirt", "top", "oxford shirt", "shirt", [("white", "#f4f4f0")],
     dict(brand="Demo Basics", size="M", material="100% cotton oxford", formality=3, warmth=2, pattern="solid",
          seasons=["spring", "summer", "autumn", "winter"], occasions=["work", "everyday"],
          details=["button-down collar", "chest pocket"], price=45, purchased="2025-03", fit="regular, true to size", fav=True, wears=[3, 10, 17, 31, 45])),
    ("navy-tee", "Navy crew-neck tee", "top", "t-shirt", "tee", [("navy", "#1f2a44")],
     dict(brand="Demo Basics", size="M", material="heavy cotton jersey", formality=2, warmth=1, pattern="solid",
          seasons=["spring", "summer", "autumn"], occasions=["everyday", "active"],
          details=["crew neck"], price=18, purchased="2025-05", fit="regular", wears=[1, 6, 12, 20, 27, 40, 52])),
    ("grey-merino", "Grey merino crew sweater", "layer", "crew-neck sweater", "sweater", [("mid grey", "#8a8d91")],
     dict(brand="Woolworks", size="M", material="100% merino wool", formality=3, warmth=3, pattern="solid",
          seasons=["autumn", "winter", "spring"], occasions=["work", "everyday"],
          details=["ribbed cuffs", "fine knit"], price=70, purchased="2024-10", fit="slim", wears=[2, 9, 16, 30])),
    ("olive-overshirt", "Olive twill overshirt", "layer", "overshirt", "overshirt", [("olive", "#5d6339")],
     dict(brand="Field & Co", size="M", material="cotton twill", formality=2, warmth=3, pattern="solid",
          seasons=["spring", "autumn"], occasions=["everyday", "active"],
          details=["two chest pockets", "snap buttons"], price=60, purchased="2025-09", fit="relaxed", wears=[5, 19])),
    ("navy-chore", "Navy chore jacket", "outerwear", "chore jacket", "jacket", [("navy", "#22304d")],
     dict(brand="Field & Co", size="M", material="cotton canvas", formality=2, warmth=3, pattern="solid",
          seasons=["spring", "autumn"], occasions=["everyday"],
          details=["patch pockets", "point collar"], price=95, purchased="2025-02", fit="boxy", wears=[8, 22, 36])),
    ("camel-coat", "Camel wool overcoat", "outerwear", "overcoat", "coat", [("camel", "#b08a5a")],
     dict(brand="Woolworks", size="M", material="wool blend", formality=4, warmth=5, pattern="solid",
          seasons=["winter", "autumn"], occasions=["work", "formal"],
          details=["notch lapel", "single-breasted"], price=220, purchased="2024-11", fit="regular, knee length", wears=[4, 11, 25])),
    ("blue-jeans", "Mid-blue straight jeans", "bottom", "jeans", "jeans", [("mid blue", "#4a6a96")],
     dict(brand="Demo Denim", size="W32 L32", material="12 oz denim", formality=2, warmth=3, pattern="solid",
          seasons=["spring", "autumn", "winter"], occasions=["everyday", "evening out"],
          details=["five pocket", "straight leg"], price=80, purchased="2024-08", fit="straight", wears=[1, 5, 8, 13, 19, 26])),
    ("stone-chinos", "Stone chinos", "bottom", "chinos", "trousers", [("stone", "#c5beb1")],
     dict(brand="Demo Basics", size="W32 L32", material="cotton twill", formality=3, warmth=2, pattern="solid",
          seasons=["spring", "summer", "autumn"], occasions=["work", "everyday"],
          details=["slant pockets"], price=55, purchased="2025-04", fit="tapered", wears=[3, 10, 24])),
    ("white-sneakers", "White leather sneakers", "shoes", "sneakers", "sneaker", [("white", "#f4f4f0")],
     dict(brand="Courtside", size="EU 43", material="smooth leather", formality=2, warmth=2, pattern="solid",
          seasons=["spring", "summer", "autumn"], occasions=["everyday"],
          details=["minimal", "rubber cupsole"], price=110, purchased="2025-01", fit="true to size", wears=[1, 6, 12, 19, 27])),
    ("brown-boots", "Dark brown suede boots", "shoes", "chukka boots", "boot", [("dark brown", "#4a3326")],
     dict(brand="Demo Bootmakers", size="EU 43", material="suede", formality=3, warmth=4, pattern="solid",
          seasons=["autumn", "winter"], occasions=["work", "evening out"],
          details=["two eyelets", "crepe sole"], price=140, purchased="2024-09", fit="true to size", wears=[2, 9, 16, 30])),
    ("charcoal-flannel", "Charcoal flannel trousers", "bottom", "trousers", "trousers", [("charcoal", "#3d4045")],
     dict(brand="Woolworks", size="W32 L32", material="wool flannel", formality=4, warmth=4, pattern="solid",
          seasons=["autumn", "winter"], occasions=["work", "formal"], details=["flat front"],
          status="draft", taggedBy="claude", wears=[])),
    ("red-polo", "Bright red polo", "top", "polo shirt", "polo", [("red", "#b4282e")],
     dict(brand="Demo Basics", size="L", material="cotton pique", formality=2, warmth=1, pattern="solid",
          seasons=["summer"], occasions=["everyday"], details=["two-button placket"], price=25, purchased="2022-06",
          fit="a size too big", wears=[200],
          suggest={"type": "retire", "why": "Off your palette, a size too big and in no outfits; the navy tee does the same job.", "by": "reanalyze"})),
    ("faded-graphic-tee", "Faded graphic tee", "top", "t-shirt", "tee", [("washed black", "#3a3a3c")],
     dict(brand="", size="M", material="cotton jersey", formality=1, warmth=1, pattern="print",
          seasons=["summer"], occasions=["everyday"], details=["print faded"], status="retired",
          retiredWhy="Worn out; kept for the record.", wears=[400])),
    # wishlist (status "wishlist"): the blazer, added from an option Claude found for the blazer gap; a knit on its own
    ("navy-blazer", "Navy unstructured wool blazer", "layer", "blazer", "jacket", [("navy", "#25314f")],
     dict(brand="Demo Tailors", size="50", material="wool hopsack", formality=4, warmth=3, pattern="solid",
          seasons=["spring", "autumn", "winter"], occasions=["work", "evening out"],
          details=["unstructured", "patch pockets", "two buttons"], status="wishlist", gapId="demo-g01", listPrice=169,
          source={"url": "https://example.com/products/navy-unstructured-wool-blazer", "store": "example.com"},
          worth={"score": 8, "text": "Lifts four of your outfits into the office without a suit and nothing you own does that job. "
                                      "At this price it earns its place quickly.", "outfits": 1},
          notes="Soft shoulder; wear it open over a knit or an oxford.", taggedBy="claude")),
    ("ecru-knit", "Ecru fisherman knit", "layer", "crew-neck sweater", "sweater", [("ecru", "#e9e2d1")],
     dict(material="wool", formality=2, warmth=4, pattern="texture", seasons=["autumn", "winter"],
          occasions=["everyday", "active"], details=["cable knit"], status="wishlist", listPrice=89,
          source={"url": "https://example.com/products/ecru-fisherman-knit", "store": "example.com"})),
    # Replace: the worn-out black jeans were swapped for new ones in their outfit (replacedBy, outfit swaps);
    # the grey suede sneakers retired with an outfit that waits for a replacement (a "Replace:" gap on Shopping)
    ("washed-black-jeans", "Washed black jeans", "bottom", "jeans", "jeans", [("washed black", "#2e2e31")],
     dict(brand="Demo Denim", size="W32 L32", material="stretch denim", formality=2, warmth=3, pattern="solid",
          seasons=["spring", "autumn", "winter"], occasions=["everyday", "evening out"], details=["five pocket", "slim leg"],
          status="retired", retiredWhy="Replaced by #017 Black slim jeans.", price=70, purchased="2023-02", wears=[60, 90, 120])),
    ("black-slim-jeans", "Black slim jeans", "bottom", "jeans", "jeans", [("black", "#1d1d20")],
     dict(brand="Demo Denim", size="W32 L32", material="rigid denim", formality=2, warmth=3, pattern="solid",
          seasons=["spring", "autumn", "winter"], occasions=["everyday", "evening out"], details=["five pocket", "slim leg"],
          price=85, purchased="2026-11", fit="slim", wears=[4])),
    ("grey-suede-sneakers", "Grey suede sneakers", "shoes", "sneakers", "sneaker", [("grey", "#8f8d89")],
     dict(brand="Courtside", size="EU 43", material="suede", formality=2, warmth=2, pattern="solid",
          seasons=["spring", "autumn"], occasions=["everyday"], details=["gum sole"], status="retired",
          retiredWhy="The sole split.", price=90, purchased="2024-04", wears=[30, 50, 80])),
]


def build():
    os.makedirs(IMG, exist_ok=True)
    items, photos = [], {}
    for n, (slug, name, cat, sub, draw, cols, x) in enumerate(ITEMS, 1):
        iid, pid = "demo-i%02d" % n, "demo-p%02d" % n
        it = {"id": iid, "num": n, "name": name, "category": cat, "subcategory": sub,
              "colors": [{"name": c, "hex": h} for c, h in cols], "tags": [], "notes": "",
              "photoIds": [], "status": "active", "createdAt": NOW_MS - 400 * DAY, "updatedAt": NOW_MS}
        if draw:  # no drawing = an item with no image yet: the app shows a colour swatch
            fn = "%02d-%s.svg" % (n, slug)
            with open(os.path.join(IMG, fn), "w", encoding="utf-8", newline="\n") as f:
                f.write(DRAW[draw](cols[0][1]))
            photos[pid] = "demo/img/" + fn
            it.update({"photoIds": [pid], "photoInfo": {pid: {"kind": "render"}}, "mainId": pid})
        it.update({k: v for k, v in x.items() if k != "wears"})
        it["wears"] = [days_ago(d) for d in x.get("wears", [])]
        if "suggest" in it:
            it["suggest"]["at"] = NOW_MS - 3 * DAY
        if "worth" in it:
            it["worth"]["at"] = NOW_MS - 2 * DAY
        items.append(it)

    by = {it["name"]: it["id"] for it in items}
    for it in items:  # Replace: the old pair points at the one that took its place
        if it["name"] == "Washed black jeans":
            it["replacedBy"] = by["Black slim jeans"]

    def ids(*names):
        return [by[k] for k in names]

    weekend = ids("Navy crew-neck tee", "Olive twill overshirt", "Mid-blue straight jeans", "White leather sneakers")
    outfits = [
        {"id": "demo-o01", "num": 1, "name": "Weekend layers", "itemIds": weekend, "status": "active", "fav": True, "rating": 4,
         "occasions": ["everyday"], "seasons": ["spring", "autumn"], "notes": "Sleeves of the overshirt rolled once.",
         "wears": [days_ago(5), days_ago(19)], "images": [], "cover": "board", "source": "manual",
         "review": {"at": NOW_MS - 4 * DAY, "score": 6, "verdict": "tweak",
                    "summary": "Easy and coherent, but every piece is a casual mid-tone and nothing sharpens it.",
                    "lenses": {"brief": {"score": 7, "text": "On brief: relaxed, practical, in the palette."},
                               "taste": {"score": 6, "text": "Close to the boards you like, minus their contrast in texture."},
                               "outside": {"score": 6, "text": "Reads as a uniform; fine, forgettable."},
                               "fit": {"score": None, "text": "No photo of you in it yet, so fit isn't judged."}},
                    "weaknesses": ["Overshirt and tee are both flat cotton: no texture contrast.", "White sneakers are the only light note and pull the eye down."],
                    "fixes": ["Swap the tee for the grey merino crew.", "Try the suede boots for a darker, warmer base."],
                    "drift": "", "itemIds": weekend, "photos": 0, "renders": 0}},
        {"id": "demo-o02", "num": 2, "name": "Office, no tie",
         "itemIds": ids("White oxford shirt", "Grey merino crew sweater", "Stone chinos", "Dark brown suede boots"),
         "status": "active", "rating": 4, "occasions": ["work"], "seasons": ["autumn", "winter", "spring"],
         "notes": "Collar points out over the sweater.", "wears": [days_ago(9)], "images": [], "cover": "board", "source": "manual"},
        {"id": "demo-o03", "num": 3, "name": "Cold commute",
         # coats are never pieces: coatId is the one pinned to wear over the outfit outside
         "itemIds": ids("White oxford shirt", "Grey merino crew sweater", "Mid-blue straight jeans", "Dark brown suede boots"),
         "coatId": ids("Camel wool overcoat")[0],
         "status": "draft", "rating": 0, "occasions": ["work", "everyday"], "seasons": ["winter"],
         "notes": "Suggested by the stylist for 3 °C and dry.", "wears": [], "images": [], "cover": "board", "source": "stylist"},
        {"id": "demo-o04", "num": 4, "name": "Chore jacket casual",
         "itemIds": ids("Navy crew-neck tee", "Stone chinos", "White leather sneakers"),
         "coatId": ids("Navy chore jacket")[0],
         "status": "active", "rating": 3, "occasions": ["everyday"], "seasons": ["spring", "autumn"],
         "notes": "", "wears": [days_ago(22)], "images": [], "cover": "board", "source": "manual"},
        # a potential outfit: it uses the wishlist blazer, so it shows under Outfits → Potential until that is bought
        {"id": "demo-o05", "num": 5, "name": "Blazer without the suit",
         "itemIds": ids("White oxford shirt", "Navy unstructured wool blazer", "Stone chinos", "Dark brown suede boots"),
         "status": "draft", "rating": 0, "occasions": ["work"], "seasons": ["spring", "autumn"],
         "notes": "Blazer open, no tie, collar outside.", "wears": [], "images": [], "cover": "board", "source": "wishlist"},
        # Replace: the new black jeans took the old pair's place (swaps); same kind and colour, so it stayed in rotation
        {"id": "demo-o06", "num": 6, "name": "Black and white",
         "itemIds": ids("White oxford shirt", "Black slim jeans", "White leather sneakers"),
         "swaps": [{"at": NOW_MS - 3 * DAY, "from": by["Washed black jeans"], "to": by["Black slim jeans"]}],
         "status": "active", "rating": 4, "occasions": ["everyday", "evening out"], "seasons": ["spring", "autumn"],
         "notes": "Sleeves rolled, shirt untucked.", "wears": [days_ago(4), days_ago(60)], "images": [], "cover": "board", "source": "manual"},
        # retired with its sneakers: it comes back when they are replaced (the Replace gap below)
        {"id": "demo-o07", "num": 7, "name": "Grey and navy weekend",
         "itemIds": ids("Navy crew-neck tee", "Mid-blue straight jeans", "Grey suede sneakers"),
         "status": "retired", "prevStatus": "active", "retiredBy": by["Grey suede sneakers"], "retiredAt": NOW_MS - 20 * DAY,
         "rating": 3, "occasions": ["everyday"], "seasons": ["spring", "autumn"],
         "notes": "", "wears": [days_ago(30)], "images": [], "cover": "board", "source": "manual"},
    ]
    for o in outfits:
        o.setdefault("createdAt", NOW_MS - 120 * DAY)
        o["updatedAt"] = NOW_MS

    # options Claude found for a gap ("find options"): drawn like the closet, one image each
    def opt_img(oid, draw, hex_):
        fn = "opt-%s.svg" % oid
        with open(os.path.join(IMG, fn), "w", encoding="utf-8", newline="\n") as f:
            f.write(DRAW[draw](hex_))
        photos["demo-x-" + oid] = "demo/img/" + fn
        return "demo-x-" + oid

    def tag(cat, sub, color, hex_, mat, pattern, details, formality, warmth, seasons, occasions):
        return {"category": cat, "subcategory": sub, "colors": [{"name": color, "hex": hex_}], "material": mat,
                "pattern": pattern, "details": details, "formality": formality, "warmth": warmth,
                "seasons": seasons, "occasions": occasions}

    def plan(*rows):
        return {"at": NOW_MS - 2 * DAY, "outfits": [{"itemIds": ids(*names), "note": note} for note, names in rows]}

    blazer_opts = [
        {"id": "o1", "name": "Navy unstructured wool blazer", "brand": "Demo Tailors", "store": "example.com",
         "url": "https://example.com/products/navy-unstructured-wool-blazer", "price": 169, "imageId": "demo-p14",
         "desc": "Soft-shouldered hopsack, half-lined, patch pockets. The safe pick: it works with everything you own.",
         "addedId": by["Navy unstructured wool blazer"],
         "tag": tag("layer", "blazer", "navy", "#25314f", "wool hopsack", "solid", ["unstructured", "patch pockets"], 4, 3,
                    ["spring", "autumn", "winter"], ["work", "evening out"])},
        {"id": "o2", "name": "Olive corduroy sport coat", "brand": "Field & Co", "store": "example.org",
         "url": "https://example.org/olive-needlecord-sport-coat", "price": 210, "imageId": opt_img("olive-cord", "jacket", "#5f6440"),
         "desc": "Needlecord with a soft shoulder. The sharper pick: texture instead of a flat navy, best with the stone chinos.",
         "tag": tag("layer", "sport coat", "olive", "#5f6440", "needlecord", "texture", ["patch pockets", "soft shoulder"], 3, 3,
                    ["autumn", "winter"], ["evening out"])},
        {"id": "o3", "name": "Charcoal jersey blazer", "brand": "Demo Basics", "store": "example.net",
         "url": "https://example.net/p/charcoal-jersey-blazer", "price": 129, "imageId": opt_img("charcoal-jersey", "jacket", "#3f4247"),
         "desc": "Knitted cotton jersey, unlined, packs flat. The cheapest and comfiest, but reads more casual than wool.",
         "tag": tag("layer", "blazer", "charcoal", "#3f4247", "cotton jersey", "solid", ["unlined", "two buttons"], 3, 2,
                    ["spring", "autumn"], ["work", "everyday"])},
    ]
    for o in blazer_opts:
        o["at"] = NOW_MS - 2 * DAY

    gaps = [
        {"id": "demo-g01", "name": "Navy unstructured blazer", "why": "Lifts the chinos and jeans for the office without a suit.",
         "priority": 1, "unlocks": 3, "budget": 180, "status": "open", "links": [], "source": "manual", "options": blazer_opts,
         "plan": plan(("Office without a tie: blazer open, collar outside.", ("White oxford shirt", "Stone chinos", "Dark brown suede boots")),
                      ("Weekend smart: the blazer dresses down the tee and jeans.", ("Navy crew-neck tee", "Mid-blue straight jeans", "White leather sneakers")),
                      ("Winter office: merino under the blazer.", ("Grey merino crew sweater", "Stone chinos", "Dark brown suede boots")))},
        {"id": "demo-g02", "name": "Dark brown leather belt", "why": "Matches the suede boots; the closet has no belt yet.",
         "priority": 2, "unlocks": 2, "budget": 50, "status": "suggested", "links": [], "source": "reanalyze",
         "plan": plan(("Belt picks up the boots.", ("White oxford shirt", "Stone chinos", "Dark brown suede boots")),
                      ("Jeans and boots, tucked tee.", ("Navy crew-neck tee", "Mid-blue straight jeans", "Dark brown suede boots")))},
        {"id": "demo-g04", "name": "Dark green crew-neck knit", "why": "Every knit is grey or light; a dark green one adds colour that sits in the palette.",
         "priority": 2, "unlocks": 2, "budget": 100, "status": "open", "links": [], "source": "reanalyze",
         "findReq": {"at": NOW_MS - DAY, "note": "merino or lambswool, not too slim"},
         "plan": plan(("Over the oxford with chinos: easy office.", ("White oxford shirt", "Stone chinos", "Dark brown suede boots")),
                      ("With jeans and suede boots for cold weekends.", ("Mid-blue straight jeans", "Dark brown suede boots")))},
        {"id": "demo-g05", "name": "Replace: Grey suede sneakers", "why": "#018 Grey suede sneakers leaves 1 outfit waiting for a replacement.",
         "priority": 2, "unlocks": 1, "budget": 90, "status": "open", "links": [], "source": "replace", "replaces": by["Grey suede sneakers"],
         "plan": plan(("Grey and navy weekend · everyday", ("Navy crew-neck tee", "Mid-blue straight jeans")))},
        {"id": "demo-g03", "name": "Grey hooded sweatshirt", "why": "A softer layer for weekends.", "priority": 3,
         "budget": 60, "status": "bought", "links": [], "source": "manual"},
    ]
    for g in gaps:
        g["createdAt"] = NOW_MS - 60 * DAY
        g["updatedAt"] = NOW_MS

    profile = {
        "sizes": [["Tops", "M"], ["Trousers", "W32 L32"], ["Shoes", "EU 43"]],
        "measurements": [["Chest", "98 cm"], ["Waist", "82 cm"], ["Inseam", "81 cm"]],
        "measuredYear": 2026,
        "fitNotes": ["Shirts: regular fit, sleeves often a little long.", "Trousers: tapered, no break."],
        "styleBrief": "Relaxed smart casual for a city office with no dress code. Navy, grey, olive and earth tones; "
                      "plain fabrics with texture rather than prints. Fewer, better pieces that all work together.",
        "belts": "Plain slim leather, one black and one brown, simple silver-tone buckle.",
        "palette": [{"name": "navy", "hex": "#1f2a44"}, {"name": "mid grey", "hex": "#8a8d91"}, {"name": "olive", "hex": "#5d6339"},
                    {"name": "camel", "hex": "#b08a5a"}, {"name": "stone", "hex": "#c5beb1"}, {"name": "white", "hex": "#f4f4f0"}],
        "guru": {"updatedAt": "2026-11-01", "sources": ["demo"],
                 "taste": "You save outfits built on one dark base colour with a single warm accent, soft tailoring and suede.",
                 "outside": "Current menswear leans on texture: brushed wool, suede, heavy cotton. Wider trousers are everywhere.",
                 "drift": "Your saves drift towards all-navy outfits; they need a lighter or warmer note to avoid looking like a uniform."},
        "refPhotoIds": [],
        "migrations": {"details": NOW_MS},
    }

    data = {"demo": True, "items": items, "outfits": outfits, "gaps": gaps, "profile": profile, "photos": photos,
            "syncedAt": TODAY.isoformat() + "T12:00", "appUrl": ""}
    js = ("/* Demo wardrobe: made-up clothes, built by tools/build_demo.py. index.html shows it when there is no data.js. */\n"
          "window.WARDROBE_OFFLINE=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
    with open(os.path.join(OUT, "data.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write(js)
    print("demo: %d items, %d outfits, %d gaps" % (len(items), len(outfits), len(gaps)))


if __name__ == "__main__":
    build()
