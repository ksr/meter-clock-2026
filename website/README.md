# website/: the meter clock's project website

The project website is built from this repository's own documents with [MkDocs](https://www.mkdocs.org/) and the
[Material](https://squidfunk.github.io/mkdocs-material/) theme. The documents stay where they are; the site is a
readable view of them, with navigation and search. Nothing is written twice: the pages are the repository's
documents, copied or cut up when the site is built, so a fact is changed in the README (or the document it is in)
and the site follows.

**Published since 2026-12-07** at `https://meterclock.cottageworker.com`, the name Ken chose that day; the
address is a setting in `mkdocs-publish.yml`. Every push to `main` publishes the site again.

| File | What |
|---|---|
| `home.md` | the visitor's home page (the site's index). The status paragraphs on it are not in this file: they are taken from the repository README when the site is built |
| `stage.py` | copies what the site uses into `stage/`, keeping repository paths so the links between documents work; cuts the repository README at its `##` headings into the site's pages; puts together the pages that show files in full ("Drawings and renders", "The order's record", the end of "How it was checked") |
| `hooks.py` | MkDocs hook: a link to a repository file that is not on the site goes to that file on GitHub |
| `lastupdated.py` | MkDocs hook: "Last updated", from the git history, at the foot of every page |
| `mkdocs.yml` | the site: navigation, theme, Markdown extensions |
| `mkdocs-publish.yml` | `mkdocs.yml` + the site's address + the Google Analytics tag; only the published build carries the tag |
| `overrides/main.html` | the bar at the top of every page that leads back to cottageworker.com |
| `requirements.txt` | the Python packages, pinned |
| `build.sh` | stage + build (installs the packages into `venv/` on the first run, which needs the network) |

    website/build.sh            build into website/site/
    website/build.sh serve      ... and serve it at http://127.0.0.1:8769 (Ctrl-C stops it)
    website/build.sh publish    the build to publish (with the address and Google Analytics); fails on any warning

`venv/`, `stage/` and `site/` are rebuilt each time and not committed.

## The pages and where each comes from

| Page | From |
|---|---|
| Home | `home.md`, with the README's status paragraphs |
| The board | the README's sections "The board", "The optional FTDI header", "Parts list", "The layout", "The USB connector's footprint" |
| Drawings and renders | links to the PDFs in `docs/` and `kicad/`, and the pictures in `images/` |
| For the software to come | the README's section of that name |
| The first order | the README's section of that name |
| The order files | `order/README.md` |
| Fabricated | `kicad/FABRICATED.md` |
| The order's record | the text files of each `kicad/order-*/` folder, in full |
| The case | the README's section "The case", and the two SVG drawings in `case/laser-2-dial/` |
| How it was checked | the README's section of that name, and `docs/CHECKS.txt` in full |
| Files and licence | the README's sections "Files" and "Licence" |
| Licence | `LICENSE.md` |

A new `##` section in the README has to be given a page in `stage.py` (`PAGES`); the build stops and says so until
it is. A new order folder shows on "The order's record" by itself.

**Never on the site:** anything `stage.py` does not name; a `CLAUDE.md`, if there ever is one; any drawing that is
not Ken's (Molex's drawing of the USB connector is not in this repository at all). No address written with an
at sign and no mailto link: the footer gives the contact address spelled out in words, as Ken's other project
sites do.

## Publishing

`.github/workflows/website.yml` runs on every push to `main` (or by hand: Actions -> website -> Run workflow): it
builds `website/build.sh publish` on GitHub's machine, so every push proves the site builds. It deploys to GitHub
Pages only when the repository variable `PAGES_DEPLOY` is `true` (Settings -> Secrets and variables -> Actions ->
Variables) and Pages is on (Settings -> Pages -> Source: GitHub Actions). Both are set, since 2026-12-07, with
the custom domain `meterclock.cottageworker.com` in Settings -> Pages and a CNAME record `meterclock` ->
`ksr.github.io` in the DNS of cottageworker.com. So a push to `main` is a publication: what is pushed is on the
site a minute or two later.
