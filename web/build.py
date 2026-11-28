"""Build the course website into site/ (standard library only).

Run from anywhere:  python web/build.py

Source of truth:
* the existing teaching material (decks, notes, practice sets, papers, code), copied or
  rendered unchanged;
* web/guides/*.md, the professor-voice pages;
* web/content.py, the course map and the knowledge threads.

The build fails, listing every problem, if:
* a link in any source does not resolve;
* a slide title named in content.py or a guide is not in its deck;
* a copied deck differs from its source;
* the knowledge arc is incomplete: a missing beat, station, checkpoint question or Aha.
"""
import hashlib
import html
import json
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
OUT = ROOT / "site"
sys.path.insert(0, str(WEB))
import content as C  # noqa: E402
import md  # noqa: E402

ERRORS = []


def err(msg):
    if msg not in ERRORS:
        ERRORS.append(msg)


def esc(s):
    return html.escape(str(s), quote=True)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def rel(target, page):
    """Relative URL from page (site path) to target (site path, may carry #fragment)."""
    path, _, frag = target.partition("#")
    if not path:
        return "#" + frag
    r = posixpath.relpath(path, posixpath.dirname(page) or ".")
    return r + ("#" + frag if frag else "")


def tracked(*patterns):
    # tracked files plus new files not yet committed (but never git-ignored ones such as .lake/)
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard", *patterns],
                         capture_output=True, text=True,
                         encoding="utf-8").stdout.split("\n")
    return [p for p in out if p]


# ====================================================================== decks and slide titles
def deck_titles(path):
    s = read(path)
    titles = []
    for sec in re.split(r'<section class="slide', s)[1:]:
        m = re.search(r"<h[12][^>]*>(.*?)</h[12]>", sec, re.S)
        t = html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))) if m else ""
        titles.append(" ".join(t.split()))
    return titles


def norm(t):
    t = " ".join(t.replace("\u2019", "'").split())
    return re.sub(r"\s+([,.:;!?)])", r"\1", t).lower()


DECK = {}                      # lecture id -> (source path, site path, [titles])
for lid, L in C.LECTURES.items():
    src = f"{C.SERIES[L['series']]}/{L['deck']}"
    DECK[lid] = (src, f"slides/{L['series']}/{L['deck']}", deck_titles(src))


def slide_no(lid, title):
    """1-based slide number of the slide whose title is `title` (exact, else unique prefix)."""
    if lid not in DECK:
        err(f"unknown lecture {lid!r} for slide {title!r}")
        return 1
    titles = [norm(t) for t in DECK[lid][2]]
    want = norm(title)
    exact = [i for i, t in enumerate(titles) if t == want]
    if len(exact) == 1:
        return exact[0] + 1
    pref = [i for i, t in enumerate(titles) if t.startswith(want)]
    if len(pref) == 1:
        return pref[0] + 1
    err(f"slide {title!r} in {lid}: {'not found' if not pref else 'ambiguous'} in {DECK[lid][0]}")
    return 1


def slide_url(lid, title):
    n = slide_no(lid, title)
    return f"lectures/{lid}.html#slide-{n}", n


# ====================================================================== site map of sources
CODE_EXT = {".lean": "lean", ".smt2": "smt", ".py": "python", ".js": "js", ".toml": "toml"}
CODE_FILES = [p for p in tracked("lecture", "prerequisites")
              if Path(p).suffix in CODE_EXT and "/slides/" not in p]
CODE_PAGE = {p: f"code/{p}.html" for p in CODE_FILES}

MD_PAGE = {}                   # md source -> (site page, id prefix, default fragment)
for lid, L in C.LECTURES.items():
    MD_PAGE[L["notes"]] = (f"lectures/{lid}.html", "notes-", "notes")
for key, P in C.PRACTICE.items():
    MD_PAGE[P["exercises"]] = (f"practice/{key}.html", "", "")
    MD_PAGE[P["solutions"]] = (f"practice/{key}.html", "", "")
INSTRUCTOR_DOCS = [("HANDOVER.md", "handover-", "The hand-over summary"),
                   ("prerequisites/tools/README.md", "tools-", "Verification tools"),
                   ("prerequisites/README.md", "prereq-", "The prerequisites folder"),
                   ("lecture/README.md", "leanintro-", "The Lean 4 introduction folder"),
                   ("papers/README.md", "papers-", "The papers folder")]
for path, prefix, _ in INSTRUCTOR_DOCS:
    MD_PAGE[path] = ("instructors.html", prefix, prefix.rstrip("-"))
MD_PAGE["papers/SUMMARIES.md"] = ("papers/index.html", "", "")

DECK_PAGE = {src: lid for lid, (src, _, _) in DECK.items()}
DIR_PAGE = {
    "lecture": "stages/undergraduate.html",
    "lecture/lean-intro": "code/index.html#lean-intro",
    "lecture/extras": "code/index.html#extras",
    "papers": "papers/index.html",
    "prerequisites": "instructors.html#prereq",
    "prerequisites/beginner": "stages/prerequisite.html",
    "prerequisites/graduate": "stages/graduate.html",
    "prerequisites/prereq-lean": "code/index.html#prereq-lean",
    "prerequisites/smt": "code/index.html#smt",
    "prerequisites/tools": "instructors.html#tools",
}


def link_rewriter(src, page, prefix):
    """Map a link written in source file `src` to a URL relative to site page `page`."""
    def fix(url):
        if re.match(r"^(https?|mailto):", url):
            return url
        if url.startswith("#"):
            return "#" + prefix + url[1:]
        path, _, frag = url.partition("#")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(src), path))
        if target in MD_PAGE:
            p, pre, default = MD_PAGE[target]
            return rel(p + ("#" + pre + frag if frag else ("#" + default if default else "")), page)
        if target in DECK_PAGE:
            lid = DECK_PAGE[target]
            return rel(f"lectures/{lid}.html#" + (f"slide-{frag}" if frag.isdigit() else "slides"), page)
        if target in CODE_PAGE:
            return rel(CODE_PAGE[target], page)
        if target in DIR_PAGE:
            return rel(DIR_PAGE[target], page)
        if target.endswith(".pdf"):
            for k, P in C.PAPERS.items():
                if P["pdf"] == target:
                    return rel(f"papers/{k}.html", page)
        err(f"{src}: link {url!r} -> {target!r} does not resolve to a site page")
        return url
    return fix


def render_source(src, page, prefix="", text=None):
    h, toc = md.render(text if text is not None else read(src), id_prefix=prefix,
                       link=link_rewriter(src, page, prefix))
    for what, ctx in md.leftovers(h):
        err(f"{src}: unrendered {what}: …{ctx}…")
    return h, toc


# ====================================================================== guide pages
BEATS = ["puzzle", "predict", "build", "callback", "aha", "hold"]
BEAT_LABEL = {"puzzle": "The puzzle", "predict": "Predict first", "build": "The build-up",
              "callback": "Remember…", "hold": "Hold that thought", "note": "A word from me"}


def thread_badge(tid, page=None, long=False):
    T = C.THREAD.get(tid)
    if not T:
        err(f"unknown thread {tid!r}")
        return ""
    label = f"{T['glyph']} {T['name']}" if long else T["glyph"]
    return f'<span class="thread-badge t-{tid}" title="Thread {T["n"]}: {esc(T["name"])}">{esc(label)}</span>'


