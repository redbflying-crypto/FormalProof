"""A small, strict Markdown renderer for the course sources (standard library only).

It covers the subset the project's .md files use:
* headings (with anchor ids);
* paragraphs;
* nested lists, tight or loose;
* tables, blockquotes and fenced code;
* horizontal rules;
* inline code, bold, italic, links, autolinks and bare URLs.

Raw HTML is escaped, never passed through.

Two extensions are used by the guide pages:
* :::name [argument] ... :::   a custom block, rendered by the caller's `block` hook;
* {{kind args}}                an inline macro, rendered by the caller's `macro` hook.

render(text, ...) returns (html, toc), where toc lists (level, id, plain_text) for h2/h3.
"""
import html as _html
import re
import unicodedata

LIST_RE = re.compile(r"^( {0,12})([*+-]|\d{1,3}[.)])( +|$)(.*)$")
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([\w+-]*)")
HEAD_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
HR_RE = re.compile(r"^\s{0,3}([-*_])(\s*\1){2,}\s*$")
TSEP_RE = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
BLOCK_RE = re.compile(r"^:::(\w[\w-]*)\s*(.*?)\s*$")
BLOCK_END = re.compile(r"^:::\s*$")


def slugify(text):
    """GitHub-style heading slug: lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"<[^>]+>", "", text)
    text = _html.unescape(text).lower().strip()
    out = []
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in " -":
            out.append("-")
        elif ch == "_" or cat[0] in "LN":
            out.append(ch)
    return re.sub(r"-{2,}", "-", "".join(out)).strip("-") or "section"


def plain(text):
    """Inline Markdown to plain text (for titles, toc entries and the search index)."""
    text = re.sub(r"`+([^`]*)`+", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\{\{[^}]*\|\s*([^}]*)\}\}", r"\1", text)
    return re.sub(r"[*_]{1,2}([^*_]+)[*_]{1,2}", r"\1", text).strip()


class Renderer:
    def __init__(self, id_prefix="", link=None, block=None, macro=None):
        self.id_prefix = id_prefix
        self.link = link or (lambda url: url)
        self.block_hook = block
        self.macro_hook = macro
        self.toc = []
        self.ids = {}

    # ------------------------------------------------------------ inline
    def inline(self, text):
        keep = []

        def stash(s):
            keep.append(s)
            return f"\x00{len(keep) - 1}\x00"

        # code spans (any number of backticks)
        text = re.sub(r"(`+)(.+?)\1", lambda m: stash("<code>" + _html.escape(m.group(2).strip(" ") if m.group(1) != "`" else m.group(2), quote=False) + "</code>"), text)
        if self.macro_hook:
            text = re.sub(r"\{\{(.+?)\}\}", lambda m: stash(self.macro_hook(m.group(1).strip())), text)
        text = re.sub(r"<(https?://[^>\s]+)>", lambda m: stash(f'<a href="{_html.escape(m.group(1))}" class="ext">{_html.escape(m.group(1))}</a>'), text)
        text = _html.escape(text, quote=False)

        def link(m):
            label, url = m.group(1), _html.unescape(m.group(2))
            href = self.link(url)
            ext = ' class="ext" target="_blank" rel="noopener"' if re.match(r"https?://", href) else ""
            return stash(f'<a href="{_html.escape(href)}"{ext}>{self.emph(label)}</a>')

        text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+&quot;[^&]*&quot;)?\)", link, text)
        text = re.sub(r"(?<![\w\"'=/])(https?://[^\s<)\]]*[^\s<)\].,;:'\"])",
                      lambda m: stash(f'<a href="{m.group(1)}" class="ext" target="_blank" rel="noopener">{m.group(1)}</a>'), text)
        text = self.emph(text)
        text = re.sub(r" {2,}\n", "<br>\n", text)
        while "\x00" in text:
            text = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)
        return text

    @staticmethod
    def emph(text):
        text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])", r"<em>\1</em>", text)
        text = re.sub(r"(?<![\w_])_(?=\S)(.+?)(?<=\S)_(?![\w_])", r"<em>\1</em>", text)
        return text

    # ------------------------------------------------------------ blocks
    def starts_block(self, line):
        return bool(HEAD_RE.match(line) or FENCE_RE.match(line) or HR_RE.match(line)
                    or re.match(r"^\s{0,3}>", line) or BLOCK_RE.match(line)
                    or (LIST_RE.match(line) and LIST_RE.match(line).group(4).strip()))

    def blocks(self, lines, tight=False):
        out, i, n = [], 0, len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            m = BLOCK_RE.match(line)
            if m:
                j = i + 1
                while j < n and not BLOCK_END.match(lines[j]):
                    j += 1
                if j == n:
                    raise ValueError(f"unclosed :::{m.group(1)} block")
                if not self.block_hook:
                    raise ValueError(f"custom block :::{m.group(1)} without a hook")
                # the hook gets the raw lines and renders them itself (see build.py)
                out.append(self.block_hook(m.group(1), m.group(2), lines[i + 1:j], self))
                i = j + 1
                continue
            m = FENCE_RE.match(line)
            if m:
                indent, fence, lang = len(m.group(1)), m.group(2), m.group(3)
                j, body = i + 1, []
                while j < n and not lines[j].strip().startswith(fence):
                    l = lines[j]
                    body.append(l[indent:] if l[:indent].strip() == "" else l.lstrip())
                    j += 1
                code = _html.escape("\n".join(body), quote=False)
                cls = f' class="language-{lang}"' if lang else ""
                out.append(f'<pre class="code"><code{cls}>{code}</code></pre>')
                i = j + 1
                continue
            m = HEAD_RE.match(line)
            if m:
                level, text = len(m.group(1)), m.group(2)
                hid = self.unique_id(slugify(plain(text)))
                if level in (2, 3):
                    self.toc.append((level, hid, plain(text)))
                out.append(f'<h{level} id="{hid}">{self.inline(text)}<a class="anchor" href="#{hid}" aria-label="Link to this section">#</a></h{level}>')
                i += 1
                continue
            if HR_RE.match(line):
                out.append("<hr>")
                i += 1
                continue
            if line.lstrip().startswith("|") and i + 1 < n and TSEP_RE.match(lines[i + 1]):
                j = i + 2
                while j < n and lines[j].lstrip().startswith("|"):
                    j += 1
                out.append(self.table(lines[i:j]))
                i = j
                continue
            if re.match(r"^\s{0,3}>", line):
                j, body = i, []
                while j < n and lines[j].strip() and (re.match(r"^\s{0,3}>", lines[j]) or not self.starts_block(lines[j])):
                    body.append(re.sub(r"^\s{0,3}> ?", "", lines[j]))
                    j += 1
                out.append("<blockquote>" + "".join(self.blocks(body)) + "</blockquote>")
                i = j
                continue
            m = LIST_RE.match(line)
            if m and m.group(4).strip():
                html_list, i = self.list_block(lines, i)
                out.append(html_list)
                continue
            j, para = i, []
            while j < n and lines[j].strip() and (j == i or not self.starts_block(lines[j])) \
                    and not (lines[j].lstrip().startswith("|") and j + 1 < n and TSEP_RE.match(lines[j + 1])):
                para.append(lines[j].strip() if not lines[j].endswith("  ") else lines[j].lstrip())
                j += 1
            text = self.inline("\n".join(para))
            out.append(text if tight else f"<p>{text}</p>")
            i = j
        return out

    def list_block(self, lines, i):
        n = len(lines)
        m = LIST_RE.match(lines[i])
        base = len(m.group(1))
        ordered = m.group(2)[0].isdigit()
        start = int(m.group(2)[:-1]) if ordered else 1
        items, loose = [], False
        while i < n:
            m = LIST_RE.match(lines[i])
            if not m or len(m.group(1)) != base or m.group(2)[0].isdigit() != ordered:
                break
            pad = len(m.group(3)) if m.group(3) else 1
            content = base + len(m.group(2)) + (pad if pad <= 4 else 1)
            body = [m.group(4)]
            i += 1
            while i < n:
                l = lines[i]
                if not l.strip():
                    k = i
                    while k < n and not lines[k].strip():
                        k += 1
                    if k < n and (len(lines[k]) - len(lines[k].lstrip())) >= content:
                        body.extend([""] * (k - i))
                        loose = True
                        i = k
                        continue
                    if k < n:
                        mk = LIST_RE.match(lines[k])
                        if mk and len(mk.group(1)) == base and mk.group(2)[0].isdigit() == ordered:
                            loose = True
                    i = k
                    break
                ind = len(l) - len(l.lstrip())
                ml = LIST_RE.match(l)
                if ind >= content:
                    body.append(l[content:])
                elif ml and ind > base:
                    body.append(l[ind:] if ind < content else l[content:])
                elif ml and ind <= base:
                    break
                elif body[-1].strip() and not self.starts_block(l):
                    body.append(l.strip())          # lazy continuation
                else:
                    break
                i += 1
            items.append(body)
        parts = []
        for body in items:
            inner = self.blocks(body, tight=not loose)
            parts.append("<li>" + "\n".join(inner) + "</li>")
        tag = "ol" if ordered else "ul"
        attr = f' start="{start}"' if ordered and start != 1 else ""
        return f"<{tag}{attr}>" + "".join(parts) + f"</{tag}>", i

    def table(self, rows):
        def cells(row):
            row = row.strip()
            if row.startswith("|"):
                row = row[1:]
            if row.endswith("|") and not row.endswith("\\|"):
                row = row[:-1]
            out, cur, tick = [], "", False
            k = 0
            while k < len(row):
                ch = row[k]
                if ch == "\\" and k + 1 < len(row) and row[k + 1] == "|":
                    cur += "|"
                    k += 2
                    continue
                if ch == "`":
                    tick = not tick
                if ch == "|" and not tick:
                    out.append(cur.strip())
                    cur = ""
                else:
                    cur += ch
                k += 1
            out.append(cur.strip())
            return out

        head = cells(rows[0])
        aligns = []
        for c in cells(rows[1]):
            aligns.append("center" if c.startswith(":") and c.endswith(":") else "right" if c.endswith(":") else "")
        def td(tag, c, k):
            a = aligns[k] if k < len(aligns) and aligns[k] else ""
            style = f' style="text-align:{a}"' if a else ""
            return f"<{tag}{style}>{self.inline(c)}</{tag}>"
        thead = "<tr>" + "".join(td("th", c, k) for k, c in enumerate(head)) + "</tr>"
        body = "".join("<tr>" + "".join(td("td", c, k) for k, c in enumerate(cells(r))) + "</tr>" for r in rows[2:])
        empty_head = all(not c for c in head)
        thead_html = "" if empty_head else f"<thead>{thead}</thead>"
        return f'<div class="table-wrap"><table>{thead_html}<tbody>{body}</tbody></table></div>'

    def unique_id(self, slug):
        slug = self.id_prefix + slug
        k = self.ids.get(slug, 0)
        self.ids[slug] = k + 1
        return slug if k == 0 else f"{slug}-{k}"


def render(text, **kw):
    r = Renderer(**kw)
    html = "\n".join(r.blocks(text.replace("\r\n", "\n").split("\n")))
    return html, r.toc


def leftovers(html):
    """Markdown syntax that survived rendering, outside code. Used by the self-test."""
    body = re.sub(r"<pre[\s\S]*?</pre>|<code>[\s\S]*?</code>", "", html)
    body = re.sub(r"<[^>]+>", " ", body)
    found = []
    for pat, what in [(r"\*\*\S", "**"), (r"\|\s*-{3,}", "table separator"), (r"\]\(", "]( link"),
                      (r"```", "code fence"), (r"^#{1,6} ", "heading"), (r"\{\{", "macro"), (r":::", "block")]:
        for m in re.finditer(pat, body, re.M):
            found.append((what, body[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")))
    return found
