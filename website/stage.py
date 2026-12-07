"""Copy what the meter clock's website shows into stage/, keeping each file's repository path, so the links between
the documents keep working. The source is this repository's working tree, read only: nothing here writes to it.

The site has no text of its own apart from home.md. Its pages are the repository's documents:

  copied as they are     order/README.md, kicad/FABRICATED.md, LICENSE.md, the PDFs, the renders, the pictures of the
                         order files, the text files of each order's record, the two SVG cutting drawings
  cut from README.md     one page for each group of the README's sections (PAGES below), so the README stays the one
                         place where the board is described
  put together here      the home page (home.md + the README's status paragraphs), "Drawings and renders" (links and
                         pictures), "The order's record" (each kicad/order-* folder's text files, shown in full) and
                         the end of "The checks" (docs/CHECKS.txt, shown in full)

hooks.py turns a link to any repository file that is not copied here into a link to it on GitHub.

Never on the site: anything not named in COPY below; CLAUDE.md, if there ever is one; no drawing that is not Ken's.
The script stops if the README has a section that no page takes, so nothing drops off the site unnoticed."""
import glob, os, re, shutil, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the repository this folder is in
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stage")

COPY = ["order/README.md", "kicad/FABRICATED.md", "LICENSE.md",
        "docs/meter-clock-*.pdf", "kicad/meter-clock-*-schematic.pdf", "kicad/meter-clock-*-placement.pdf",
        "docs/CHECKS.txt", "images/meter-clock-*.png", "order/look/*.png",
        "kicad/order-*/*.pdf", "kicad/order-*/*.txt", "case/laser-2-dial/*.svg"]
NEVER = re.compile(r"(^|/)CLAUDE\.md$|^website/|(^|/)\.")

# the README's "## " sections, in the pages they go to: (page file, page title, the sections' headings)
PAGES = [("board.md", "The board", ["The board", "The optional FTDI header", "Parts list", "The layout",
                                    "The USB connector's footprint"]),
         ("software.md", "For the software to come", ["For the software to come"]),
         ("first-order.md", "The first order", ["The first order"]),
         ("case.md", "The case", ["The case"]),
         ("checks.md", "How it was checked", ["How it was checked"]),
         ("files.md", "Files and licence", ["Files", "Licence"])]

RENDERS = [("meter-clock-top.png", "From above, the standard parts fitted"),
           ("meter-clock-angle.png", "At an angle"),
           ("meter-clock-angle-ftdi-fitted.png", "At an angle, with the optional FTDI parts fitted"),
           ("meter-clock-bottom.png", "The back")]
DRAWINGS = [("docs/meter-clock-schematic.pdf", "Schematic"),
            ("docs/meter-clock-layout.pdf", "Layout, four pages at 2.5 times size"),
            ("kicad/meter-clock-rev-6-a-placement.pdf", "Placement drawing, one page"),
            ("docs/meter-clock-usb-1to1.pdf", "The 1:1 print for trying a USB connector")]


def die(msg):
    sys.exit("stage.py: " + msg)


def read(rel):
    return open(os.path.join(REPO, rel), encoding="utf-8").read()


def for_mkdocs(text):
    """GitHub nests a list item indented by two spaces; MkDocs' Markdown wants four. Nothing else is changed."""
    return re.sub(r"(?m)^  (?=[-*] )", "    ", text)


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text.rstrip() + "\n")


def shown(rel):
    """a text file in full, as a block of fixed-width text"""
    text = read(rel).rstrip("\n")
    fence = "````"
    while fence in text: fence += "`"
    return "%stext\n%s\n%s" % (fence, text, fence)


shutil.rmtree(OUT, ignore_errors=True)
n = 0

# --- the copies
paths = set()
for g in COPY:
    found = {os.path.relpath(p, REPO) for p in glob.glob(os.path.join(REPO, g))}
    if not found: die("nothing matches %s" % g)
    paths |= found
for rel in sorted(paths):
    if NEVER.search(rel) or not os.path.isfile(os.path.join(REPO, rel)): die("not for the site: %s" % rel)
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if rel.endswith(".md"): write(rel, for_mkdocs(read(rel)))
    else: shutil.copy2(os.path.join(REPO, rel), dst)
    n += 1

# --- the README, cut at its "## " headings
readme = read("README.md")
if "```" in readme: die("README.md has a code block now: cut it with care (the headings are found line by line)")
parts = re.split(r"(?m)^## (.+)\n", readme)
intro, sections = parts[0], dict(zip(parts[1::2], parts[2::2]))
if len(sections) != len(parts) // 2: die("README.md has two sections of one name")
taken = [s for _, _, names in PAGES for s in names]
for s in sections:
    if s not in taken: die('README.md has a section "%s" that no page takes: add it to PAGES' % s)