def render_guide(path, page, lecture=None, seen=None):
    """Render a guide in web/guides/ with the custom blocks and macros."""
    seen = seen if seen is not None else []
    src = f"web/guides/{path}"
    if not (ROOT / src).exists():
        err(f"missing guide {src}")
        return "", []

    def macro(body):
        head, *rest = [x.strip() for x in body.split("|")]
        kind, *args = head.split()
        if kind == "slide":
            lid = args[0] if args else lecture
            title = rest[0] if rest else ""
            url, n = slide_url(lid, title)
            label = rest[1] if len(rest) > 1 else (f"slide {n}" if lid == lecture else f"{C.LECTURES[lid]['code']}, slide {n}")
            return f'<a class="slide-link" href="{esc(rel(url, page))}" title="{esc(title)}">{esc(label)}</a>'
        if kind == "lecture":
            L = C.LECTURES[args[0]]
            label = rest[0] if rest else f"{L['code']} · {L['title']}"
            return f'<a class="lec-link s-{L["stage"]}" href="{esc(rel(f"lectures/{args[0]}.html", page))}">{esc(label)}</a>'
        if kind == "thread":
            return thread_badge(args[0], page, long=bool(rest))
        if kind == "paper":
            P = C.PAPERS[args[0]]
            label = rest[0] if rest else f"Paper {P['n']}, {P['short']}"
            return f'<a href="{esc(rel(f"papers/{args[0]}.html", page))}"><em>{esc(label)}</em></a>'
        if kind == "practice":
            label = rest[0] if rest else C.PRACTICE[args[0]]["title"]
            return f'<a href="{esc(rel(f"practice/{args[0]}.html", page))}">{esc(label)}</a>'
        if kind == "code":
            if args[0] not in CODE_PAGE:
                err(f"{src}: unknown code file {args[0]}")
                return esc(args[0])
            label = rest[0] if rest else posixpath.basename(args[0])
            return f'<a href="{esc(rel(CODE_PAGE[args[0]], page))}"><code>{esc(label)}</code></a>'
        if kind == "page":
            return f'<a href="{esc(rel(args[0], page))}">{esc(rest[0] if rest else args[0])}</a>'
        err(f"{src}: unknown macro {{{{{body}}}}}")
        return esc(body)

    def block(name, arg, lines, r):
        seen.append(name)
        if name == "predict" or name == "check":
            if "???" not in [l.strip() for l in lines]:
                err(f"{src}: :::{name} needs a ??? line between question and answer")
                q, a = lines, []
            else:
                k = [l.strip() for l in lines].index("???")
                q, a = lines[:k], lines[k + 1:]
            qh, ah = "\n".join(r.blocks(q)), "\n".join(r.blocks(a))
            if name == "predict":
                return (f'<section class="beat beat-predict"><div class="beat-label">Predict first</div>'
                        f'<div class="predict-q">{qh}</div>'
                        f'<label class="guess"><span>Commit to a guess (only you can see it):</span>'
                        f'<textarea rows="2" data-guess="{esc(page)}:{len(seen)}" placeholder="Type your guess…"></textarea></label>'
                        f'<details class="reveal"><summary>Reveal</summary><div class="reveal-body">{ah}</div></details></section>')
            badge = thread_badge(arg) if arg else ""
            if arg:
                seen.append(f"check:{arg}")
            return (f'<section class="check t-{esc(arg)}"><div class="check-q">{badge}{qh}</div>'
                    f'<details class="reveal"><summary>Show a model answer</summary><div class="reveal-body">{ah}</div></details></section>')
        inner = "\n".join(r.blocks(lines))
        if name == "aha":
            badge = thread_badge(arg, long=True) if arg else ""
            return (f'<section class="aha" role="note" aria-label="Aha moment"><div class="aha-star" aria-hidden="true">★</div>'
                    f'<div class="aha-main"><div class="aha-label">Aha {badge}</div><div class="aha-body">{inner}</div></div></section>')
        if name == "hold" and lecture:
            k = C.PATH.index(lecture)
            if k + 1 < len(C.PATH):
                nxt = C.PATH[k + 1]
                inner += (f'<p class="hold-next"><a href="{esc(rel(f"lectures/{nxt}.html", page))}">'
                          f'Picked up in {C.LECTURES[nxt]["code"]} · {esc(C.LECTURES[nxt]["title"])} →</a></p>')
            else:
                inner += f'<p class="hold-next"><a href="{esc(rel("papers/index.html", page))}">Picked up in the papers →</a></p>'
        if name in BEAT_LABEL:
            return (f'<section class="beat beat-{name}"><div class="beat-label">{BEAT_LABEL[name]}</div>{inner}</section>')
        if name == "letter":
            return f'<div class="letter">{inner}</div>'
        if name == "lead":
            return f'<div class="lead">{inner}</div>'
        if name == "cols":
            return f'<div class="guide-cols">{inner}</div>'
        if name == "card":
            return f'<div class="guide-card">{("<h3>" + esc(arg) + "</h3>") if arg else ""}{inner}</div>'
        err(f"{src}: unknown block :::{name}")
        return inner

    h, toc = md.render(read(src), link=link_rewriter(src, page, ""), block=block, macro=macro)
    for what, ctx in md.leftovers(h):
        err(f"{src}: unrendered {what}: …{ctx}…")
    return h, toc


# ====================================================================== page shell
STAGE = {s["id"]: s for s in C.STAGES}
SEQ = ["index.html"]
for s in C.STAGES:
    SEQ.append(f"stages/{s['id']}.html")
    SEQ += [f"lectures/{l}.html" for l in s["lectures"]]
    SEQ.append(f"practice/{s['practice']}.html")
    SEQ.append(f"stages/{s['id']}-checkpoint.html")
SEQ += ["papers/index.html"] + [f"papers/{k}.html" for k in C.PAPERS] + ["finale.html"]
TITLES = {}                     # site path -> short title, filled as pages are defined
SEARCH = []                     # search index entries
PAGES = {}                      # site path -> html (written at the end)


def short_title(p):
    return TITLES.get(p, p)


def sidebar(page):
    def item(url, label, cls="", data=""):
        cur = ' aria-current="page"' if url == page else ""
        return f'<li><a class="{cls}" href="{esc(rel(url, page))}"{cur}{data}>{label}</a></li>'

    parts = ['<nav class="side-nav" aria-label="Course path">',
             '<div class="side-head">Your path</div><ol class="path">']
    for s in C.STAGES:
        open_ = " open" if (page.startswith("stages/" + s["id"]) or any(page == f"lectures/{l}.html" for l in s["lectures"])
                            or page == f"practice/{s['practice']}.html") else ""
        parts.append(f'<li class="path-stage s-{s["id"]}"><details{open_}><summary><span class="stage-dot">{s["n"]}</span>{esc(s["name"])}</summary><ul>')
        parts.append(item(f"stages/{s['id']}.html", "Start here", "nav-intro"))
        for l in s["lectures"]:
            L = C.LECTURES[l]
            parts.append(item(f"lectures/{l}.html",
                              f'<span class="nav-code">{L["code"]}</span> {esc(L["title"])}<span class="tick" aria-hidden="true"></span>',
                              "nav-lec", f' data-lecture="{l}"'))
        parts.append(item(f"practice/{s['practice']}.html", "Practice", "nav-practice"))
        parts.append(item(f"stages/{s['id']}-checkpoint.html", "Checkpoint", "nav-gate"))
        parts.append("</ul></details></li>")
    papers_open = " open" if page.startswith("papers/") or page == "finale.html" else ""
    parts.append(f'<li class="path-stage s-papers"><details{papers_open}><summary><span class="stage-dot">★</span>The papers</summary><ul>')
    parts.append(item("papers/index.html", "Before you read", "nav-intro"))
    for k, P in C.PAPERS.items():
        parts.append(item(f"papers/{k}.html", f'<span class="nav-code">P{P["n"]}</span> {esc(P["short"])}', "nav-lec"))
    parts.append(item("finale.html", "Finale: three papers, one idea", "nav-finale"))
    parts.append("</ul></details></li></ol>")
    parts.append('<div class="side-head">Your threads</div><ul class="meters">')
    for T in C.THREADS:
        parts.append(f'<li class="meter t-{T["id"]}" data-thread="{T["id"]}"><a href="{esc(rel("journey.html#thread-" + T["id"], page))}">'
                     f'<span class="meter-label">{T["glyph"]} {esc(T["name"])}</span>'
                     f'<span class="meter-bar"><span class="meter-fill"></span></span>'
                     f'<span class="meter-count"></span><span class="meter-aha" title="Aha reached">★</span></a></li>')
    parts.append("</ul>")
    parts.append(f'<div class="side-links"><a href="{esc(rel("journey.html", page))}">The journey map</a>'
                 f'<a href="{esc(rel("concepts.html", page))}">Concept index</a>'
                 f'<a href="{esc(rel("code/index.html", page))}">Code library</a>'
                 f'<a href="{esc(rel("instructors.html", page))}">For instructors</a></div></nav>')
    return "".join(parts)


