// Copy this file to config.js (which is git-ignored) and fill it in.
// Every field is optional: anything left empty falls back to neutral wording.
// These details go into the page header and into the prompts the built-in Claude stylist uses.
window.WARDROBE_CONFIG = {
  // Shown in the header and used in prompts ("You are <name>'s personal stylist…").
  name: "",

  // Shown in the header next to your name, e.g. "Berlin".
  location: "",

  // "menswear", "womenswear" or "" (neutral). Steers how photos are catalogued and how the stylist dresses you.
  style: "",

  // One sentence about you for the stylist: age, city and climate, work dress code, how you usually dress.
  // e.g. "35, lives in Oslo (cold winters), teacher; dresses smart casual most days"
  about: "",

  // What you want from your wardrobe over time. Used when re-analysing what to retire.
  // e.g. "Wants a smaller, more versatile wardrobe. Classic cuts, no logos."
  goals: "",

  // Extra rules for retirement suggestions, e.g. pieces you must keep enough of for a dress code.
  keepRules: "",

  // Your usual sizes; items far from these are flagged as likely poor fits. e.g. "L / W34 L34 / EU 42"
  usualSizes: "",

  // Occasion tags (what you are doing) used for filters, outfits and the stylist. Leave empty for the defaults:
  // everyday, work, evening out, formal, active
  occasions: [],

  // Optional: what an occasion means to you, so Claude tags and styles it right. Defaults exist for the default list.
  // e.g. { work: "a relaxed office: casual clothes only, no suits or blazers" }
  occasionNotes: {},

  // Optional emoji for any occasions you add, e.g. { "wedding": "💍" }
  occasionIcons: {},

  // Currency symbol for prices and gap budgets.
  currency: "€",

  // Region for shop links in the gap list, e.g. "EU", "UK", "US". Empty = no region.
  shopRegion: "",

  // Second-hand marketplace Claude also searches when finding options, e.g. "Vinted". Empty = new pieces only.
  secondHand: "",

  // Name of the Google Drive folder that holds this app (shown in the instructions on the page).
  driveFolder: "wardrobe manager",

  // Link to your own copy of the app on claude.ai, shown on the read-only offline copy.
  appUrl: ""
};
