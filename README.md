# The Anatomy of a Match: project page

A single static page: `index.html` plus `assets/`. No build step, no JavaScript framework, and no third-party requests. Fonts and figures are all served from `assets/`. It follows the same layout as the WM-TRUST page.

## Where it lives

- Repository: https://github.com/sudeonder/anatomy-of-a-match
- Page: https://sudeonder.github.io/anatomy-of-a-match/ (GitHub Pages: Settings → Pages → "Deploy from a branch", branch `main`, folder `/ (root)`)

To publish a change: edit, then `git add -A && git commit -m "..." && git push`. The page updates within a minute or two.

To preview locally: `python3 -m http.server` in this folder, then open http://localhost:8000. Opening `index.html` directly from disk also works in a normal browser.

## Still to check

Search `index.html` for `EDIT:`. There are two places:

- **Authors.** Link each name to a homepage if you want.
- **BibTeX.** Add the page numbers once the PMLR volume is online.

Also:

- **Links.** Paper points to OpenReview, Code to `github.com/sudeonder/dp-foundation-models`, Poster to `assets/poster.pdf`. Remove any button whose target is not ready.
- **Link preview.** `og:url` and `og:image` in `index.html` hold the page's full address. Change them if the page moves.
- **Dataset licence.** The thumbnails at the top are BRACS slides (`assets/thumbs/`). Check the BRACS licence terms for showing them publicly.

## Editing

- **Text.** Edit `index.html` directly. The numbers come from Tables 2 and 4 and Sections 4.1 to 4.6 of the paper. If a number changes in the paper, change it here too.
- **Images.** `python tools/make_assets.py` rebuilds everything in `assets/` except the fonts and the poster:
  - `assets/thumbs/*.webp`: the two example queries and their top-5 results, white-balanced like the paper's Figure 1.
  - `assets/pipeline.webp`, `assets/severity-matrices.webp`: the pipeline figure and the class-similarity matrices at 2000 px wide.
  - `assets/social-preview.jpg`: the link preview.
  - It reads the figure files and data from `~/Downloads/ml4h_poster` and `~/Downloads/ml4h_cam_ready_figures` (see `--poster` and `--figs`), and prints the HTML for the example strips.
- **Charts.** `python tools/make_charts.py` draws `assets/chart-provenance.webp` and `assets/chart-severity.webp` from the numbers in Tables 2 and 4. The same numbers are in the collapsible tables under the charts, so change both together.
- **Poster.** `assets/poster.pdf` is a copy of `~/Downloads/ml4h_poster/poster.pdf`, and `assets/poster-preview.webp` is its preview image (1200 px wide). Replace both if the poster changes.
- **Colors.** The pastel palette is the block of `--navy`, `--sky`, `--rose` ... variables at the top of the `<style>` in `index.html`; it matches the poster.
- **Logo and icons.** `assets/bilkent.png` is the Bilkent emblem shown in the header. The button icons are inline SVG in `index.html`, so the page still makes no outside requests.