def shell(page, title, body, *, stage=None, crumbs=(), toc=None, kind="page", description=""):
    root = rel("index.html", page)[: -len("index.html")]
    theme = ("<script>try{var t=localStorage.getItem('fp-theme');if(t)document.documentElement.dataset.theme=t}catch(e){}</script>")
    crumb_html = ""
    if crumbs:
        crumb_html = '<nav class="crumbs" aria-label="Breadcrumb">' + " <span>›</span> ".join(
            f'<a href="{esc(rel(u, page))}">{esc(l)}</a>' if u else f"<span>{esc(l)}</span>" for l, u in crumbs) + "</nav>"
    toc_html = ""
    if toc:
        toc_html = ('<aside class="toc" aria-label="On this page"><div class="toc-head">On this page</div><ol>' +
                    "".join(f'<li class="l{lv}"><a href="#{hid}">{esc(t)}</a></li>' for lv, hid, t in toc) + "</ol></aside>")
    pn = ""
    if page in SEQ:
        k = SEQ.index(page)
        prv = SEQ[k - 1] if k > 0 else None
        nxt = SEQ[k + 1] if k + 1 < len(SEQ) else None
        pn = '<nav class="prevnext" aria-label="Previous and next">'
        pn += (f'<a class="prev" href="{esc(rel(prv, page))}"><span>← Previous</span>{esc(short_title(prv))}</a>' if prv else "<span></span>")
        pn += (f'<a class="next" href="{esc(rel(nxt, page))}"><span>Next →</span>{esc(short_title(nxt))}</a>' if nxt else "<span></span>")
        pn += "</nav>"
    stage_cls = f" s-{stage}" if stage else ""
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · {esc(C.SITE_TITLE)}</title>
<meta name="description" content="{esc(description or C.SITE_TAGLINE)}">
{theme}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,500;0,8..60,600;0,8..60,700;1,8..60,500&display=swap">
<link rel="stylesheet" href="{root}assets/site.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%234f46e5'/%3E%3Ctext x='16' y='23' font-size='20' text-anchor='middle' fill='white' font-family='serif'%3E%E2%8A%A2%3C/text%3E%3C/svg%3E">
</head>
<body class="kind-{kind}{stage_cls}" data-root="{root}" data-page="{esc(page)}">
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <button class="icon-btn menu-btn" type="button" aria-label="Open the course path" aria-expanded="false">☰</button>
  <a class="brand" href="{root}index.html"><span class="logo" aria-hidden="true">⊢</span><span class="brand-text">Formal Proof <em>in the Age of AI</em></span></a>
  <nav class="top-links" aria-label="Main">
    <a href="{root}journey.html">Journey</a><a href="{root}concepts.html">Concepts</a><a href="{root}papers/index.html">Papers</a><a href="{root}code/index.html">Code</a>
  </nav>
  <button class="search-btn" type="button" aria-label="Search the course"><span aria-hidden="true">⌕</span><span class="search-label">Search</span><kbd>/</kbd></button>
  <button class="icon-btn speak-btn" type="button" aria-label="Speak aloud" aria-haspopup="menu" title="Speak aloud (or right-click the text)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/></svg></button>
  <button class="icon-btn speech-settings-btn" type="button" aria-label="Voice settings" title="Voice settings"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg></button>
  <button class="icon-btn theme-btn" type="button" aria-label="Switch light or dark theme">◐</button>
</header>
<div class="layout">
<aside class="sidebar" id="sidebar">{sidebar(page)}</aside>
<div class="scrim" hidden></div>
<main id="main" class="main">
{crumb_html}
<div class="content-wrap{' has-toc' if toc else ''}">
<article class="content" data-readable>
{body}
{pn}
</article>
{toc_html}
</div>
<footer class="site-footer"><p>{esc(C.SITE_TITLE)} · built from the course sources by <code>web/build.py</code>. Lecture material © its authors; papers © their authors (arXiv preprints).</p></footer>
</main>
</div>
<div class="search-overlay" id="search" hidden>
  <div class="search-box" role="dialog" aria-modal="true" aria-label="Search">
    <input type="search" id="search-input" placeholder="Search notes, guides, papers, code titles…" autocomplete="off">
    <ol id="search-results"></ol>
    <p class="search-hint"><kbd>↑</kbd><kbd>↓</kbd> to move · <kbd>Enter</kbd> to open · <kbd>Esc</kbd> to close</p>
  </div>
</div>
<script src="{root}assets/course.js"></script>
<script src="{root}assets/site.js" defer></script>
<script src="{root}assets/speak-lexicon.js" defer></script>
<script src="{root}assets/speak.js" defer></script>
</body>
</html>
"""
    PAGES[page] = doc
    index_page(page, title, body)


def index_page(page, title, body):
    """Add a page's sections to the search index."""
    body = re.sub(r"<(script|style|textarea|svg)[\s\S]*?</\1>", " ", body)
    parts = re.split(r'(<h[1-3] id="[^"]+">[\s\S]*?</h[1-3]>)', body)
    head, hid = title, ""
    def add(h, i, text):
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())
        if text or h:
            SEARCH.append({"p": title, "h": h, "u": page + (f"#{i}" if i else ""), "x": text[:1200]})
    buf = parts[0]
    for k in range(1, len(parts), 2):
        add(head, hid, buf)
        m = re.match(r'<h[1-3] id="([^"]+)">([\s\S]*?)</h[1-3]>', parts[k])
        hid = m.group(1)
        head = " ".join(html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).replace("#", "").split())
        buf = parts[k + 1]
    add(head, hid, buf)


# ====================================================================== components
def lecture_card(lid, page):
    L = C.LECTURES[lid]
    ideas = [s for T in C.THREADS for s in T["stations"] if s[0] == lid]
    threads = [T["id"] for T in C.THREADS if any(s[0] == lid for s in T["stations"])]
    lis = "".join(f"<li>{esc(s[2])}</li>" for s in ideas[:3])
    badges = "".join(thread_badge(t) for t in threads)
    nslides = len(DECK[lid][2])
    return (f'<a class="lec-card s-{L["stage"]}" href="{esc(rel(f"lectures/{lid}.html", page))}" data-lecture="{lid}">'
            f'<div class="lec-card-top"><span class="lec-code">{L["code"]}</span><span class="lec-meta">{L["minutes"]} min · {nslides} slides</span><span class="done-chip">Done ✓</span></div>'
            f'<h3>{esc(L["title"])}</h3><p class="lec-sub">{esc(L["subtitle"])}</p><ul class="lec-ideas">{lis}</ul>'
            f'<div class="lec-threads">{badges}</div></a>')


def station_list(T, page, only_stage=None):
    out = []
    for s in C.STAGES:
        if only_stage and s["id"] != only_stage:
            continue
        sts = [st for st in T["stations"] if C.LECTURES[st[0]]["stage"] == s["id"]]
        if not sts:
            continue
        lis = []
        for lid, title, idea in sts:
            url, n = slide_url(lid, title)
            star = ' <span class="star" title="The Aha">★</span>' if (lid == T["aha_lecture"] and norm(title) == norm(T["aha_slide"])) else ""
            lis.append(f'<li data-lecture="{lid}"><a href="{esc(rel(url, page))}"><span class="st-code">{C.LECTURES[lid]["code"]} · {n}</span>'
                       f'<span class="st-idea">{esc(idea)}{star}</span></a></li>')
        out.append(f'<div class="st-stage s-{s["id"]}"><div class="st-stage-name">{esc(s["name"])}</div><ol>{"".join(lis)}</ol></div>')
    return '<div class="stations">' + "".join(out) + "</div>"


