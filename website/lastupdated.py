"""MkDocs hook: "Last updated <date>" at the foot of every page, the date of the last git commit that changed what
the page is made from in this repository.

A page that is a repository file under its own path (order/README.md, LICENSE.md, kicad/FABRICATED.md) is its own
source. Every other page names its sources in mkdocs.yml (extra: last_updated_sources: the page's path mapped to a
file, a folder, or a list of them), and carries the latest date among them. A page with no source found gets no line.

The GitHub workflow checks out the whole history (fetch-depth: 0), or every page would carry the date of the last
commit."""
import datetime, os, subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the repository this folder is in
_dates = {}


def commit_date(path):
    """The date of the last commit that changed path (a file or a folder), or None. The history is read once (one
    git log over every commit, newest first)."""
    if not _dates:
        r = subprocess.run(["git", "-C", REPO, "log", "--format=@%cs", "--name-only"], capture_output=True, text=True)
        date = None
        for line in r.stdout.splitlines():
            if line.startswith("@"): date = line[1:]
            elif line and line not in _dates: _dates[line] = date
        _dates.setdefault("", None)
    if path in _dates: return _dates[path]
    under = [d for p, d in _dates.items() if d and p.startswith(path.rstrip("/") + "/")]
    return max(under) if under else None


def sources_of(uri, extra):
    named = ((extra or {}).get("last_updated_sources") or {}).get(uri)
    if named: return [named] if isinstance(named, str) else list(named)
    return [uri] if os.path.exists(os.path.join(REPO, uri)) else []


def on_page_markdown(markdown, page, config, files):
    dates = [d for d in (commit_date(s) for s in sources_of(page.file.src_uri, config.get("extra"))) if d]
    if not dates: return markdown
    shown = datetime.date.fromisoformat(max(dates)).strftime("%-d %B %Y")
    return markdown.rstrip() + '\n\n<p class="last-updated"><small>Last updated %s</small></p>\n' % shown
