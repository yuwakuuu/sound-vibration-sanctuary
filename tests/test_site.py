"""Checks for the Sound Vibration Sanctuary site: the rebrand is complete, the facts match her own site, her flyer and
schedule, nothing is invented, every picture is there, the RSVP calendar's rules hold (group size, dogs, no online
payment), and the page opens and saves cleanly in TOB's website builder.

Run with TOB's Python (the builder checks need ``tob.sitebuilder``; they're skipped without it):

    C:\\Users\\ayala\\Projects\\TOB-OS\\.venv\\Scripts\\python.exe -m pytest tests -q
"""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parents[1]
TOB = Path(r"C:\Users\ayala\Projects\TOB-OS")
PAGE = (SITE / "index.html").read_text(encoding="utf-8")
SCHEDULE = json.loads((SITE / "data" / "schedule.json").read_text(encoding="utf-8"))
CONFIG = json.loads((SITE / "data" / "config.json").read_text(encoding="utf-8"))   # where RSVPs go (Adrian fills it)
PHONE = "480-265-6136"   # her crystal shop's number, from her December flyer ("Text 480-265-6136 to RSVP")
LINDA_EMAIL = "lindahussdogmom@gmail.com"   # the address she gave for RSVPs and messages (2026-12-02)
DOMAIN = "https://soundvibrationsanctuary.com/"
FACEBOOK = "https://www.facebook.com/Soundvibrationsanctuary/"
INSTAGRAM = "https://www.instagram.com/soundvibrationsanctuary/"
# Linda, 2026-11-27: her busy photos (the group shot of all her instruments with the hanging mandala, the full rooms and
# the crowded shelves) suit Instagram; the site wants calm, tight shots. They stay in images/ but aren't shown.
BUSY = ["sound-room-bowls-gongs", "sound-bath-room", "gongs-and-bowls", "practitioner-gongs", "crystal-layout-table",
        "shop-shelves-1", "shop-shelves-2", "shop-shelves-3", "shop-shelves-4", "shop-shelves-5",
        "shop-shelves-6", "shop-shelves-7", "treatment-table-bowls"]   # the last three: her 2026-12-02 photos, whole
GENERATED = {"images/hero.webp", "images/dog.webp", "images/oracle.webp"}   # made on this PC (README)


class Tags(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict]] = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def tags(name: str) -> list[dict]:
    p = Tags()
    p.feed(PAGE)
    return [a for t, a in p.tags if t == name]


def test_no_trace_of_the_old_store_is_left():
    old = ["Crystals & Crosses", "Crystals &amp; Crosses", "CrystalClearChoices", "crystalsandcrosses",
           "185 N Apache Trail", "320 W Superstition", "Marcellus", "Figtree", "#24152f",
           "tmpbizz.com/demo/crystalscrosses"]
    for f in ["index.html", "style.css", "script.js", "booking.js", "README.md"]:
        text = (SITE / f).read_text(encoding="utf-8")
        found = [w for w in old if w.lower() in text.lower()]
        assert not found, f"{f} still mentions {found}"


def test_her_real_details_are_on_the_page():
    assert "<title>Sound Vibration Sanctuary" in PAGE
    assert "Discover Inner Peace" in PAGE
    assert "212 W Superstition Blvd, Suite 103" in PAGE and "Apache Junction, AZ" in PAGE
    assert PHONE in PAGE and 'href="sms:+14802656136"' in PAGE and "texting is best" in PAGE
    assert "a peaceful environment where sound and vibration support relaxation, clarity, and well-being" in PAGE.lower()
    assert "Hibiscus Moon Academy" in PAGE
    assert PAGE.count(FACEBOOK) >= 2
    # her Instagram: linked in the header, the social area and the footer; its bio gives the shop and its hours
    assert PAGE.count(INSTAGRAM) >= 4
    assert re.search(r'class="nav-social".{0,400}' + re.escape(INSTAGRAM), PAGE, re.S)
    assert re.search(r'<footer.*' + re.escape(INSTAGRAM), PAGE, re.S)
    assert "Crystals, specimens, gifts &amp; jewelry" in PAGE and "Mon to Fri, 11 am to 2 pm" in PAGE
    # her own price list (soundvibrationsanctuary.com/list), nothing made up
    for name, price in [("Group sound meditation", "$20"), ("Private sound healing", "$80"),
                        ("Sound meditation with your dog", "$30"), ("On-body Tibetan bowl vibration", "$100"),
                        ("Chakra reading &amp; balancing", "$100"), ("Oracle card reading", "$35"),
                        ("Connecting with your crystal(s)", "$20"), ("Setting intentions with crystal grids", "$20")]:
        m = re.search(re.escape(name) + r".{0,120}?" + re.escape(price), PAGE, re.S)
        assert m, f"{name} should be listed at {price}"