# ====================================================================== page builders
def build_home():
    page = "index.html"
    TITLES[page] = "Home"
    letter, _ = render_guide("welcome.md", page)
    rail = []
    for s in C.STAGES:
        mins = sum(C.LECTURES[l]["minutes"] for l in s["lectures"])
        lec = "".join(f'<li data-lecture="{l}"><span class="nav-code">{C.LECTURES[l]["code"]}</span> {esc(C.LECTURES[l]["title"])}</li>' for l in s["lectures"])
        rail.append(f'<a class="rail-stage s-{s["id"]}" href="stages/{s["id"]}.html"><div class="rail-n">{s["n"]}</div>'
                    f'<div class="rail-name">{esc(s["name"])}</div><div class="rail-tag">{esc(s["tagline"])}</div>'
                    f'<ul>{lec}</ul><div class="rail-meta">{len(s["lectures"])} lectures · {mins // 60} h {mins % 60:02d} min · practice · checkpoint</div></a>')
    rail.append('<a class="rail-stage s-papers" href="papers/index.html"><div class="rail-n">★</div><div class="rail-name">The papers</div>'
                '<div class="rail-tag">Read them, then see the one idea behind all three</div><ul>' +
                "".join(f'<li><span class="nav-code">P{P["n"]}</span> {esc(P["short"])}</li>' for P in C.PAPERS.values()) +
                '<li><span class="nav-code">★</span> Finale</li></ul><div class="rail-meta">3 summaries · 3 PDFs · finale</div></a>')
    threads = "".join(
        f'<a class="thread-card t-{T["id"]}" href="journey.html#thread-{T["id"]}"><div class="thread-glyph">{T["glyph"]}</div>'
        f'<h3>{esc(T["name"])}</h3><p>{esc(T["question"])}</p><span class="thread-meta">{len(T["stations"])} stations · one Aha</span></a>'
        for T in C.THREADS)
    body = f"""
<section class="hero">
  <p class="eyebrow">A course in three stages</p>
  <h1>{esc(C.SITE_TITLE)}</h1>
  <p class="hero-sub">{esc(C.SITE_TAGLINE)}</p>
  <div class="hero-actions"><a class="btn primary" id="continue" href="stages/prerequisite.html">Start at the beginning</a><a class="btn" href="journey.html">See the whole journey</a></div>
</section>
<section class="welcome">{letter}</section>
<h2 id="the-path">The path</h2>
<div class="rail">{''.join(rail)}</div>
<h2 id="four-questions">Four questions we keep coming back to</h2>
<p class="section-lead">Every lecture moves at least one of these forward. Each one ends in an <span class="aha-inline">★ Aha</span>, and in the finale all four turn out to be the same question.</p>
<div class="thread-grid">{threads}</div>
"""
    shell(page, "Home", body, kind="home")


def build_journey():
    page = "journey.html"
    TITLES[page] = "The journey"
    intro, _ = render_guide("journey.md", page)
    # ---- SVG map: columns = lectures (grouped by stage), lanes = threads
    colw, left, top, lane = 128, 150, 70, 92
    W = left + colw * len(C.PATH) + 150
    H = top + lane * len(C.THREADS) + 30
    svg = [f'<svg class="journey-map" viewBox="0 0 {W} {H}" role="img" aria-labelledby="jm-title"><title id="jm-title">The knowledge journey: four threads across three stages, converging on the finale</title>']
    x0 = left
    for s in C.STAGES:
        n = len(s["lectures"])
        svg.append(f'<rect class="jm-stage s-{s["id"]}" x="{x0 + 4}" y="8" width="{colw * n - 8}" height="{H - 16}" rx="14"/>')
        svg.append(f'<text class="jm-stage-label" x="{x0 + colw * n / 2}" y="32" text-anchor="middle">{s["n"]} · {esc(s["name"])}</text>')
        for j, l in enumerate(s["lectures"]):
            cx = x0 + colw * j + colw / 2
            svg.append(f'<a href="lectures/{l}.html"><text class="jm-lec" x="{cx}" y="54" text-anchor="middle">{C.LECTURES[l]["code"]}</text></a>')
        x0 += colw * n
    fx, fy = W - 70, top + lane * (len(C.THREADS) - 1) / 2 + 20
    for ti, T in enumerate(C.THREADS):
        y = top + lane * ti + 20
        svg.append(f'<text class="jm-thread t-{T["id"]}" x="14" y="{y + 5}">{T["glyph"]} {esc(T["short"])}</text>')
        pts = []
        for lid in C.PATH:
            sts = [st for st in T["stations"] if st[0] == lid]
            cx = left + colw * C.PATH.index(lid) + colw / 2
            k = len(sts)
            step = min(16, (colw - 24) / max(k, 1))
            for j, st in enumerate(sts):
                pts.append((cx + (j - (k - 1) / 2) * step, y, st))
        d = f"M {left - 10} {y} " + " ".join(f"L {px:.1f} {py}" for px, py, _ in pts) + f" C {fx - 60} {y}, {fx - 60} {fy}, {fx - 18} {fy}"
        svg.append(f'<path class="jm-lane t-{T["id"]}" d="{d}"/>')
        for px, py, (lid, title, idea) in pts:
            url, n = slide_url(lid, title)
            is_aha = lid == T["aha_lecture"] and norm(title) == norm(T["aha_slide"])
            tip = esc(f"{C.LECTURES[lid]['code']}, slide {n}: {idea}")
            if is_aha:
                svg.append(f'<a href="{url}" class="jm-station aha" data-lecture="{lid}"><title>★ Aha · {tip}</title>'
                           f'<path class="jm-star t-{T["id"]}" d="{star_path(px, py, 11)}"/></a>')
            else:
                svg.append(f'<a href="{url}" class="jm-station" data-lecture="{lid}"><title>{tip}</title>'
                           f'<circle class="jm-dot t-{T["id"]}" cx="{px:.1f}" cy="{py}" r="5.5"/></a>')
    svg.append(f'<a href="finale.html"><circle class="jm-finale" cx="{fx}" cy="{fy}" r="22"/><text class="jm-finale-label" x="{fx}" y="{fy + 5}" text-anchor="middle">★</text>'
               f'<text class="jm-finale-cap" x="{fx}" y="{fy + 42}" text-anchor="middle">Finale</text></a>')
    svg.append("</svg>")
    lists = []
    for T in C.THREADS:
        paper = f' Lands in {"<a href=papers/" + T["paper"] + ".html>Paper " + str(C.PAPERS[T["paper"]]["n"]) + "</a>" if T["paper"] else "all three papers"}.'
        url, n = slide_url(T["aha_lecture"], T["aha_slide"])
        lists.append(f'<section class="thread-section t-{T["id"]}" id="thread-{T["id"]}"><h2 id="h-thread-{T["id"]}">{T["glyph"]} {esc(T["name"])}</h2>'
                     f'<p class="thread-q">{esc(T["question"])}{paper}</p>{station_list(T, page)}'
                     f'<div class="aha mini"><div class="aha-star" aria-hidden="true">★</div><div class="aha-main"><div class="aha-label">The Aha, at '
                     f'<a href="{url}">{C.LECTURES[T["aha_lecture"]]["code"]}, slide {n}</a></div><div class="aha-body"><p>{esc(T["aha"])}</p></div></div></div></section>')
    legend = ('<div class="jm-legend"><span><svg width="14" height="14"><circle cx="7" cy="7" r="5" class="jm-dot t-formula"/></svg> a station (click to open the slide)</span>'
              '<span><svg width="16" height="16"><path class="jm-star t-formula" d="' + star_path(8, 8, 7) + '"/></svg> the Aha</span>'
              '<span><svg width="14" height="14"><circle cx="7" cy="7" r="5" class="jm-dot visited"/></svg> filled in once you mark the lecture done</span></div>')
    body = (f'<header class="page-head"><p class="eyebrow">The knowledge arc</p><h1>The journey</h1></header>{intro}'
            f'<div class="map-scroll">{"".join(svg)}</div>{legend}{"".join(lists)}')
    shell(page, "The journey", body, kind="journey")


def star_path(cx, cy, r):
    import math
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + " Z"


