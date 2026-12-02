# Changes

## 2026-12-02: ready for GitHub Pages, her email set (job #440)

Safe prep only: DNS, GoDaddy and her current site are untouched. The domain switch is written up in `GO-LIVE.md`.

- **Her email**: `data/config.json` `rsvpEmail` is `lindahussdogmom@gmail.com`, so the RSVP form opens an email to her
  (and still offers the text to 480-265-6136), and Get in touch and the mailing list open an email to her. The notes
  in `config.json` and the README no longer say her email is unknown.
- **Hosting**: `.nojekyll` (Pages serves the files as they are); every path was already relative, so the page works
  in the preview (https://yuwakuuu.github.io/sound-vibration-sanctuary/) and at her domain's root. No `CNAME` file
  yet, on purpose (`GO-LIVE.md`, step 4).
- **Her old `/list` address** (her price list on the GoDaddy site): `list.html` sends it to the sessions and prices.
- **Old site check**: her live site was backed up read-only to `C:\Dev\_backups\soundvibrationsanctuary-live-2026-12-02\`
  (pages, pictures, screenshots, `NOTES.md`). Nothing of hers is missing from the new site; her original "Our story"
  text is the only thing not shown, because her new story (job #439) replaced it.
- **Checked**: tests (31 pass, five new: her email, relative paths, share tags, Pages readiness, `/list`), and the
  page in headless Chrome at 390px and 1366px, at the domain root and under `/sound-vibration-sanctuary/`: calendar,
  spots left, dog rule, totals, RSVP email and text, both forms, menu, map, directions, gong notes, QHHT, the
  singing bowl, every image and link.

## 2026-12-02: Linda's new content (job #439)

Adrian was away, so these choices were made on his behalf. Nothing was deployed, published or sent; only the local
site changed.

**Photos** (originals in `OneDrive\Pictures\SVS` are untouched; copies are WebP, 1600px or less, all under 300 KB)
- `IMG_4089.jpg` (bowls on the red-blanketed treatment table): cropped tight to the bowls as
  `images/singing-bowls-on-table.webp` and used as the picture of the **On-body Tibetan bowl vibration** card in the
  sessions section. It replaces `treatment-room.webp` there (a wider, darker shot of the same table); that file stays
  in `images/`.
- `IMG_4321.jpg` and `IMG_4322.jpg` (her full crystal shelves): the whole shelves are busy, and Linda asked on
  2026-11-27 for calm, tight shots, so four close crops went into **Crystals in the shop**: Amethyst geode and Tumbled
  stones (from IMG_4321), Ammonite & spheres and Agate slice (from IMG_4322). The grid is now three full rows on desktop.
- Whole-photo copies are in `images/` but not on the page, ready for Swap picture in the builder:
  `treatment-table-bowls.webp` (IMG_4089), `shop-shelves-6.webp` (IMG_4321), `shop-shelves-7.webp` (IMG_4322).
- Nothing existing was removed.

**Gong note**, her words: a soft lavender-edged notice under the intro of **Sound meditation & healing** (before the
session cards) and again in **December Sound Meditation** (the calendar and RSVP), under the session dates.

**Our story**: her text replaces the old story, first person, as given (no typos needed fixing), signed "With love,
Linda Huss", with her three credentials underneath (owner and Sound Healing Practitioner; Certified Crystal
Practitioner, Hibiscus Moon Academy; Life Coach program, SWIHA). The ankle story stays her own experience; no health
claims were added anywhere.

**QHHT**: the Past Life Regression (QHHT) card's tag now reads "Coming January 2027" and its text says it can't be
booked yet. It never had a price; its button only opens the message form ("Ask to hear first"), and the form option
reads "Past Life Regression (coming January 2027)". It isn't in the schema's price list.

**Sound Meditation**: her description is now the text of the **Group sound meditation** card (followed by the
existing line about the reclining lounge chairs).

**Checked**: `tests/test_site.py` (26 pass, five new tests for this content), and the page in headless Chrome at
390px and 1366px: no sideways overflow, every image loads, every in-page link has a target.