def test_unknown_details_are_marked_placeholders_not_invented():
    assert len(re.findall(r'class="ph"', PAGE)) >= 5   # her name, gift cards, three reviews
    phones = set(re.findall(r"\(\d{3}\)\s*\d{3}-\d{4}|\b\d{3}-\d{3}-\d{4}\b", PAGE))
    assert phones == {PHONE}, f"only her own number: {phones}"
    # where RSVPs go is set in one place, config.json, and only to the address Linda gave (2026-12-02)
    assert CONFIG["rsvpEmail"] in ("", LINDA_EMAIL), "only her real address, never a made-up one"
    assert "email" not in SCHEDULE and "form" not in SCHEDULE, "only one place says where RSVPs go"
    config_text = (SITE / "data" / "config.json").read_text(encoding="utf-8")
    assert set(re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", config_text)) <= {LINDA_EMAIL}
    for f in ["data/schedule.json", "booking.js", "script.js"]:
        assert not re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", (SITE / f).read_text(encoding="utf-8")), f"no address in {f}"
    assert not re.search(r"[\w.+-]+@[\w-]+\.\w+", PAGE), "the page reads her address from config.json"
    readme = (SITE / "README.md").read_text(encoding="utf-8")
    assert "## Placeholders to fill in" in readme


def test_local_business_schema_is_valid_and_honest():
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.S)
    data = json.loads(m.group(1))
    assert data["@type"] == "HealthAndBeautyBusiness" and data["name"] == "Sound Vibration Sanctuary"
    assert data["address"]["streetAddress"] == "212 W Superstition Blvd, Suite 103"
    assert data["telephone"] == "+1-480-265-6136"
    assert data["address"]["addressLocality"] == "Apache Junction" and data["address"]["addressRegion"] == "AZ"
    assert FACEBOOK in data["sameAs"] and INSTAGRAM in data["sameAs"]
    hours = data["openingHoursSpecification"][0]
    assert hours["dayOfWeek"] == ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    assert (hours["opens"], hours["closes"]) == ("11:00", "14:00")
    assert "aggregateRating" not in data and "review" not in data
    assert "up to 10 participants" in json.dumps(data)
    assert len(data["hasOfferCatalog"]["itemListElement"]) == 8
    image = data["image"].replace("https://soundvibrationsanctuary.com/", "")
    assert (SITE / image).is_file() and image not in GENERATED, "the schema shows a real photo of her place"


def test_every_picture_is_there_with_alt_text_and_a_size():
    imgs = tags("img")
    assert len(imgs) >= 14
    for a in imgs:
        src = a["src"]
        assert (SITE / src).is_file(), f"missing {src}"
        assert a.get("alt"), f"{src} needs alt text"
        assert a.get("width") and a.get("height"), f"{src} needs width and height"
        assert "srcset" not in a, "srcset would stop the builder's Swap picture from showing"
    for f in ["favicon-32.png", "favicon-192.png", "apple-touch-icon.png", "og.jpg", "images/logo.png", "style.css",
              "script.js", "booking.js"]:
        assert (SITE / f).is_file()
    for ref in re.findall(r'(?:href|content)="(?:https://soundvibrationsanctuary\.com/)?([\w/-]+\.(?:png|jpg|webp|svg))"', PAGE):
        assert (SITE / ref).is_file(), f"missing {ref}"


def test_her_photos_are_used():
    imgs = tags("img")
    srcs = {a["src"] for a in imgs}
    # the logo in the header and the footer
    assert sum(1 for a in imgs if a["src"] == "images/logo.png") == 2
    # the crystals section: every stone she named, with its name shown
    for stone in ["Aquamarine", "Celestite", "Fluorite", "Garnet", "Herkimer Diamonds", "Quartz crystals", "Rhodochrosite"]:
        slug = stone.lower().replace(" ", "-")
        assert f"images/crystals/{slug}.webp" in srcs and f"<figcaption>{stone}</figcaption>" in PAGE
    # her portrait and her calm close-ups (2026-11-27: Tibetan bowls, a crystal singing bowl, the lotus panel over the
    # sage table, the crystals on her layout table; 2026-12-02: the bowls on the treatment table, IMG_4089)
    for f in ["singing-bowls-on-table", "practitioner-crystal-bowls", "tibetan-bowls", "crystal-singing-bowl", "shop-lotus-panel",
              "crystal-layout-close-up"]:
        assert f"images/{f}.webp" in srcs, f
    for a in imgs:
        assert max(int(a["width"]), int(a["height"])) <= 1600, f"{a['src']} should be 1600px or less"


def test_the_page_feels_calm_not_cluttered():
    hero = [a for a in tags("img") if a.get("class") == "hero-img"]
    assert len(hero) == 1 and hero[0]["src"] == "images/hero.webp", "the calm picture Linda chose leads the page"
    assert [a["href"] for a in tags("link") if a.get("rel") == "preload"] == [hero[0]["src"]], "preload the hero itself"
    for name in BUSY:
        assert f"images/{name}." not in PAGE, f"{name} is one of the busy photos"
        assert (SITE / "images" / f"{name}.webp").is_file(), f"{name} stays in images/ so Swap picture can bring it back"
    assert 'id="gallery"' not in PAGE and "#gallery" not in PAGE, "the gallery of busy shelf photos is off the page"


def test_picture_sizes_match_the_files():
    """width and height are each picture's real size, so nothing jumps while the page loads (the builder's launch check
    measures a swapped picture the same way), and the link preview is the 1200 x 630 its tags say."""
    Image = pytest.importorskip("PIL.Image")
    for a in tags("img"):
        with Image.open(SITE / a["src"]) as im:
            assert im.size == (int(a["width"]), int(a["height"])), a["src"]
    with Image.open(SITE / "og.jpg") as im:
        assert im.size == (1200, 630)