def build_concepts():
    page = "concepts.html"
    TITLES[page] = "Concept index"
    stage_word = {"prerequisite": "Met", "undergraduate": "Formalised", "graduate": "Mastered"}
    cards = []
    for term, gloss, tid, steps in C.CONCEPTS:
        chain = []
        for lid, title in steps:
            url, n = slide_url(lid, title)
            L = C.LECTURES[lid]
            chain.append(f'<li class="s-{L["stage"]}"><a href="{esc(url)}"><span class="cw">{stage_word[L["stage"]]}</span>'
                         f'<span class="cl">{L["code"]} · slide {n}</span></a></li>')
        cid = md.slugify(term)
        cards.append(f'<section class="concept t-{tid}" id="{cid}"><h3 id="c-{cid}">{esc(term)} {thread_badge(tid)}</h3>'
                     f'<p>{esc(gloss)}</p><ol class="chain">{"".join(chain)}</ol></section>')
    body = ('<header class="page-head"><p class="eyebrow">The spiral index</p><h1>Concept index</h1>'
            '<p class="lead">Every big idea in this course is met three times: first in plain words, then made precise, then '
            'used at full strength. Here is where each one happens, so you can go back a level whenever something stops making sense. '
            '(That is not cheating. It is how everyone learns this material, me included.)</p></header>'
            '<div class="concept-filter" role="group" aria-label="Filter by thread"><button class="chip on" data-filter="all">All</button>' +
            "".join(f'<button class="chip t-{T["id"]}" data-filter="{T["id"]}">{T["glyph"]} {esc(T["name"])}</button>' for T in C.THREADS) +
            f'</div><div class="concept-grid">{"".join(cards)}</div>')
    shell(page, "Concept index", body, kind="concepts")


def build_stage(s):
    page = f"stages/{s['id']}.html"
    TITLES[page] = f"Stage {s['n']}: {s['name']}"
    intro, toc = render_guide(f"stage-{s['id']}.md", page)
    cards = "".join(lecture_card(l, page) for l in s["lectures"])
    P = C.PRACTICE[s["practice"]]
    practice_url = rel("practice/" + s["practice"] + ".html", page)
    gate_url = rel("stages/" + s["id"] + "-checkpoint.html", page)
    after = f"Stage {s['n'] + 1}" if s["n"] < 3 else "the papers"
    threads = []
    for T in C.THREADS:
        if any(C.LECTURES[st[0]]["stage"] == s["id"] for st in T["stations"]):
            threads.append(f'<div class="stage-thread t-{T["id"]}"><h3 id="st-{s["id"]}-{T["id"]}">{T["glyph"]} {esc(T["name"])}</h3>{station_list(T, page, s["id"])}</div>')
    body = (f'<header class="page-head stage-head s-{s["id"]}"><p class="eyebrow">Stage {s["n"]} of 3</p><h1>{esc(s["name"])}</h1>'
            f'<p class="lead">{esc(s["tagline"])}</p></header>{intro}'
            f'<h2 id="lectures">The lectures</h2><div class="lec-grid">{cards}</div>'
            f'<div class="next-cards"><a class="mini-card" href="{esc(practice_url)}"><span class="eyebrow">Practice</span><strong>{esc(P["title"])}</strong><span>Exercises with solutions you reveal one at a time</span></a>'
            f'<a class="mini-card" href="{esc(gate_url)}"><span class="eyebrow">Checkpoint</span><strong>Can you say it in one sentence?</strong><span>A self-check before {after}</span></a></div>'
            f'<h2 id="threads">Where each thread goes in this stage</h2><div class="stage-threads">{"".join(threads)}</div>')
    shell(page, f"Stage {s['n']}: {s['name']}", body, stage=s["id"],
          crumbs=[("Home", "index.html"), (f"Stage {s['n']}: {s['name']}", None)], kind="stage")


def build_checkpoint(s):
    page = f"stages/{s['id']}-checkpoint.html"
    TITLES[page] = f"Checkpoint {s['n']}"
    seen = []
    body_md, _ = render_guide(f"gate-{s['id']}.md", page, seen=seen)
    for T in C.THREADS:
        if any(C.LECTURES[st[0]]["stage"] == s["id"] for st in T["stations"]) and f"check:{T['id']}" not in seen:
            err(f"gate-{s['id']}.md: no :::check question for thread {T['id']}")
    nxt = (f"stages/{C.STAGES[s['n']]['id']}.html", f"Stage {s['n'] + 1}: {C.STAGES[s['n']]['name']}") if s["n"] < 3 else ("papers/index.html", "the papers")
    body = (f'<header class="page-head stage-head s-{s["id"]}"><p class="eyebrow">Checkpoint · end of Stage {s["n"]}</p>'
            f'<h1>Can you say it in one sentence?</h1></header>{body_md}'
            f'<div class="gate-done"><button class="btn primary" type="button" data-gate="{s["id"]}">I can say all of these: mark the stage done</button>'
            f'<a class="btn" href="{esc(rel(nxt[0], page))}">On to {esc(nxt[1])} →</a></div>')
    shell(page, f"Checkpoint {s['n']}", body, stage=s["id"],
          crumbs=[("Home", "index.html"), (f"Stage {s['n']}: {s['name']}", f"stages/{s['id']}.html"), ("Checkpoint", None)],
          kind="gate")


def notes_slide_links(h, lid):
    """Turn 'Slide 6' at the start of a bold label in the notes into a link to that slide."""
    n = len(DECK[lid][2])
    def fix(m):
        k = int(m.group(2))
        if not 1 <= k <= n:
            return m.group(0)
        return f'{m.group(1)}<a class="slide-link" href="#slide-{k}">Slide {k}</a>'
    return re.sub(r"(<strong>)Slide (\d+)\b", fix, h)


