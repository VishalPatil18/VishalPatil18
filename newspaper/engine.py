"""Turns HTML cells into self-contained SVG files that a GitHub README can show.

A README cannot have clickable areas inside one SVG, so the page is cut into rows
and cells. Every cell is its own SVG, and linked cells are wrapped in <a>."""
import base64, functools, html, json, math, pathlib, re, subprocess, tempfile, urllib.parse, urllib.request
from xml.dom import minidom

ASSETS = pathlib.Path(__file__).parent / "assets"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"  # only used to measure heights
UA = "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36"
SVGNS = 'xmlns="http://www.w3.org/2000/svg"'
WIDTH, MARGIN = 900, 32  # page width and outer margin

INK, PAPER = "#171614", "#f4f7fb"
FONTS = {"h": "EB Garamond:wght@500", "b": "EB Garamond", "i": "EB Garamond:ital@1",
         "s": "EB Garamond:wght@700"}

CSS = f"""
.cell{{display:flex;flex-direction:column;overflow:hidden;text-rendering:optimizeLegibility;background:{PAPER};color:{INK};font:16px/1.5 'b',Georgia,serif}}
.cell *{{box-sizing:border-box;margin:0;padding:0}}
.cell h1,.cell h2,.cell h3,.cell h4{{font-weight:400}}
.j{{text-align:justify;hyphens:auto;-webkit-hyphens:auto}}.c{{text-align:center}}
.kick{{font:12px 'b';letter-spacing:.24em;text-transform:uppercase}}
h3{{font:26px/1.15 'h';text-transform:uppercase}}
.sec{{font:15px 's';letter-spacing:.34em;text-transform:uppercase;text-align:center;border-top:4px double;border-bottom:1px solid;padding:7px}}
.frame{{border:1px solid;background:#fff;overflow:hidden}}
.frame img{{display:block;width:100%;height:100%;object-fit:cover}}
.tag{{border:1px solid;font:13px 's';padding:1px 8px;white-space:nowrap}}
.btn{{display:flex;flex-direction:column;justify-content:center;align-items:center;border:1px solid {INK};height:64px}}
.btn small{{font:11px 'b';letter-spacing:.2em;text-transform:uppercase}}
.btn b{{font:19px 's';font-weight:400;display:flex;gap:8px;align-items:center;white-space:nowrap}}
.solid{{background:{INK};color:{PAPER}}}
@keyframes typed{{from{{color:transparent}}}}
@keyframes tick{{to{{transform:translateX(-50%)}}}}
.tick{{display:flex;width:max-content;animation:tick 40s linear infinite}}
@keyframes ink{{0%{{opacity:.12}}6%,94%{{opacity:1}}100%{{opacity:.12}}}}
.mark{{animation:ink 10s both infinite}}
@keyframes draw{{0%{{stroke-dashoffset:600}}20%,100%{{stroke-dashoffset:0}}}}
.draw{{animation:draw 8s infinite}}
@keyframes ping{{0%{{transform:scale(1);opacity:1}}100%{{transform:scale(2.2);opacity:0}}}}
.ping{{transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}}
@keyframes rise{{0%{{transform:scaleY(0)}}4%{{transform:scaleY(0)}}28%,94%{{transform:scaleY(1)}}100%{{transform:scaleY(0)}}}}
.rise{{animation:rise 12s cubic-bezier(.3,.7,.2,1) both infinite}}
@keyframes late{{0%,24%{{opacity:0}}32%,92%{{opacity:1}}100%{{opacity:0}}}}
.late{{animation:late 12s both infinite}}
@keyframes across{{0%{{transform:scaleX(.02)}}12%,94%{{transform:scaleX(1)}}100%{{transform:scaleX(.02)}}}}
.draw-x{{transform-box:fill-box;transform-origin:left;animation:across 10s cubic-bezier(.2,.7,.2,1) both infinite}}
@keyframes sweep{{from{{stroke-dasharray:0 200}}}}
.sweep{{animation:sweep 5s ease-out both infinite alternate}}
@keyframes flow{{to{{stroke-dashoffset:-22}}}}
.flow{{animation:flow 1.4s linear infinite}}
@media (prefers-reduced-motion:reduce){{.cell *{{animation:none!important}}}}
"""

# ---------------------------------------------------------------- assets from disk and web
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read()

def pic(name, style):
    data = base64.b64encode((ASSETS / f"{name}.webp").read_bytes()).decode()
    return f'<img src="data:image/webp;base64,{data}" alt="" style="{style}"/>'

