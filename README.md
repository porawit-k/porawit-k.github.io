# Personal website of Porawit Kamnoedboon

Static site, English (`/`) and Thai (`/th/`), hosted on GitHub Pages.

## How to edit
- **Text about me, education, links:** edit `data/site.json` on github.com (pencil icon) and commit. The site rebuilds in about a minute.
- **Publications:** `data/publications.json`. New papers are added automatically each quarter (15 March, June, September, December) from PubMed and ORCID. You get a GitHub notification when that happens. To move a paper to another topic, change its `"topic"` to one of: `implant`, `digital`, `gero`, `bio`, `misc`.
- **Look and layout:** `scripts/style.css`, `scripts/build.py`.

## Run locally
`python3 scripts/build.py` then open `dist/index.html`.