# ------------------------------------------------------------------------------------- her December schedule & RSVPs
def test_december_schedule_matches_her_flyer():
    got = [(s["date"], s["start"], s["end"], s["price"], s["capacity"], s["dogs"], s.get("dogCapacity"))
           for s in SCHEDULE["sessions"]]
    assert got == [
        ("2026-12-04", "18:00", "19:00", 20, 10, False, None),
        ("2026-12-06", "12:30", "13:30", 30, 8, True, 4),
        ("2026-12-11", "18:00", "19:00", 20, 10, False, None),
        ("2026-12-13", "12:30", "13:30", 30, 8, True, 4),
        ("2026-12-18", "18:00", "19:00", 20, 10, False, None),
    ]
    assert SCHEDULE["phone"] == PHONE
    assert len({s["id"] for s in SCHEDULE["sessions"]}) == len(SCHEDULE["sessions"])
    assert "December Sound Meditation" in PAGE and "An hour with singing bowls and gongs" in PAGE
    assert "8 people &amp; 4 dogs max" in PAGE


def test_group_size_is_ten_everywhere():
    for f in ["index.html", "README.md", "booking.js", "data/schedule.json"]:
        text = (SITE / f).read_text(encoding="utf-8")
        assert not re.search(r"(up to|max(imum)?|most)\s+14\b|\b14 (guests|people|participants)", text, re.I), f
    assert "Up to 10 guests" in PAGE and "+$20 per additional person, up to 10" in PAGE
    assert all(s["capacity"] <= 10 for s in SCHEDULE["sessions"])


def test_rsvp_form_takes_no_payment_and_states_the_rules():
    form = re.search(r'<form class="form" id="rsvp-form".*?</form>', PAGE, re.S).group(0)
    for name in ["slot", "name", "email", "phone", "people", "dogs", "dog1", "dog2", "notes"]:
        assert f'name="{name}"' in form, name
    assert not re.search(r"cc-|card number|cvv|cvc|expir|stripe|paypal", PAGE, re.I), "no online payment"
    assert "pay in person" in PAGE.lower() and "Nothing is charged online" in PAGE
    assert "One dog of any size, or two dogs that weigh 30 lb or less together" in PAGE
    assert "Past Life Regression" in PAGE and "Coming January 2027" in PAGE
    assert "QHHT, the Quantum Healing Hypnosis Technique developed by Dolores Cannon" in PAGE
    assert "Linda practises it the proper, certified QHHT way" in PAGE
    # what visitors read: no claim that Dolores Cannon taught her personally, and no medical claims or promises
    shown = re.sub(r"<!--.*?-->", "", PAGE, flags=re.S)
    assert not re.search(r"(trained|taught|studied) (directly |personally )?(by|with|under) Dolores", shown, re.I)
    soon = re.search(r'<div class="soon">.*?</div>\s*<a', PAGE, re.S).group(0)
    assert not re.search(r"\b(cure|treat|diagnos|guarantee)", re.sub(r"<!--.*?-->", "", soon, flags=re.S), re.I)
    assert "<!-- ADRIAN: please confirm with Linda how she trained in QHHT" in soon   # the note for Adrian
    assert PAGE.index('src="script.js"') < PAGE.index('src="booking.js"')


NODE = shutil.which("node")