def build_lecture(lid):
    L = C.LECTURES[lid]
    s = STAGE[L["stage"]]
    page = f"lectures/{lid}.html"
    TITLES[page] = f"{L['code']} · {L['title']}"
    seen = []
    guide, _ = render_guide(f"{lid}.md", page, lecture=lid, seen=seen)
    need = [b for b in BEATS if not (b == "callback" and lid == C.PATH[0])]
    for b in need:
        if b not in seen:
            err(f"guides/{lid}.md: missing the :::{b} beat")
    notes, ntoc = render_source(L["notes"], page, "notes-")
    notes = notes_slide_links(notes, lid)
    src, deck_site, titles = DECK[lid]
    deck_url = rel(deck_site, page)
    options = "".join(f'<option value="{k}">{k}. {esc(t)}</option>' for k, t in enumerate(titles, 1))
    threads = []
    for T in C.THREADS:
        sts = [st for st in T["stations"] if st[0] == lid]
        if sts:
            threads.append(f'<a class="ribbon-item t-{T["id"]}" href="{esc(rel("journey.html#thread-" + T["id"], page))}">'
                           f'{T["glyph"]} {esc(T["name"])} <span>+{len(sts)}</span></a>')
    code_cards = []
    for p in L["code_files"]:
        if p not in CODE_PAGE:
            err(f"{lid}: code file {p} is not tracked")
            continue
        lines = read(p).count("\n") + 1
        warn = ' <span class="warn-chip">unsound on purpose</span>' if "Unsound" in p else ""
        code_cards.append(f'<a class="code-card" href="{esc(rel(CODE_PAGE[p], page))}"><span class="code-ext">{Path(p).suffix[1:]}</span>'
                          f'<strong>{esc(posixpath.basename(p))}</strong>{warn}<span class="code-path">{esc(p)}</span><span class="code-lines">{lines} lines</span></a>')
    practice = [k for k, P in C.PRACTICE.items() if lid in P["goes_with"]]
    practice_html = "".join(f'<a class="mini-card" href="{esc(rel(f"practice/{k}.html", page))}"><span class="eyebrow">Practice</span><strong>{esc(C.PRACTICE[k]["title"])}</strong><span>Exercises with reveal-as-you-go solutions</span></a>' for k in practice)
    ntoc_html = "".join(f'<li class="l{lv}"><a href="#{hid}">{esc(t)}</a></li>' for lv, hid, t in ntoc)
    body = f"""
<header class="page-head lec-head s-{s['id']}">
  <p class="eyebrow"><a href="{esc(rel(f"stages/{s['id']}.html", page))}">Stage {s['n']} · {esc(s['name'])}</a> · {L['minutes']} minutes · {len(titles)} slides</p>
  <h1><span class="lec-code big">{L['code']}</span> {esc(L['title'])}</h1>
  <p class="lead">{esc(L['subtitle'])}</p>
  <div class="ribbon"><span class="ribbon-label">This lecture moves</span>{''.join(threads)}</div>
  <button class="btn done-btn" type="button" data-done="{lid}" aria-pressed="false"><span class="when-off">Mark as done</span><span class="when-on">Done ✓</span></button>
</header>
<div class="tabs" role="tablist" aria-label="Lecture materials">
  <button role="tab" id="tab-guide" aria-controls="guide" aria-selected="true">Guide</button>
  <button role="tab" id="tab-slides" aria-controls="slides" aria-selected="false">Slides</button>
  <button role="tab" id="tab-notes" aria-controls="notes" aria-selected="false">Lecture notes</button>
  <button role="tab" id="tab-code" aria-controls="code" aria-selected="false">Code</button>
</div>
<section class="panel" id="guide" role="tabpanel" aria-labelledby="tab-guide">
<div class="guide">{guide}</div>
</section>
<section class="panel" id="slides" role="tabpanel" aria-labelledby="tab-slides" hidden>
  <div class="deck-bar">
    <label class="jump">Jump to <select data-deck-jump>{options}</select></label>
    <span class="deck-actions"><button class="btn small" type="button" data-present>Present ⛶</button>
    <a class="btn small" href="{esc(deck_url)}" target="_blank" rel="noopener" data-deck-open>Open in new tab ↗</a></span>
  </div>
  <div class="deck-frame"><iframe title="{esc(L['code'])} slides" data-src="{esc(deck_url)}" allow="fullscreen" allowfullscreen loading="lazy"></iframe></div>
  <p class="deck-hint">Click the slide once, then use <kbd>←</kbd> <kbd>→</kbd> to move, <kbd>F</kbd> for fullscreen, <kbd>T</kbd> for the theme and <kbd>P</kbd> to print or save a PDF (best from “Open in new tab”).</p>
</section>
<section class="panel" id="notes" role="tabpanel" aria-labelledby="tab-notes" hidden>
  <div class="notes-intro"><strong>These are the notes I teach from.</strong> They are written for whoever presents the lecture: timing, what to say on each slide, the questions students usually ask. Reading them is the closest thing to sitting in the room. Bold “Slide N” labels jump to that slide.</div>
  <div class="notes-layout"><div class="notes-body prose">{notes}</div><nav class="notes-toc" aria-label="Notes contents"><div class="toc-head">In these notes</div><ol>{ntoc_html}</ol></nav></div>
</section>
<section class="panel" id="code" role="tabpanel" aria-labelledby="tab-code" hidden>
  <p>Every code example on the slides is in these files, and every one compiles. To check them yourself, run <code>lake build</code> in the project folder (core Lean 4.36.0, no Mathlib needed).</p>
  <div class="code-grid">{''.join(code_cards)}</div>
  <div class="next-cards">{practice_html}</div>
</section>
"""
    shell(page, f"{L['code']} · {L['title']}", body, stage=s["id"], kind="lecture",
          crumbs=[("Home", "index.html"), (f"Stage {s['n']}: {s['name']}", f"stages/{s['id']}.html"), (L["code"], None)],
          description=L["subtitle"])


ID_RE = re.compile(r"^(?:#{3,4}\s+|\*\*)([A-Z]\d{1,2})\b")


def split_items(text):
    """Split a practice file into (preamble, [(part_heading, part_preamble, [(id, lines)])])."""
    lines = text.replace("\r\n", "\n").split("\n")
    pre, parts = [], []
    cur = None
    in_code = False
    for l in lines:
        if l.lstrip().startswith("```"):
            in_code = not in_code
        if not in_code and re.match(r"^## ", l):
            cur = [l, [], []]
            parts.append(cur)
            continue
        m = None if in_code else ID_RE.match(l)
        if cur is None:
            if m:
                cur = ["", [], []]
                parts.append(cur)
            else:
                pre.append(l)
                continue
        if m:
            cur[2].append([m.group(1), [l]])
        elif cur[2]:
            cur[2][-1][1].append(l)
        else:
            cur[1].append(l)
    return pre, parts


def part_key(heading):
    m = re.match(r"^##\s+Part\s+([A-Z])", heading)
    return m.group(1) if m else heading.strip()


def build_practice(key):
    P = C.PRACTICE[key]
    s = STAGE[P["stage"]]
    page = f"practice/{key}.html"
    TITLES[page] = f"Practice · Stage {s['n']}"
    link = link_rewriter(P["exercises"], page, "")
    slink = link_rewriter(P["solutions"], page, "")

    def r(lines, src, lk, prefix=""):
        h, _ = md.render("\n".join(lines), link=lk, id_prefix=prefix)
        for what, ctx in md.leftovers(h):
            err(f"{src}: unrendered {what}: …{ctx}…")
        return h

    epre, eparts = split_items(read(P["exercises"]))
    spre, sparts = split_items(read(P["solutions"]))
    sol_items = {i: lines for _, _, items in sparts for i, lines in items}
    sol_parts = {part_key(h): (pl, items) for h, pl, items in sparts}
    used = set()
    out = [f'<div class="prose practice-pre">{r(epre[1:], P["exercises"], link)}</div>']
    toc = []
    for heading, ppre, items in eparts:
        pk = part_key(heading)
        if heading:
            hid = "part-" + md.slugify(pk)
            toc.append((2, hid, md.plain(heading[3:])))
            out.append(f'<h2 id="{hid}">{md.Renderer().inline(heading[3:])}</h2>')
        out.append(f'<div class="prose">{r(ppre, P["exercises"], link, "pre-" + pk + "-")}</div>')
        for iid, lines in items:
            tid = C.thread_of(key, iid)
            sol = ""
            if iid in sol_items:
                used.add(iid)
                slines = sol_items[iid]
                if re.match(rf"^#{{3,4}}\s+{iid}\s*$", slines[0]):      # a bare '### A5' heading repeats the exercise
                    slines = slines[1:]
                sol = (f'<details class="reveal solution"><summary>Show solution</summary><div class="reveal-body prose">'
                       f'{r(slines, P["solutions"], slink, "sol-" + iid + "-")}</div></details>')
            out.append(f'<section class="exercise t-{tid}" id="ex-{iid}"><div class="ex-head"><span class="ex-id">{iid}</span>{thread_badge(tid)}</div>'
                       f'<div class="prose">{r(lines, P["exercises"], link, "ex-" + iid + "-")}</div>{sol}</section>')
        if pk in sol_parts:
            pl, sitems = sol_parts[pk]
            rest = [ln for ln in pl if ln.strip()]
            extra = [it for it in sitems if it[0] not in used]
            if rest or extra:
                body_lines = pl + [ln for _, lines in extra for ln in lines]
                for it in extra:
                    used.add(it[0])
                out.append(f'<details class="reveal solution part-solution"><summary>Show the solutions for {esc(md.plain(heading[3:]) or "this part")}</summary>'
                           f'<div class="reveal-body prose">{r(body_lines, P["solutions"], slink, "solpart-" + pk + "-")}</div></details>')
            used.add("part:" + pk)
    for pk, (pl, sitems) in sol_parts.items():
        if "part:" + pk not in used and any(l.strip() for l in pl):
            err(f"{P['solutions']}: solutions for part {pk!r} have no matching exercise part")
    for i in sol_items:
        if i not in used:
            err(f"{P['solutions']}: solution {i} has no matching exercise")
    lean = "".join(f'<a class="code-card" href="{esc(rel(CODE_PAGE[p], page))}"><span class="code-ext">lean</span><strong>{esc(posixpath.basename(p))}</strong><span class="code-path">{esc(p)}</span></a>' for p in P["lean"])
    goes = " ".join(f'<a class="lec-link s-{C.LECTURES[l]["stage"]}" href="{esc(rel(f"lectures/{l}.html", page))}">{C.LECTURES[l]["code"]}</a>' for l in P["goes_with"])
    intro, _ = render_guide(f"practice-{key}.md", page)
    body = (f'<header class="page-head s-{s["id"]}"><p class="eyebrow">Stage {s["n"]} · Practice · goes with {goes}</p><h1>{esc(P["title"])}</h1></header>'
            f'{intro}<div class="code-grid">{lean}</div>{"".join(out)}')
    shell(page, P["title"], body, stage=s["id"], toc=toc, kind="practice",
          crumbs=[("Home", "index.html"), (f"Stage {s['n']}: {s['name']}", f"stages/{s['id']}.html"), ("Practice", None)])