for s in taken:
    if s not in sections: die('README.md has no section "%s" any more: change PAGES' % s)
extra = {}                                   # text put after a page's README sections
extra["checks.md"] = ("\n## The full record: docs/CHECKS.txt\n\nThe file [`docs/CHECKS.txt`](docs/CHECKS.txt) as it "
                      "is in the repository:\n\n" + shown("docs/CHECKS.txt") + "\n")
svgs = sorted(glob.glob(os.path.join(REPO, "case", "laser-2-dial", "*.svg")))
extra["case.md"] = ("\n## The two cutting drawings, as the files draw them\n\n" + "\n\n".join(
    "`case/laser-2-dial/%s`\n\n![%s](case/laser-2-dial/%s){ width=\"480\" }" % ((os.path.basename(p),) * 3)
    for p in svgs) + "\n")
for page, title, names in PAGES:
    if len(names) == 1:                      # one section: it is the page, its headings one level up
        body = "# %s\n%s" % (title, re.sub(r"(?m)^#(#+ )", r"\1", sections[names[0]]))
    else:                                    # several: the page's own title, then each section under its heading
        body = "# %s\n" % title
        for i, s in enumerate(names):
            body += sections[s] if (i == 0 and s == title) else "\n## %s\n%s" % (s, sections[s])
    write(page, for_mkdocs(body) + extra.get(page, "")); n += 1

# --- the home page: home.md, with the README's status paragraphs put in at its marker
paragraphs = [p for p in intro.split("\n\n") if p.strip()]
start = [i for i, p in enumerate(paragraphs) if p.lstrip().startswith("**Status")]
if len(start) != 1: die('README.md: one paragraph beginning "**Status" is expected before the first section')
status = [p for p in paragraphs[start[0]:] if not p.lstrip().startswith("![")]
home = open(os.path.join(HERE, "home.md"), encoding="utf-8").read()
MARK = "<!-- STATUS: stage.py puts the README's status paragraphs here -->"
if home.count(MARK) != 1: die("home.md: the status marker is missing")
write("index.md", for_mkdocs(home.replace(MARK, "\n\n".join(p.strip() for p in status)))); n += 1

# --- drawings and renders
page = ["# Drawings and renders", "",
        "What each file is, and how the renders were made, is in the table under [Files](files.md).", "",
        "## Drawings (PDF)", ""]
for rel, label in DRAWINGS:
    if not os.path.exists(os.path.join(OUT, rel)): die("%s is not staged" % rel)
    page.append("- [%s](%s)" % (label, rel))
page += ["", "## Renders", "", "KiCad's pictures of the design with the parts fitted. They are not photographs.", ""]
captions = dict(RENDERS)
for p in [r for r, _ in RENDERS] + sorted(set(os.path.basename(p) for p in glob.glob(os.path.join(OUT, "images", "*.png")))
                                          - set(captions)):
    if not os.path.exists(os.path.join(OUT, "images", p)): die("images/%s is not staged" % p)
    cap = captions.get(p, p)
    page += ["**%s**" % cap, "", '[![%s](images/%s)](images/%s "Open full size")' % (cap, p, p), ""]
write("drawings.md", "\n".join(page)); n += 1

# --- the order's record: each kicad/order-* folder, its text files shown in full
page = ["# The order's record", "",
        "Each order of the board has a folder in `kicad/` that holds what the order was made from, and a line in "
        "[`kicad/FABRICATED.md`](kicad/FABRICATED.md). The folders' text files are shown here in full, as they are "
        "in the repository.", ""]
folders = sorted(d for d in glob.glob(os.path.join(REPO, "kicad", "order-*")) if os.path.isdir(d))
if not folders: page += ["No order has a folder yet.", ""]
for d in folders:
    rel = os.path.relpath(d, REPO)
    page += ["## `%s/`" % rel, ""]
    names = sorted(os.listdir(d))
    texts = [f for f in names if f.endswith(".txt")]
    for f in sorted(texts, key=lambda f: (f != "NOTE.txt", f)):          # the folder's own note first
        page += ["### `%s`" % f, "", shown("%s/%s" % (rel, f)), ""]
    others = [f for f in names if f not in texts and not f.startswith(".")]
    if others:
        page += ["### The other files in the folder", ""] + ["- [`%s`](%s/%s)" % (f, rel, f) for f in others] + [""]
write("order-record.md", "\n".join(page)); n += 1

print("staged %d files" % n)