def booking(js: str):
    """Runs an expression against booking.js (its rules are plain functions) and returns the result."""
    if not NODE:
        pytest.skip("Node.js isn't on this PC")
    src = (SITE / "booking.js").as_posix()
    out = subprocess.run([NODE, "-e", f"const B = require({json.dumps(src)}); console.log(JSON.stringify({js}));"],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_the_dog_rule():
    assert booking("B.dogRule(0, [])") == ""
    assert booking("B.dogRule(1, ['85'])") == "", "one dog of any weight"
    assert booking("B.dogRule(1, [])") == ""
    assert booking("B.dogRule(2, ['12', '18'])") == "", "two dogs at 30 lb together are fine"
    assert "30 lb" in booking("B.dogRule(2, ['12', '18.5'])")
    assert "weights" in booking("B.dogRule(2, ['12', ''])")
    assert booking("B.dogRule(3, ['5', '5'])")


def test_an_rsvp_is_checked_against_the_session():
    sunday = json.dumps(SCHEDULE["sessions"][1])
    friday = json.dumps(SCHEDULE["sessions"][0])
    now = "Date.UTC(2026, 10, 23)"
    ok = "{name: 'Ann', email: 'ann@example.com', phone: '480 555 0100', people: 2, dogs: 0, now: %s}" % now

    def fields(s, r):
        return [e["field"] for e in booking(f"B.check({s}, {r})")]

    assert fields(sunday, ok) == []
    assert fields(sunday, ok.replace("dogs: 0", "dogs: 2, dogWeights: ['10', '15']")) == []
    assert fields(sunday, ok.replace("dogs: 0", "dogs: 2, dogWeights: ['20', '15']")) == ["dogs"]
    assert fields(sunday, ok.replace("dogs: 0", "dogs: 1, dogWeights: ['90']")) == [], "one dog of any size"
    assert fields(friday, ok.replace("dogs: 0", "dogs: 1")) == ["dogs"], "Fridays are people only"
    assert fields(sunday, ok.replace("people: 2", "people: 9")) == ["people"], "Sundays: 8 people max"
    assert fields(friday, ok.replace("people: 2", "people: 11")) == ["people"], "10 people max"
    assert fields(friday, ok.replace("people: 2", "people: 10")) == []
    nearly = json.dumps({**SCHEDULE["sessions"][1], "booked": 7, "dogsBooked": 3})
    assert fields(nearly, ok.replace("people: 2", "people: 1").replace("dogs: 0", "dogs: 2, dogWeights: ['5', '5']")) == ["dogs"]
    assert fields(nearly, ok) == ["people"], "only 1 of 8 spots left"
    full = json.dumps({**SCHEDULE["sessions"][0], "booked": 10})
    assert fields(full, ok.replace("people: 2", "people: 1")) == ["slot"]
    assert fields(friday, ok.replace(now, "Date.UTC(2026, 11, 31)")) == ["slot"], "past sessions can't be booked"
    assert set(fields(friday, "{name: '', email: 'x', phone: '12', people: 1, dogs: 0, now: %s}" % now)) == {
        "name", "email", "phone"}
    # Linda (2026-12-04): phone/text required, email optional
    assert fields(friday, ok.replace("'ann@example.com'", "''")) == [], "no email is fine"
    assert fields(friday, ok.replace("email: 'ann@example.com', ", "")) == []
    assert fields(friday, ok.replace("'480 555 0100'", "''")) == ["phone"], "the phone is required"
    assert fields(friday, ok.replace("'480 555 0100'", "'480-CALL-NOW'")) == ["phone"]
    assert booking("B.spotsLeft({capacity: 10, booked: 3})") == 7
    assert booking(f"B.total({sunday}, 3)") == 90


GOOD_PHONES = {"4805550123": "480-555-0123", "480-555-0123": "480-555-0123", "(480) 555-0123": "480-555-0123",
               "480.555.0123": "480-555-0123", "480 555 0123": "480-555-0123", " 480-555-0123 ": "480-555-0123",
               "+1 480 555 0123": "480-555-0123", "1-480-555-0123": "480-555-0123", "+1 (480) 555-0123": "480-555-0123",
               "602-265-6136": "602-265-6136", "(520)7654321": "520-765-4321"}
JUNK_PHONES = ["", "   ", "12", "555-0123", "480-555-012", "480-555-01234", "2480-555-0123", "123-456-7890",
               "023-456-7890", "480-055-0123", "480-155-0123", "000-000-0000", "222-222-2222", "911-555-0123",
               "480-911-0123", "480-CALL-NOW", "call me", "480 555 0123 ext 2", "+44 20 7946 0958", "480+555+0123",
               "abc@example.com"]


def test_us_phone_numbers_normal_formats_in_junk_out():
    got = booking(f"{json.dumps(list(GOOD_PHONES))}.map(B.usPhone)")
    assert dict(zip(GOOD_PHONES, got)) == GOOD_PHONES
    got = booking(f"{json.dumps(JUNK_PHONES)}.map(B.usPhone)")
    assert dict(zip(JUNK_PHONES, got)) == {p: "" for p in JUNK_PHONES}


def test_the_other_forms_use_the_same_phone_rule():
    # script.js (Get in touch, text list) keeps its own copy of B.usPhone from booking.js: the two must not drift
    body = re.search(r"B\.usPhone = function \(raw\) \{\n(.*?)\n  \};", (SITE / "booking.js").read_text(encoding="utf-8"), re.S)
    copy = re.search(r"function usPhone\(raw\) \{\n(.*?)\n  \}", (SITE / "script.js").read_text(encoding="utf-8"), re.S)
    assert body and copy and body.group(1) == copy.group(1)


def test_an_rsvp_without_an_email_still_reaches_her_with_the_phone():
    friday = json.dumps(SCHEDULE["sessions"][0])
    r = "{name: 'Ann', email: '', phone: '(480) 555 0123', people: 2, dogs: 0, dogWeights: ['', ''], notes: ''}"
    text = booking(f"B.summary({friday}, {r})")
    assert "Phone: 480-555-0123" in text and "Email" not in text
    assert "Announcement texts: no" in text
    sent = booking(f"B.payload({friday}, {r})")
    assert "email" not in sent, "an empty email isn't sent to the form service (it is the reply-to there)"
    assert sent["phone"] == "480-555-0123" and "Phone: 480-555-0123" in sent["message"]
    assert sent["announcement_texts"] == "no"
    sms = booking(f"B.smsLink('{PHONE}', B.summary({friday}, {r}))")
    assert sms.startswith("sms:+14802656136?&body=") and "480-555-0123" in sms
    r2 = r.replace("email: ''", "email: ' ann@example.com '").replace("notes: ''", "texts: true, notes: ''")
    assert "Email: ann@example.com" in booking(f"B.summary({friday}, {r2})")
    sent = booking(f"B.payload({friday}, {r2})")
    assert sent["email"] == "ann@example.com" and sent["announcement_texts"] == "yes"
    assert "Announcement texts: yes, agreed on the website" in sent["message"]


def form_html(form_id: str) -> str:
    return re.search(rf'<form [^>]*id="{form_id}".*?</form>', PAGE, re.S).group(0)


def test_every_form_needs_a_phone_and_the_email_is_optional():
    # Linda, 2026-12-04: "Can we make phone/text required and email optional? ... def send out text messages and
    # announcements via texting."
    consent = ("I agree to receive text messages and announcements from Sound Vibration Sanctuary. "
               "Message and data rates may apply. Reply STOP to opt out.")
    for form_id in ["rsvp-form", "book-form", "news-form"]:
        form = form_html(form_id)
        phone = re.search(r'<input [^>]*name="phone"[^>]*>', form).group(0)
        email = re.search(r'<input [^>]*name="email"[^>]*>', form).group(0)
        assert 'type="tel"' in phone and " required" in phone, form_id
        assert " required" not in email, form_id
        email_id = re.search(r'id="([^"]+)"', email).group(1)
        assert re.search(rf'<label[^>]+for="{email_id}">Email \(optional\)</label>', form), form_id
        assert "Phone (optional)" not in form
    news = form_html("news-form")
    assert "By joining, you agree to receive text messages and announcements" in news and consent.split(". ", 1)[1] in news
    assert news.index('name="phone"') < news.index('name="email"')
    for form_id in ["rsvp-form", "book-form"]:   # an opt-in for announcements, never ticked for them
        box = re.search(r'<label class="consent"[^>]*>(.*?)</label>', form_html(form_id), re.S).group(1)
        assert consent in box and "checked" not in box and 'type="checkbox"' in box
    words = re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->|<script.*?</script>", "", PAGE, flags=re.S))   # what visitors read
    assert not re.search(r"mailing list|newsletter|we.ll (e-?mail|send you an e-?mail)", words, re.I)
    assert "Join our text list" in PAGE


def test_rsvps_go_to_a_free_form_service_or_fall_back_to_a_text():
    assert booking("B.endpoint('')") is None
    assert booking("B.endpoint('abcd-1234')") == {"url": "https://api.web3forms.com/submit", "key": "abcd-1234"}
    assert booking("B.endpoint('https://formspree.io/f/xyz')") == {"url": "https://formspree.io/f/xyz", "key": None}
    assert booking("B.smsLink('480-265-6136', 'Hi there')") == "sms:+14802656136?&body=Hi%20there"


def test_rsvp_destination_comes_from_the_one_config_setting():
    assert booking("B.settings({}, {})") == {"email": "", "form": ""}
    assert booking("B.settings({}, {rsvpEmail: ' her@example.com '})") == {"email": "her@example.com", "form": ""}
    assert booking("B.settings({}, {rsvpFormKey: 'abc-123'})") == {"email": "", "form": "abc-123"}
    assert booking("B.settings({email: 'old@example.com', form: 'k'}, {rsvpEmail: '', rsvpFormKey: ''})") == {
        "email": "old@example.com", "form": "k"}, "an older schedule.json with email/form still works"
    assert booking("B.settings({email: 'old@example.com'}, {rsvpEmail: 'new@example.com'})")["email"] == "new@example.com"
    assert booking("B.settings({}, {rsvpEmail: 'PUT HER EMAIL HERE'})")["email"] == "", "a note is not an address"


def test_her_wellness_rates_flier():
    """Her flier "Wellness Rates & Offerings" (updated January 2026): services, prices, wording, rules, care note."""
    for name, price in [("Group sound meditation", "$20"), ("Private sound healing", "$80"),
                        ("Sound meditation with your dog", "$30"), ("On-body Tibetan bowl vibration", "$100"),
                        ("Chakra reading &amp; balancing", "$100"), ("Oracle card reading", "$35")]:
        assert re.search(re.escape(name) + r".{0,120}?" + re.escape(price), PAGE, re.S), name
    for words in ["tailored to your intentions", "Dogs must be leashed and non-reactive",
                  "Proceeds are donated to local animal rescues", "a sense of energetic alignment and inner harmony",
                  "Insightful oracle card readings offering guidance, reflection, and intuitive clarity",
                  "exploring crystal properties, energetic awareness, and intention setting. $20 per person",
                  "Rates subject to change", "not a substitute for medical or mental health care",
                  "Certified Crystal Practitioner and Sound Healing Practitioner, by appointment and in scheduled classes"]:
        assert words in PAGE, words
    assert "up to 14" not in PAGE, "her flier still says 14 for private groups; the owner has since made it 10"


def test_her_name_is_on_the_page():
    assert "With love, Linda Huss" in PAGE and "Facilitated by Linda Huss" in PAGE
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.S)
    assert json.loads(m.group(1))["founder"]["name"] == "Linda Huss"