def summaries():
    text = read("papers/SUMMARIES.md")
    secs = re.split(r"(?m)^(## .*)$", text)
    out = {"intro": secs[0]}
    for k in range(1, len(secs), 2):
        h = secs[k]
        m = re.match(r"## (\d)\. (.*)", h)
        out[f"p{m.group(1)}" if m else "synthesis"] = (h, secs[k + 1])
    return out


def paper_meta():
    rows = {}
    for l in read("papers/README.md").split("\n"):
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if len(cells) >= 5 and re.match(r"\d", cells[0]):
            rows[cells[0]] = dict(title=cells[1], authors=cells[2])
    return rows


def build_papers():
    S = summaries()
    meta = paper_meta()
    page = "papers/index.html"
    TITLES[page] = "Before you read the papers"
    intro, _ = render_guide("papers-intro.md", page)
    cards = []
    for k, P in C.PAPERS.items():
        M = meta[str(P["n"])]
        T = C.THREAD[P["thread"]]
        cards.append(f'<a class="paper-card t-{P["thread"]}" href="{k}.html"><span class="eyebrow">Paper {P["n"]} · arXiv {P["arxiv"]}</span>'
                     f'<h3>{esc(M["title"])}</h3><p class="authors">{esc(M["authors"])}</p>'
                     f'<p class="oracle"><span class="oracle-tag o-{P["oracle"]}">{esc(P["regime"])}</span> {esc(P["oracle_line"])}</p>'
                     f'<span class="thread-meta">{T["glyph"]} prepared by thread {T["n"]}, {esc(T["name"])}</span></a>')
    body = (f'<header class="page-head s-papers"><p class="eyebrow">After Stage 3</p><h1>Before you read the papers</h1></header>'
            f'{intro}<div class="paper-grid">{"".join(cards)}</div>')
    shell(page, "The papers", body, kind="papers", crumbs=[("Home", "index.html"), ("The papers", None)])
    for k, P in C.PAPERS.items():
        page = f"papers/{k}.html"
        M = meta[str(P["n"])]
        TITLES[page] = f"Paper {P['n']}: {P['short']}"
        h, sec = S[k]
        summ, toc = render_source("papers/SUMMARIES.md", page, "", text="\n".join(sec.split("\n")))
        pdf_site = f"papers/pdf/{posixpath.basename(P['pdf'])}"
        T = C.THREAD[P["thread"]]
        concepts = [c for c in C.CONCEPTS if c[2] == P["thread"]]
        chips = "".join(f'<a class="chip t-{c[2]}" href="{esc(rel("concepts.html#" + md.slugify(c[0]), page))}">{esc(c[0])}</a>' for c in concepts)
        lead = render_guide(f"paper-{k}.md", page)[0]
        body = f"""
<header class="page-head paper-head t-{P['thread']}"><p class="eyebrow">Paper {P['n']} · arXiv <a href="https://arxiv.org/abs/{P['arxiv']}" target="_blank" rel="noopener" class="ext">{P['arxiv']}</a> · v1, November 2026</p>
<h1>{esc(M['title'])}</h1><p class="authors">{esc(M['authors'])}</p>
<div class="paper-actions"><a class="btn primary" href="#read">Read the PDF</a><a class="btn" href="{esc(rel(pdf_site, page))}" download>Download PDF</a><a class="btn" href="https://arxiv.org/abs/{P['arxiv']}" target="_blank" rel="noopener">arXiv page ↗</a></div></header>
{lead}
<div class="prepared t-{P['thread']}"><h2 id="prepared">The thread that prepared you</h2><p>{T['glyph']} <strong>{esc(T['name'])}</strong>: {esc(T['question'])}</p>{station_list(T, page)}<div class="chips">{chips}</div></div>
<h2 id="summary">My summary</h2>
<div class="prose summary">{summ}</div>
<h2 id="read">The paper itself</h2>
<div class="pdf-frame"><object data="{esc(rel(pdf_site, page))}" type="application/pdf" aria-label="PDF of paper {P['n']}"><p class="pdf-fallback">Your browser can’t show the PDF here. <a href="{esc(rel(pdf_site, page))}">Open it directly</a>.</p></object></div>
"""
        shell(page, TITLES[page], body, kind="paper", toc=[(2, "prepared", "The thread that prepared you"), (2, "summary", "My summary")] +
              [t for t in toc if t[0] == 3] + [(2, "read", "The paper itself")],
              crumbs=[("Home", "index.html"), ("The papers", "papers/index.html"), (f"Paper {P['n']}", None)])
    page = "finale.html"
    TITLES[page] = "Finale: three papers, one idea"
    fin, _ = render_guide("finale.md", page)
    h, sec = S["synthesis"]
    syn, _ = render_source("papers/SUMMARIES.md", page, "syn-", text=sec)
    oracles = "".join(f'<div class="oracle-col t-{P["thread"]}"><span class="oracle-tag o-{P["oracle"]}">{esc(P["regime"])}</span>'
                      f'<h3>Paper {P["n"]}</h3><p>{esc(P["oracle_line"])}</p><a href="papers/{k}.html">Back to the paper →</a></div>' for k, P in C.PAPERS.items())
    body = (f'<header class="page-head finale-head"><p class="eyebrow">Finale</p><h1>Three papers, one idea</h1></header>{fin}'
            f'<h2 id="oracles">Three ways to make an unreliable generator safe</h2><div class="oracle-grid">{oracles}</div>'
            f'<details class="reveal synthesis"><summary>Read the full cross-paper synthesis (from my paper summaries)</summary><div class="reveal-body prose">{syn}</div></details>')
    shell(page, "Finale", body, kind="finale", crumbs=[("Home", "index.html"), ("Finale", None)])


CODE_GROUPS = [("lean-intro", "Lean 4 introduction (Stage 2, U1–U2)", "lecture/lean-intro/"),
               ("extras", "Mathlib extras (needs Mathlib)", "lecture/extras/"),
               ("prereq-lean", "Prerequisite and graduate Lean project", "prerequisites/prereq-lean/Prereq"),
               ("unsound", "Isolated on purpose: the unsound demo", "prerequisites/prereq-lean/Unsound/"),
               ("prereq-lean-build", "Build files", "prerequisites/prereq-lean/"),
               ("smt", "SMT and Z3", "prerequisites/smt/"),
               ("tools", "Verification tools (for instructors)", "prerequisites/tools/")]