@functools.cache
def icon(ref, size=None):
    """ref is "si:<simple icon slug>" or "mdi:<material design icon name>"."""
    kind, name = ref.split(":")
    base, default = {"si": ("simple-icons@13/icons", 14), "mdi": ("@mdi/svg@7.4.47/svg", 15)}[kind]
    d = re.search(r'<path d="([^"]+)"', get(f"https://cdn.jsdelivr.net/npm/{base}/{name}.svg").decode()).group(1)
    size = size or default
    return f'<svg {SVGNS} viewBox="0 0 24 24" width="{size}" height="{size}" fill="currentColor"><path d="{d}"/></svg>'

@functools.cache
def _font_face(alias, spec, chars):
    family, _, axis = spec.partition(":")
    query = family.replace(" ", "+") + (":" + axis if axis else "")
    sheet = get(f"https://fonts.googleapis.com/css2?family={query}&text={urllib.parse.quote(chars)}").decode()
    data = base64.b64encode(get(re.search(r"url\((https:[^)]+)\)", sheet).group(1))).decode()
    return f"@font-face{{font-family:'{alias}';src:url(data:font/woff2;base64,{data}) format('woff2')}}"

def _masthead_face():
    """Old London (Dieter Steffmann), the blackletter used for the paper's name."""
    data = base64.b64encode((ASSETS / "OldLondon.ttf").read_bytes()).decode()
    return f"@font-face{{font-family:'m';src:url(data:font/ttf;base64,{data}) format('truetype')}}"

def _fonts(markup):
    """Embed only the characters this markup uses, which keeps each file small."""
    plain = html.unescape(re.sub(r"<style.*?</style>|<[^>]+>", " ", markup, flags=re.S))
    chars = "".join(sorted(set(plain + plain.upper()) - {"\n"}))
    masthead = _masthead_face() if "'m'" in markup else ""
    return masthead + "".join(_font_face(alias, spec, chars) for alias, spec in FONTS.items())

# "opens a link" mark, set after the text of anything clickable
LINK = (f'<svg {SVGNS} viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round" style="display:inline-block;vertical-align:-2px;margin-left:6px">'
        '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg>')

# ---------------------------------------------------------------- layout
def cell(body, href="", alt="", w=WIDTH, name=None):
    """One image of the page. Give it a name to get a stable file name."""
    return {"w": w, "html": body, "href": href, "alt": alt, "name": name}

def pad(body, i=0, n=1, gap=14, v="14px"):
    """Page margin on the outer edges of a row, a gutter between cells."""
    left, right = (MARGIN if i == 0 else gap), (MARGIN if i == n - 1 else gap)
    return f'<div style="padding:{v} {right}px {v} {left}px;flex:1;display:flex;flex-direction:column">{body}</div>'

# ---------------------------------------------------------------- output
def measure(cells):
    """Natural height of every cell, from one headless Chrome pass."""
    body = "".join(f'<div class="cell" style="width:{c["w"]}px">{c["html"]}</div>' for c in cells)
    doc = (f'<!doctype html><meta charset="utf-8"><title>-</title><style>{_fonts(body)}{CSS}</style><body style="margin:0" lang="en">{body}'
           '<script>document.body.offsetHeight;document.fonts.ready.then(()=>document.title="H="+JSON.stringify([...document.querySelectorAll("body>.cell")].map(e=>e.getBoundingClientRect().height)))</script>')
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "m.html"
        f.write_text(doc)
        dom = subprocess.run([CHROME, "--headless", "--disable-gpu", "--virtual-time-budget=8000", "--dump-dom", f.as_uri()],
                             capture_output=True, text=True, timeout=120).stdout
    return json.loads(re.search(r"<title>H=(.*?)</title>", dom).group(1))

def svg(c, h):
    w = c["w"]
    body = (f'<div xmlns="http://www.w3.org/1999/xhtml" lang="en"><style>{_fonts(c["html"])}{CSS}</style>'
            f'<div class="cell" style="width:{w}px;height:{h}px">{c["html"]}</div></div>')
    out = (f'<svg {SVGNS} viewBox="0 0 {w:g} {h}" width="{w:g}" height="{h}" role="img"><title>{html.escape(html.unescape(c["alt"]))}</title>'
           f'<foreignObject width="{w:g}" height="{h}">{body}</foreignObject></svg>')
    minidom.parseString(out)  # GitHub shows a broken image for invalid XML
    return out

def tag(c, src):
    width = math.floor(c["w"] / WIDTH * 100000) / 1000
    img = f'<img src="{src}" width="{width:g}%" align="top" alt="{html.escape(html.unescape(c["alt"]))}" />'
    # <picture> stops GitHub from turning an unlinked image into a link to the file
    return f'<a href="{c["href"]}">{img}</a>' if c["href"] else f"<picture>{img}</picture>"