def test_page_basics_for_seo_and_accessibility():
    assert '<html lang="en">' in PAGE and 'name="viewport"' in PAGE and 'name="description"' in PAGE
    assert 'rel="canonical"' in PAGE and 'property="og:image"' in PAGE
    assert len(tags("h1")) == 1
    for a in tags("input") + tags("select") + tags("textarea"):
        assert re.search(rf'<label[^>]+for="{a["id"]}"', PAGE), f"#{a['id']} needs a label"
    for a in tags("a"):
        if a.get("target") == "_blank":
            assert "noopener" in a.get("rel", "")
    assert tags("iframe")[0].get("title")


# ------------------------------------------------------------------------------------------- TOB's website builder
@pytest.fixture
def builder(tmp_path, monkeypatch):
    if str(TOB) not in sys.path:
        sys.path.insert(0, str(TOB))
    try:
        from tob.sitebuilder.server import BuilderApi
    except Exception:   # noqa: BLE001
        pytest.skip("TOB's website builder isn't on this PC")
    monkeypatch.setenv("TOB_DATA_DIR", str(tmp_path / "data"))
    dev = tmp_path / "dev"
    site = dev / "soundvibrationsanctuary"
    shutil.copytree(SITE, site, ignore=shutil.ignore_patterns(".git", "tests", "__pycache__", ".pytest_cache"))
    return BuilderApi(dev), site