def build_code():
    used_in = {}
    for lid, L in C.LECTURES.items():
        for p in L["code_files"]:
            used_in.setdefault(p, []).append(lid)
    for key, P in C.PRACTICE.items():
        for p in P["lean"]:
            used_in.setdefault(p, []).append("practice:" + key)
    placed = set()
    groups = []
    for gid, label, prefix in CODE_GROUPS:
        files = [p for p in CODE_FILES if p.startswith(prefix) and p not in placed]
        placed.update(files)
        if not files:
            continue
        cards = []
        for p in files:
            lines = read(p).count("\n") + 1
            tags = "".join(f'<span class="chip small">{C.LECTURES[u]["code"] if u in C.LECTURES else "practice"}</span>' for u in used_in.get(p, []))
            warn = ' <span class="warn-chip">unsound on purpose</span>' if "Unsound" in p else ""
            cards.append(f'<a class="code-card" href="{esc(rel(CODE_PAGE[p], "code/index.html"))}"><span class="code-ext">{Path(p).suffix[1:]}</span>'
                         f'<strong>{esc(posixpath.basename(p))}</strong>{warn}<span class="code-path">{esc(p)}</span><span class="code-lines">{lines} lines {tags}</span></a>')
        groups.append(f'<h2 id="{gid}">{esc(label)}</h2><div class="code-grid">{"".join(cards)}</div>')
    for p in CODE_FILES:
        if p not in placed:
            err(f"code file {p} is in no group")
    page = "code/index.html"
    TITLES[page] = "Code library"
    body = ('<header class="page-head"><p class="eyebrow">Everything that runs</p><h1>Code library</h1>'
            '<p class="lead">Every Lean, SMT and Python file behind the slides. Read them here, or open the project folder in VS Code and '
            'run <code>lake build</code> to have Lean check every proof itself, which is far more convincing than trusting me.</p></header>' + "".join(groups))
    shell(page, "Code library", body, kind="code", crumbs=[("Home", "index.html"), ("Code", None)])
    for p in CODE_FILES:
        page = CODE_PAGE[p]
        src = read(p)
        lang = CODE_EXT[Path(p).suffix]
        raw_site = f"code/raw/{p}"
        (OUT / raw_site).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p, OUT / raw_site)
        users = " ".join(f'<a class="lec-link s-{C.LECTURES[u]["stage"]}" href="{esc(rel(f"lectures/{u}.html", page))}">{C.LECTURES[u]["code"]}</a>' if u in C.LECTURES
                         else f'<a class="lec-link" href="{esc(rel("practice/" + u.split(":")[1] + ".html", page))}">Practice</a>' for u in used_in.get(p, []))
        warn = ""
        if "Unsound" in p:
            warn = ('<div class="danger"><strong>This file proves False, on purpose.</strong> It shows how <code>native_decide</code> plus '
                    '<code>@[implemented_by]</code> lets compiled code contradict the kernel. It lives in its own library, so '
                    '<code>import Prereq</code> stays consistent. See G2, “Why Paper 2 bans native_decide”.</div>')
        lines = src.rstrip("\n").split("\n")
        numbered = "\n".join(lines)
        body = (f'<header class="page-head code-head"><p class="eyebrow">{esc(posixpath.dirname(p))}/</p><h1><code>{esc(posixpath.basename(p))}</code></h1>'
                f'<p class="code-meta">{len(lines)} lines · {lang} {("· used in " + users) if users else ""}</p>'
                f'<div class="code-actions"><button class="btn small" type="button" data-copy>Copy</button><a class="btn small" href="{esc(rel(raw_site, page))}" download>Download</a></div></header>'
                f'{warn}<pre class="code numbered" data-lang="{lang}"><code class="language-{lang}">{html.escape(numbered, quote=False)}</code></pre>')
        TITLES[page] = posixpath.basename(p)
        shell(page, posixpath.basename(p), body, kind="codefile",
              crumbs=[("Home", "index.html"), ("Code", "code/index.html"), (posixpath.basename(p), None)])


def build_instructors():
    page = "instructors.html"
    TITLES[page] = "For instructors"
    parts, toc = [], []
    for path, prefix, label in INSTRUCTOR_DOCS:
        h, t = render_source(path, page, prefix)
        aid = prefix.rstrip("-")
        toc.append((2, aid, label))
        parts.append(f'<section class="doc" id="{aid}"><div class="doc-label">{esc(label)} · <code>{esc(path)}</code></div><div class="prose">{h}</div></section>')
    body = ('<header class="page-head"><p class="eyebrow">Behind the scenes</p><h1>For instructors</h1>'
            '<p class="lead">How the material is built, checked and handed over. Students can skip this page.</p></header>'
            '<div class="guide-card"><h3>Rebuilding this website</h3><p>The site is generated from the course sources. After editing any notes, deck, '
            'guide or <code>web/content.py</code>, run:</p><pre class="code"><code>python web/build.py</code></pre>'
            '<p>The build fails if a link, a slide title or a part of the knowledge arc is missing. Then run '
            '<code>python prerequisites/tools/check_site.py</code> to crawl the result.</p></div>' + "".join(parts))
    shell(page, "For instructors", body, kind="instructors", toc=toc, crumbs=[("Home", "index.html"), ("For instructors", None)])


# ====================================================================== checks on the arc
def check_arc():
    for T in C.THREADS:
        stages = {C.LECTURES[st[0]]["stage"] for st in T["stations"]}
        for s in C.STAGES:
            if s["id"] not in stages:
                err(f"thread {T['id']}: no station in stage {s['id']}")
        slide_no(T["aha_lecture"], T["aha_slide"])
        if not any(st[0] == T["aha_lecture"] and norm(st[1]) == norm(T["aha_slide"]) for st in T["stations"]):
            err(f"thread {T['id']}: the Aha slide is not one of its stations")
        order = [C.PATH.index(st[0]) for st in T["stations"]]
        if order != sorted(order):
            err(f"thread {T['id']}: stations are not in course order")
        for lid, title, _ in T["stations"]:
            slide_no(lid, title)
    for term, _, _, steps in C.CONCEPTS:
        for lid, title in steps:
            slide_no(lid, title)


# ====================================================================== main
def main():
    if OUT.exists():
        if OUT.resolve().parent != ROOT.resolve():
            sys.exit(f"refusing to delete {OUT}")
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (WEB / "assets").iterdir():
        shutil.copyfile(f, OUT / "assets" / f.name)
    for key, src in C.SERIES.items():
        shutil.copytree(ROOT / src, OUT / "slides" / key)
        for f in (ROOT / src).iterdir():
            a = hashlib.sha256(f.read_bytes()).hexdigest()
            b = hashlib.sha256((OUT / "slides" / key / f.name).read_bytes()).hexdigest()
            if a != b:
                err(f"deck copy differs: {f}")
    (OUT / "papers" / "pdf").mkdir(parents=True)
    for P in C.PAPERS.values():
        shutil.copyfile(ROOT / P["pdf"], OUT / "papers" / "pdf" / posixpath.basename(P["pdf"]))

    check_arc()
    # titles first, so prev/next labels are known on every page
    TITLES.update({"index.html": "Home", "papers/index.html": "Before you read the papers", "finale.html": "Finale: three papers, one idea"})
    for s in C.STAGES:
        TITLES[f"stages/{s['id']}.html"] = f"Stage {s['n']}: {s['name']}"
        TITLES[f"stages/{s['id']}-checkpoint.html"] = f"Checkpoint {s['n']}"
        TITLES[f"practice/{s['practice']}.html"] = f"Practice · Stage {s['n']}"
    for lid, L in C.LECTURES.items():
        TITLES[f"lectures/{lid}.html"] = f"{L['code']} · {L['title']}"
    for k, P in C.PAPERS.items():
        TITLES[f"papers/{k}.html"] = f"Paper {P['n']}: {P['short']}"

    build_home()
    build_journey()
    build_concepts()
    for s in C.STAGES:
        build_stage(s)
        build_checkpoint(s)
    for lid in C.LECTURES:
        build_lecture(lid)
    for key in C.PRACTICE:
        build_practice(key)
    build_papers()
    build_code()
    build_instructors()

    course = {
        "path": C.PATH,
        "lectures": {lid: {"code": L["code"], "title": L["title"], "stage": L["stage"]} for lid, L in C.LECTURES.items()},
        "stages": [{"id": s["id"], "lectures": s["lectures"]} for s in C.STAGES],
        "threads": [{"id": T["id"], "stations": [st[0] for st in T["stations"]], "aha": T["aha_lecture"]} for T in C.THREADS],
    }
    (OUT / "assets" / "course.js").write_text("window.COURSE = " + json.dumps(course, ensure_ascii=False) + ";\n", encoding="utf-8")
    (OUT / "assets" / "search-index.js").write_text("window.SEARCH_INDEX = " + json.dumps(SEARCH, ensure_ascii=False) + ";\n", encoding="utf-8")

    if ERRORS:
        print(f"BUILD FAILED: {len(ERRORS)} problem(s)")
        for e in ERRORS:
            print("  -", e)
        sys.exit(1)
    for p, doc in PAGES.items():
        (OUT / p).parent.mkdir(parents=True, exist_ok=True)
        (OUT / p).write_text(doc, encoding="utf-8")
    print(f"OK: {len(PAGES)} pages, {len(SEARCH)} search entries, {len(CODE_FILES)} code files, "
          f"{sum(len(T['stations']) for T in C.THREADS)} thread stations -> {OUT}")


if __name__ == "__main__":
    main()
