# Go live on soundvibrationsanctuary.com

**Status, 2026-12-04 (job #457): the switch is done.** Her domain resolves to GitHub Pages (the four 185.199.x.153
addresses; `www` is an alias of yuwakuuu.github.io), https://soundvibrationsanctuary.com/ is served by GitHub.com, and
the repo has the `CNAME` file, so keep it. Publishing a change now means pushing to `main`; Pages updates her domain
within a few minutes. Her GoDaddy Website Builder site stays as the rollback (below): never delete, unpublish or
cancel it.

Prepared 2026-12-02 (job #440), before the switch; the steps are kept as the record and for the rollback. When it was
written, DNS, GoDaddy and her current site were untouched. Her current GoDaddy site is backed up (read-only copy) in
`C:\Dev\_backups\soundvibrationsanctuary-live-2026-12-02\` (see `NOTES.md` there).

## Where the new site is now
- Repo: https://github.com/yuwakuuu/sound-vibration-sanctuary (branch `main`, folder `/`), GitHub Pages is on.
- **Preview: https://yuwakuuu.github.io/sound-vibration-sanctuary/**
- All paths are relative, so the same files work there and at the root of her domain. The canonical link, share tags
  and schema already say `https://soundvibrationsanctuary.com/`.
- There is no `CNAME` file and no custom domain in Pages yet, on purpose: either one makes the preview send people to
  her domain, which still shows the GoDaddy site.

## Her DNS today (GoDaddy, read from public DNS on 2026-12-02)
| Type | Name | Value | What to do |
|---|---|---|---|
| A | @ | WebsiteBuilder Site (resolves to 13.248.243.5 and 76.223.105.230) | **REPLACE** (below) |
| CNAME | www | @ | **CHANGE** to `yuwakuuu.github.io` |
| NS | @ | ns29.domaincontrol.com, ns30.domaincontrol.com | KEEP |
| CNAME | _domainconnect | _domainconnect.gd.domaincontrol.com | KEEP |
| CNAME | pay | paylinks.commerce.godaddy.com | KEEP (her GoDaddy pay links) |
| TXT | _dmarc | v=DMARC1; p=quarantine; adkim=r; aspf=r; rua=mailto:dmarc_rua@onsecureserver.net; | KEEP |

There are no MX records, so no email runs on the domain; her email (Gmail) is not affected by any of this. Don't
delete anything else that shows in GoDaddy's list (SOA and other records GoDaddy adds itself).

## The records to set
| Type | Name | Value | TTL |
|---|---|---|---|
| A | @ | 185.199.108.153 | 1 hour |
| A | @ | 185.199.109.153 | 1 hour |
| A | @ | 185.199.110.153 | 1 hour |
| A | @ | 185.199.111.153 | 1 hour |
| CNAME | www | yuwakuuu.github.io | 1 hour |

Optional (IPv6, also GitHub Pages): AAAA @ `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`,
`2606:50c0:8003::153`.

## Order of steps
1. **Check the preview** (https://yuwakuuu.github.io/sound-vibration-sanctuary/) on a phone and a computer: the
   calendar, an RSVP (it opens an email to lindahussdogmom@gmail.com and offers a text to 480-265-6136), Get in
   touch, the mailing list, the map. Linda happy with it.
2. **Optional but recommended: verify the domain with GitHub** (github.com > Settings > Pages > Add a domain:
   `soundvibrationsanctuary.com`). GitHub shows one TXT record (`_github-pages-challenge-yuwakuuu`); add it in
   GoDaddy, then click Verify. This stops anyone else's Pages site from claiming her domain.
3. **In GoDaddy DNS** (Domain > DNS > DNS Records):
   - edit the A record `@` whose value is **WebsiteBuilder Site** and set it to `185.199.108.153`;
   - add three more A records on `@`: `185.199.109.153`, `185.199.110.153`, `185.199.111.153`;
   - edit the CNAME `www` (now `@`) to `yuwakuuu.github.io`;
   - leave NS, `_domainconnect`, `pay` and `_dmarc` exactly as they are.
   If GoDaddy refuses to edit the WebsiteBuilder A record because the domain is connected to Website Builder,
   change the domain in Website Builder's site settings instead. Do **not** delete or unpublish her Website Builder
   site; it is the rollback.
4. **Point Pages at the domain**: in the repo, Settings > Pages > Custom domain: `soundvibrationsanctuary.com`, Save.
   (This commits a `CNAME` file containing `soundvibrationsanctuary.com` to `main`; run `git pull` in
   `C:\Dev\crystalscrosses-redesign` afterwards so the website builder's next Publish doesn't conflict. Adding that
   file by hand and pushing does the same.) Then also remove the test in `tests/test_site.py` that says there is no
   `CNAME` yet (`test_ready_for_github_pages_without_taking_her_domain_yet`), or change it to expect the file.
5. **Wait** until Pages says the DNS check passed (minutes to a few hours), then tick **Enforce HTTPS** (the
   certificate can take up to an hour to appear).
6. Run the checks below. Keep her GoDaddy Website Builder plan until Linda decides; it costs nothing to keep for a
   few weeks as the rollback.

## Roll back (if anything looks wrong)
1. In GoDaddy DNS, set the A record `@` back to **WebsiteBuilder Site** (pick it from the value list; it resolves to
   13.248.243.5 and 76.223.105.230) and delete the three extra `185.199.x.153` A records (and any AAAA ones added).
2. Set the CNAME `www` back to `@`.
3. In the repo, clear Settings > Pages > Custom domain (or delete the `CNAME` file and push), so the preview at
   https://yuwakuuu.github.io/sound-vibration-sanctuary/ works again.
Her GoDaddy site comes back as soon as DNS updates (up to the 1-hour TTL).

## Checks after the switch
- `nslookup soundvibrationsanctuary.com 8.8.8.8` shows the four 185.199.x.153 addresses;
  `nslookup www.soundvibrationsanctuary.com 8.8.8.8` shows yuwakuuu.github.io.
- https://soundvibrationsanctuary.com/ opens the new site with a padlock (no certificate warning);
  http://soundvibrationsanctuary.com/ and https://www.soundvibrationsanctuary.com/ both land on it.
- `curl -I https://soundvibrationsanctuary.com/` says `server: GitHub.com`.
- On a phone: the calendar shows the next sessions with spots left, an RSVP opens an email to
  lindahussdogmom@gmail.com and offers the text to 480-265-6136; Get in touch and the text list need a phone number
  (email optional), open an email and offer a text; the map and Directions work; the singing bowl plays.
- https://soundvibrationsanctuary.com/og.jpg loads (the link preview picture), and a shared link shows it.
- The records to keep are still there: `nslookup -type=cname pay.soundvibrationsanctuary.com 8.8.8.8`
  (paylinks.commerce.godaddy.com), `nslookup -type=txt _dmarc.soundvibrationsanctuary.com 8.8.8.8`.
- Her old price-list address https://soundvibrationsanctuary.com/list lands on the sessions and prices of the new
  page (`list.html` does that; in the preview it is https://yuwakuuu.github.io/sound-vibration-sanctuary/list).
- Optional: add the site to Google Search Console so Google picks up the new page quickly.