def test_it_opens_cleanly_in_the_website_builder(builder):
    from tob.sitebuilder import htmlmap

    api, site = builder
    info = api.call("GET", "info")
    card = [s for s in info["sites"] if s["name"] == site.name][0]
    assert card["title"].startswith("Sound Vibration Sanctuary") and card["thumb"].startswith("images/")
    s = api.call("POST", "open", {}, {"folder": str(site)})["site"]
    page = api.page(s["key"], "index.html")
    assert not page["notes"]
    pm = api.sessions[page["rev"]].pm
    body = [e for e in pm.els if e.tag == "body"][0]
    inside = [pm.els[i] for i in pm.inside(body.id)]
    unknown = [e.tag for e in inside if not e.known]
    assert not unknown, f"elements the builder can't edit on their own: {unknown}"
    assert htmlmap.strip_ids(page["html"]) == PAGE
    assert api.sites[s["key"]].images_dir == "images"


def test_a_live_edit_in_the_builder_lands_as_a_small_exact_change(builder):
    api, site = builder
    s = api.call("POST", "open", {}, {"folder": str(site)})["site"]
    page = api.page(s["key"], "index.html")
    pm = api.sessions[page["rev"]].pm
    h1 = [e for e in pm.els if e.tag == "h1"][0]
    name = [e for e in pm.els if e.tag == "h2" and pm.inner(e.id) == "Crystals, specimens, gifts &amp; jewelry"][0]
    res = api.save({"site": s["key"], "rev": page["rev"], "removed": [],
                    "patches": [[h1.id, f"\x01S{h1.id}\x02Find Your Calm</h1>"],
                                [name.id, f"\x01S{name.id}\x02Crystals, specimens and gifts</h2>"]]})
    assert res["ok"] and res["wrote"] == ["index.html"]
    text = (site / "index.html").read_text(encoding="utf-8")
    assert text == PAGE.replace(">Discover Inner Peace</h1>", ">Find Your Calm</h1>").replace(
        'Crystals, specimens, gifts &amp; jewelry</h2>', 'Crystals, specimens and gifts</h2>')


def test_no_shop_tab_she_does_not_sell_online():
    # Linda (2026-11-27): no "Shop" tab, she doesn't take online orders; the in-person shop section stays
    assert '>Shop</a>' not in PAGE
    assert 'id="shop"' in PAGE and "Mon to Fri, 11 am to 2 pm" in PAGE
    assert 'href="#shop">Visit us in the shop</a>' in PAGE
    assert not re.search(r"order online|online order|add to cart|checkout", PAGE, re.I)


GONG_NOTE = ("<strong>A note about the gong.</strong> Our sound healing meditations include a gong that sends a deep, "
             "resonant wave of sound and vibration through the room. The sound can build quickly and become quite loud. "
             "If you have combat-related PTSD or are sensitive to sudden loud sounds, please attend only if you feel "
             "comfortable with the gong being part of your meditation.")


def section(sid: str) -> str:
    return re.search(rf'<section[^>]*id="{sid}".*?</section>', PAGE, re.S).group(0)


def test_her_gong_note_is_with_the_sessions_and_the_booking():
    # Linda, 2026-12-02: a gentle, visible notice where sessions are described and where people book
    assert PAGE.count(GONG_NOTE) == 2
    assert GONG_NOTE in section("sessions") and GONG_NOTE in section("rsvp")


def test_qhht_is_coming_january_2027_and_cannot_be_booked_yet():
    # Linda, 2026-12-02: "For the QHHT can you put coming January 2027?"
    shown = re.sub(r"<!--.*?-->", "", PAGE, flags=re.S)
    assert "coming soon" not in shown.lower(), "QHHT now has a date"
    soon = re.search(r'<div class="soon">.*?</div>\s*<a[^>]*>[^<]*</a>', shown, re.S).group(0)
    assert '<span class="soon-tag">Coming January 2027</span>' in soon
    assert "$" not in soon and "Book this" not in soon and "#rsvp" not in soon, "no price or booking for QHHT yet"
    assert "<option>Past Life Regression (coming January 2027)</option>" in PAGE
    assert "QHHT" not in re.search(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.S).group(1)


def test_her_story_in_her_own_words():
    about = section("about")
    for words in ["I created Sound Vibration Sanctuary in Apache Junction to serve others",
                  "Learning to meditate during the Life Coach program at Southwest Institute of Healing Arts (SWIHA)",
                  "Music has been part of my life since I was three. Being clairaudient",
                  "while I was experiencing ankle inflammation. It subsided within a few days and hasn't returned.",
                  "share our best energy with people and pets whom we love",
                  "With love, Linda Huss",
                  "Owner and Sound Healing Practitioner at Sound Vibration Sanctuary",
                  "Certified Crystal Practitioner and graduate of Hibiscus Moon Academy",
                  "Graduate of the Life Coach program at Southwest Institute of Healing Arts (SWIHA)"]:
        assert words in about, words
    assert "born from a personal journey" not in PAGE, "the old story is replaced by hers"
    # her ankle story is her own experience, never a promise: no health claims added anywhere
    assert not re.search(r"\b(cures?|heals? your|guaranteed?|treats? (pain|inflammation))\b",
                         re.sub(r"<!--.*?-->", "", PAGE, flags=re.S), re.I)


