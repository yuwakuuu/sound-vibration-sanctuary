# Changes

## 2026-12-15: privacy policy (job #800)

Adrian asked for a privacy policy if the site collects personal data. It does, through its three forms.

- **What was checked first**: the RSVP, Get in touch and text list forms ask for names, mobile numbers, emails, group
  size, dogs and notes. They only open the visitor's own email or text app; nothing is stored or sent by the site. The
  live site sets no cookies, has no analytics, and loads only Google Fonts and the Google map from outside.
- **New page** `privacy.html` in the site's own look, with a "Privacy policy" link in the footer. It says only what the
  site really does. Keeping it true is in the README ("Privacy policy").
- **Links to lower sections on phones** (`booking.js`): the calendar grows when its dates load, so a link such as
  `./#contact` from the new page stopped about 520px short on a phone. The page now settles on the right section on a
  fresh visit, but not after a reload or Back, or once the visitor has scrolled.
- **Without JavaScript the forms are hidden** and the page says to text instead. Before, a form sent that way put what the
  visitor typed in the page's address, and Linda never got it.
- **Checked**: `tests/test_site.py` (41 pass, six new), and both pages in headless Chrome at 1440, 820, 390 and 320px:
  the footer link, the menu, the links back to each section, no sideways scrolling, no cookies, no console errors.
- **Not published yet**: it goes live when `main` is pushed. Linda should read the policy first.

## 2026-12-04: phone/text required, email optional (job #457)

Linda asked (via Adrian): "Can we make phone/text required and email optional? Doubtful I will send out emails but def
send out text messages and announcements via texting." Adrian was away, so the choices below were made on his behalf.

- **All three forms** (the RSVP calendar, Get in touch, and the signup in "Stay in tune") now need a **Mobile phone**
  and mark **Email (optional)**. Normal US formats are accepted (480-265-6136, (480) 265-6136, 480.265.6136,
  4802656136, +1 480 265 6136), and Linda always gets them written one way (like 480-265-6136). Junk is refused with a
  plain message: letters, too few or too many digits, area codes or exchanges starting with 0 or 1, 911-style codes,
  all-the-same-digit numbers. An email is only checked when one is typed in. The same rule is in `booking.js`
  (`B.usPhone`) and `script.js`; a test makes sure the two copies match.
- **Wording**: "Join our mailing list" became "Join our text list for announcements and the latest in sound healing
  and wellness tips". The signup now asks for the mobile number first, then the optional email, and has a plain
  consent line under them: "By joining, you agree to receive text messages and announcements from Sound Vibration
  Sanctuary. Message and data rates may apply. Reply STOP to opt out." Nothing on the page promised emails apart from
  the mailing list line. The thank-you messages already talked about the visitor's own email app, not emails from her.
- **Announcements on the RSVP and Get in touch forms**: an unticked box by the phone field, "Text me announcements
  too", with the same consent words. It is optional on purpose: guests can RSVP without agreeing to announcements.
  Each RSVP and message tells Linda "Announcement texts: yes, agreed on the website" or "no", so she knows whom she may
  text announcements to.
- **What reaches Linda**: every RSVP, message and signup carries the phone number (first, after the name), and the
  email line is left out when there isn't one. The RSVP still opens an email to lindahussdogmom@gmail.com and offers
  the same RSVP as a text to 480-265-6136. Get in touch and the signup now offer that text too (before, they only
  opened an email), so a visitor without an email app can still reach her. If a form service key is ever added
  (`rsvpFormKey`), an empty email is left out of what is sent to it, so the service can't refuse it as a broken
  reply-to address. **Auto-replies**: the site sends none, and no form service is set up, so none depended on the
  email. A note in `data/config.json` says any future auto-reply could only reach guests who gave one.
- **Not built**: no texting system; nothing on the site sends texts. Linda texts from her own phone.
- **Docs**: README (the RSVP fields and the text list) and GO-LIVE.md (a status line saying her domain is on GitHub Pages
  since 2026-12-02 and the `CNAME` file must stay; the forms check). The README's note that there was "no `CNAME` file
  yet" was out of date and is corrected.
- **Before publishing**: what was live (commit 760e0a6) is tagged `live-before-job457` and backed up in
  `C:\Dev\_backups\soundvibrationsanctuary-pages-2026-12-04-before-job457\` (live files checked byte-for-byte against
  the commit, plus a zip of it).
- **Checked**: `tests/test_site.py` (35 pass, four new: phone formats in and junk out, the two phone rules match, an RSVP
  without an email still reaches her with the phone, every form's fields and consent wording), and the page in
  headless Chrome at 390px and 1366px: the calendar (day pick, Sunday dogs), every form's error messages, no sideways
  scrolling, no console errors. The send step was run inside a sandboxed frame, where Chrome blocks the hand-off to an
  email or texting app: nothing was sent to anyone, and no form was really submitted.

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
