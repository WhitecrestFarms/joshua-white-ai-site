# Right at Home Recipes

## Architecture and deployment
The existing website is plain root-level HTML/CSS/JavaScript. CNAME identifies
`doitrightwithjoshuawhite.com`. Before this change, GitHub’s dynamic
`pages-build-deployment` workflow published the site; no custom build existed.
Existing forest/gold styles and the Resources page header/footer are reused.
Only navigation links and a Resources card change in existing HTML files.

## Enable after merging
In repository Settings → Pages → Build and deployment, set Source to **GitHub
Actions**. Merge this PR and run “Build and publish website” manually if necessary.
Confirm a successful deployment with the unchanged custom domain and HTTPS.
This settings change is required: legacy branch publishing bypasses the recipe
build and must not remain the production source. The workflow is included in the
PR but is not scheduled until it is on the default branch. No live deployment or
Pages settings change is performed by creating this PR.

## Release schedule
Chosen first release eligibility: **January 8, 2027, 6:00 AM America/New_York**
(11:00 UTC). Hourly Actions builds run at minute 07, so the first normal eligible
build is 6:07 AM Eastern, followed by build/deployment time. This gives a morning
buffer before social posting. Change publishAt if another time is needed.
All publishAt values are local America/New_York timestamps; Python zoneinfo
applies DST. Ambiguous/nonexistent DST times are rejected. Gating happens on the
server at build time, not in the visitor’s browser. Pages, index results,
structured data, sitemap entries and original cards are emitted only when due.

GitHub scheduled jobs may be delayed or dropped during high load. They are not
an exact-time publishing guarantee. Subsequent hourly runs catch up; a manual
workflow run is available. Public repository schedules can be disabled after
60 days without repository activity. Check Actions before social posts and
ensure the deployment succeeds. Public repository source/history, including
unpublished JSON and recipe cards, remains publicly readable. Build filtering
is not confidentiality protection. Use a private content source if secrecy is
required. Preview clocks must never be added to the production workflow.

## Add a recipe
1. Copy recipe-content/butternut-squash-soup.json with a unique slug.
2. Preserve the recipe’s text; set title, description, categories, ingredients,
   instructions and servingSuggestions. Set publishAt to local Eastern time,
   for example 2027-01-15T06:00:00.
3. Put its original branded image in recipe-content/cards and set card to its
   filename. Do not put unpublished cards in root or downloads.
4. Open a PR; run checks and preview with an explicit test clock:
   `python3 scripts/build_site.py --now 2027-01-08T11:00:00+00:00`.
   Serve _site with any local static server. Generated output is ignored by Git.

Build production: `python3 scripts/build_site.py`.
Tests: `python3 -m unittest discover -s scripts -p 'test_*.py'`.
The root static-file extensions and downloads directory are deliberately copied;
add any future static directory explicitly to the builder. Tooling, Git history,
recipe source and unreleased cards never enter the Pages artifact.

## Recipe fidelity and SEO
The original uploaded image.webp is included byte-for-byte as the downloadable
card, with its Joshua William White / Howard Hanna branding and contact details.
Its 10 ingredients, five instructions and four serving suggestions are transcribed.
No prep time, yield, nutrition, ratings or total time is invented; the original
card supplies none. Recipe JSON-LD and Open Graph/Twitter metadata are generated
only for published recipes. Search rich results are not guaranteed.