def test_her_sound_meditation_description():
    card = re.search(r"<h3>Group sound meditation</h3>.*?</article>", PAGE, re.S).group(0)
    assert ("Settle into deep relaxation with crystal singing bowls, Tibetan bowls, gongs, and the ocean drum. Let their "
            "gentle rhythms guide your meditation as you explore harmony between heart and mind.") in card


def test_her_december_photos_are_placed():
    srcs = {a["src"]: a for a in tags("img")}
    for f in ["images/singing-bowls-on-table.webp", "images/crystals/amethyst-geode.webp",
              "images/crystals/ammonite-and-spheres.webp", "images/crystals/agate-slice.webp",
              "images/crystals/tumbled-stones.webp"]:
        assert f in srcs and len(srcs[f]["alt"]) > 30, f
        assert (SITE / f).stat().st_size < 300_000, f
    for f in ["shop-shelves-6", "shop-shelves-7", "treatment-table-bowls", "treatment-room"]:
        assert (SITE / "images" / f"{f}.webp").is_file(), f"{f} stays available for Swap picture"


def test_rsvps_and_messages_go_to_her_email():
    # set 2026-12-02: the RSVP, Get in touch and mailing list forms open an email to her (texting stays offered too)
    assert CONFIG["rsvpEmail"] == LINDA_EMAIL
    assert booking(f"B.settings({{}}, {json.dumps(CONFIG)})") == {"email": LINDA_EMAIL, "form": ""}
    readme = (SITE / "README.md").read_text(encoding="utf-8") + json.dumps(CONFIG["_README"])
    assert "not known yet" not in readme and "(as now)" not in readme, "the notes still say her email is unknown"


# GitHub Pages: the same files must work under the github.io preview (/sound-vibration-sanctuary/) and at the root
# of her domain, so nothing may start with "/" (that would mean the root of yuwakuuu.github.io in the preview).
SITE_FILES = ["index.html", "list.html", "privacy.html", "style.css", "script.js", "booking.js"]


def test_her_old_list_address_still_leads_to_the_prices():
    # her GoDaddy site's price list was at /list; Pages serves list.html there, in the preview and on her domain
    page = (SITE / "list.html").read_text(encoding="utf-8")
    assert 'content="0; url=./#sessions"' in page and "location.replace('./#sessions')" in page
    assert 'href="./#sessions"' in page and 'id="sessions"' in PAGE


def local_refs(text: str) -> list[str]:
    refs = re.findall(r'(?:href|src|content)\s*=\s*"([^"]*)"', text)
    refs += re.findall(r"url\(\s*['\"]?([^'\")]+)", text)
    refs += re.findall(r"""(?:fetch|getJSON)\(\s*['"]([^'"]+)""", text)
    # page-local files only: no web addresses, links (mailto/sms/tel/data), anchors or plain meta words
    return [r for r in refs if re.search(r"\.(html|webp|png|jpe?g|css|js|json|svg|ico|woff2?)$", r)
            and not re.match(r"(?i)(https?:)?//|mailto:|sms:|tel:|data:", r)]


def test_paths_work_in_the_preview_and_at_her_domain():
    for f in SITE_FILES:
        refs = local_refs((SITE / f).read_text(encoding="utf-8"))
        rooted = [r for r in refs if r.startswith("/")]
        assert not rooted, f"{f} has root paths that break under /sound-vibration-sanctuary/: {rooted}"
        for r in refs:
            assert (SITE / r).is_file(), f"{f} links {r}, which is missing"
    assert len(local_refs(PAGE)) > 20
    for f in ["script.js", "booking.js"]:
        assert re.search(r"""['"]data/(config|schedule)\.json['"]""", (SITE / f).read_text(encoding="utf-8"))


def test_canonical_and_share_tags_point_at_her_domain():
    link = {a.get("rel"): a.get("href") for a in tags("link")}
    meta = {a.get("property"): a.get("content") for a in tags("meta") if a.get("property")}
    assert link["canonical"] == DOMAIN
    assert meta["og:url"] == DOMAIN and meta["og:image"] == DOMAIN + "og.jpg"
    assert (SITE / "og.jpg").is_file()
    schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.S).group(1))
    assert schema["url"] == DOMAIN


def test_ready_for_github_pages_on_her_domain():
    assert (SITE / ".nojekyll").is_file(), "Pages serves the files exactly as they are"
    # Her domain is switched to GitHub Pages (2026-12-02): the CNAME file says which domain Pages answers on
    assert (SITE / "CNAME").read_text(encoding="utf-8").strip() == "soundvibrationsanctuary.com"
    golive = (SITE / "GO-LIVE.md").read_text(encoding="utf-8")
    for ip in ["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"]:
        assert ip in golive
    for words in ["yuwakuuu.github.io", "WebsiteBuilder Site", "paylinks.commerce.godaddy.com", "_dmarc",
                  "_domainconnect", "https://yuwakuuu.github.io/sound-vibration-sanctuary/"]:
        assert words in golive, words
    # nothing private is published with the site
    tracked = subprocess.run(["git", "ls-files"], cwd=SITE, capture_output=True, text=True).stdout.split()
    if tracked:
        assert not [t for t in tracked if re.search(r"(^|/)(\.env|.*\.key|.*\.pem|secrets?\.|credentials|brain/)", t)]


# The privacy policy (privacy.html, 2026-12-15) says what the site really does. These fail when the forms, config.json
# or the outside services change and the policy doesn't: update its words, and the date at its top, with them.
POLICY = (SITE / "privacy.html").read_text(encoding="utf-8")


def words(page: str) -> str:
    """The text visitors read, on one line."""
    page = re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", page)).split())


def test_the_home_page_links_the_privacy_policy():
    footer = re.search(r'<footer class="site-footer">.*?</footer>', PAGE, re.S).group(0)
    assert re.search(r'<a [^>]*href="privacy\.html"[^>]*>Privacy policy</a>', footer)


def test_the_policy_names_everything_the_forms_ask_for():
    # what each form field is called in the policy; slot is the session picked, company is the spam trap
    says = {"name": "your name", "phone": "mobile number", "email": "email", "slot": "the session",
            "people": "how many people", "dogs": "bringing dogs", "dog1": "what they weigh", "dog2": "what they weigh",
            "notes": "notes", "session": "what you're interested in", "message": "message",
            "texts": "tick the box that asks for them", "company": ""}
    forms = {"rsvp-form": "RSVP form:", "book-form": "Get in touch form:", "news-form": "Text list:"}
    assert set(re.findall(r'<form [^>]*id="([^"]+)"', PAGE)) == set(forms), "a new form: add it to privacy.html"
    for form_id, label in forms.items():
        item = words(re.search(rf"<li><strong>{label}</strong>(.*?)</li>", POLICY, re.S).group(1))
        for field in re.findall(r'<(?:input|select|textarea)\b[^>]*?\bname="([^"]+)"', form_html(form_id)):
            assert field in says, f"{form_id} now asks for {field}: say so in privacy.html"
            assert says[field] in (words(POLICY) if field == "texts" else item), f"{form_id}: {field}"


def test_the_policy_is_true_about_where_messages_go():
    text = words(POLICY)
    # with a form key the RSVPs would go through that service, and these lines would be wrong
    assert not CONFIG["rsvpFormKey"], "name the form service in privacy.html, then update this test"
    assert "The forms don't send anything by themselves" in text and "The website keeps no copy" in text
    # without JavaScript the browser would send what they typed to the host in the address, so the forms aren't shown
    hidden = re.search(r"<noscript><style>(.*?) \{ display: none; \}</style></noscript>", PAGE).group(1)
    assert set(hidden.split(", ")) == {"#" + i for i in re.findall(r'<form [^>]*id="([^"]+)"', PAGE)}
    assert CONFIG["rsvpEmail"].endswith("@gmail.com") and "Our email is with Gmail" in text


def test_the_policy_names_every_outside_service():
    named = {"fonts.googleapis.com": "Google Fonts", "fonts.gstatic.com": "Google Fonts",
             "maps.google.com": "Google Maps"}
    for page in (PAGE, POLICY):
        loads = re.findall(r'<(?:iframe|script|img|link|source|video)\b[^>]*?\b(?:src|href)="https?://([^/"]+)', page)
        for host in set(loads) - {"soundvibrationsanctuary.com"}:   # the canonical link is her own address
            assert host in named, f"the page loads from {host}: name it in privacy.html"
            assert f"<strong>{named[host]}</strong>" in POLICY
    assert "<strong>GitHub Pages</strong>" in POLICY and (SITE / "CNAME").is_file()   # who hosts it
    assert "This website sets no cookies of its own. It has no ads, no analytics and no tracking pixels." in words(POLICY)
    code = PAGE + POLICY + "".join((SITE / f).read_text(encoding="utf-8") for f in ["script.js", "booking.js"])
    tracking = r"document\.cookie|localStorage|sessionStorage|indexedDB|gtag\(|googletagmanager|google-analytics|fbq\("
    assert not re.search(tracking, code), "the site now stores or tracks something: say so in privacy.html"


def test_a_link_under_the_calendar_lands_right_without_pulling_anyone_back():
    assert booking("[B.landAgain('#contact', 'navigate', false), B.landAgain('', 'navigate', false)]") == [True, False]
    assert booking("['reload', 'back_forward', undefined].map(v => B.landAgain('#contact', v, false))") == [False] * 3
    assert booking("B.landAgain('#contact', 'navigate', true)") is False, "they've already scrolled, tapped or typed"
    assert "B.landAgain(location.hash" in (SITE / "booking.js").read_text(encoding="utf-8")


def test_the_policy_page_matches_the_site():
    for part in [r"<header class=\"site-header\".*?</header>", r"<footer class=\"site-footer\">.*?</footer>"]:
        home, policy = (re.search(part, p, re.S).group(0) for p in (PAGE, POLICY))
        # the same menu and footer, apart from links that start at the home page and the mark on the page you're on
        policy = policy.replace('href="./#', 'href="#').replace(' aria-current="page"', "")
        assert re.findall(r'href="([^"]+)"', policy.replace('href="./"', 'href="#top"')) == re.findall(r'href="([^"]+)"', home)
        assert words(policy) == words(home)
    for section in set(re.findall(r'href="\./#([^"]+)"', POLICY)):
        assert f'id="{section}"' in PAGE, f"the policy links to #{section}, which the home page doesn't have"
    assert POLICY.count("<h1>") == 1 and '<html lang="en">' in POLICY and 'href="#main"' in POLICY
    assert f'<link rel="canonical" href="{DOMAIN}privacy.html">' in POLICY
    assert re.search(r"In effect since [A-Z][a-z]+ \d{1,2}, 20\d\d", words(POLICY))
    assert PHONE in POLICY and "212 W Superstition Blvd, Suite 103" in POLICY
    assert not re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", POLICY), "her address stays in config.json"
