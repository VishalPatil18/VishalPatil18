#!/usr/bin/env python3
"""Builds README.md and newspaper/img/ from content.py.

    python3 newspaper/build.py          rebuild everything (needs network and Google Chrome)
    python3 newspaper/build.py --live   only refresh profile views and contributions (used by CI)
"""
import math, pathlib, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
import content as C
import figures
from engine import MARGIN, WIDTH, cell, get, icon, measure, pad, pic, svg, tag
from portrait import portrait

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "newspaper" / "img"
VIEWS_URL = f"https://komarev.com/ghpvc/?username={C.GITHUB_USER}"
GITHUB = f"https://github.com/{C.GITHUB_USER}"
FULL_NAME = " ".join(C.NAME)

# ---------------------------------------------------------------- pieces
def full(body, href="", alt="", v="14px"):
    """A row holding one full-width cell."""
    return [cell(pad(body, v=v), href, alt)]

def section(title, top=34):
    return [cell(pad(f'<p class="sec" style="margin-top:{top}px">{title}</p>'), alt=title)]

# ---------------------------------------------------------------- live numbers
def live_cells():
    """The cells that CI redraws, keyed by file name."""
    views = re.findall(r">([\d,]+)<", get(VIEWS_URL).decode())[-1]
    views = f"{int(views.replace(',', '')):,}"
    cells = [
        figures.contributions(),
        cell(pad(f'<div style="display:flex;align-items:center;border-top:1px solid;border-bottom:4px double;padding:6px 0">'
                 f'<span class="kick" style="flex:1">{views} profile views</span><span style="font:30px \'m\';-webkit-text-stroke:.4px">{C.PAPER_NAME}</span>'
                 f'<span class="kick" style="flex:1;text-align:right">Open to work</span></div>', v="22px"),
             alt=f"{views} profile views. {C.PAPER_NAME}. Open to work", name="live-footer"),
    ]
    return {c["name"]: c for c in cells}

# ---------------------------------------------------------------- sections, top to bottom
def header():
    run = "".join(f'<span class="kick" style="padding:0 20px;white-space:nowrap">✦ {t}</span>' for t in C.TICKER)
    masthead = full(f"""
<h1 class="c" style="font:67px/1.15 'm';-webkit-text-stroke:1px">{C.PAPER_NAME}</h1>
<div class="solid" style="overflow:hidden;padding:6px 0"><div class="tick">{run}{run}</div></div>""",
                    alt=C.PAPER_NAME, v="8px")

    # Tagline and four buttons on the left, the drawing on the right. Each button needs its own image to be
    # clickable and an image cannot span rows, so the drawing is cut into one horizontal slice per row.
    face_w, face_h, row = 252, 244, 68
    heights = [face_h - 2 * row + 8, row, row - 8]  # slices: beside the tagline, button row 1, button row 2
    right = face_w + MARGIN
    box = (WIDTH - right - MARGIN - 24 - 8) / 2

    def face(k):
        scale, h = face_w / 420, heights[k]  # the drawing is 420 wide in its own units
        cut = portrait().replace('viewBox="0 0 420 406" width="420" height="406"',
                                 f'viewBox="0 {sum(heights[:k]) / scale} 420 {h / scale}" width="{face_w}" height="{h}" style="display:block"', 1)
        top, bottom = (4 if k == 0 else 0), (4 if k == 2 else 0)
        return cell(f'<div style="padding:{top}px {MARGIN}px {bottom}px 0">{cut}</div>',
                    alt="A drawing of Vishal" if k == 0 else "", w=right)

    def button(i, kicker, label, href, alt):
        first, top = i % 2 == 0, i < 2
        left, gap, bottom = (MARGIN if first else 4), (4 if first else 24), (8 if top else 4)  # last row ends level with the drawing
        return cell(f'<div style="padding:0 {gap}px {bottom}px {left}px">'
                    f'<div class="btn{" solid" if href else ""}" style="height:60px;box-sizing:border-box"><small>{kicker}</small><b>{label}</b></div></div>',
                    href, alt, w=left + box + gap)

    # typed out once: each letter waits its turn. Only the colour changes, so ligatures and line breaks stay put.
    typed = "".join(f'<span style="animation:typed .01s {0.4 + i * 0.05:.2f}s backwards">{ch}</span>'
                    for i, ch in enumerate(f"“{C.TAGLINE}”"))
    tagline = cell(f'<div style="height:{heights[0]}px;padding:4px 24px 0 {MARGIN}px;box-sizing:border-box;display:flex;align-items:center">'
                   f'<p style="font:italic 36px/1.25 \'i\'">{typed}</p></div>',
                   alt=f"{FULL_NAME}. {C.TAGLINE}", w=WIDTH - right)
    buttons = [
        button(0, "Portfolio", C.PORTFOLIO.split("//")[1].strip("/"), C.PORTFOLIO, "Vishal's portfolio"),
        button(1, "Résumé", "Check my CV", C.CV, "Check my CV"),
        button(2, "Open to work", "Full-time", "", "Open to full-time work"),
        button(3, "Open to relocate", "College Park, MD", "", "College Park, MD. Open to relocate"),
    ]
    return [masthead, [tagline, face(0)], buttons[:2] + [face(1)], buttons[2:] + [face(2)]]

def news():
    def story(i, item, style, visual):
        body = (f'<div style="flex:1;display:flex;flex-direction:column;{style}"><p class="kick">{item["kicker"]}</p>'
                f'<h3 style="font-size:31px;margin:5px 0 10px">{item["title"]}</h3>{visual}'
                f'</div>')
        return cell(pad(body, i, 2, gap=16 if i == 0 else 0), item["url"], item["alt"], w=WIDTH / 2)

    # the screenshot is zoomed and shifted so only the masthead and headline show
    crop = pic(C.CNBC["image"], "position:absolute;left:-40px;top:-16px;width:546px;height:auto")
    photo = f'<div class="frame" style="height:126px;position:relative;overflow:hidden">{crop}</div>'
    # one row of hexagons, side by side and touching
    badges = "".join(pic(n, f"position:absolute;left:calc(50% + {x}px);top:3px;width:118px;height:118px")
                     for n, x in zip(C.CERTIFICATION["badges"], (-160, -59, 42)))
    badges = f'<div class="frame" style="height:126px;position:relative">{badges}</div>'
    awards = [cell(pad(f'<div class="c" style="border:1px solid;padding:12px 14px;flex:1"><p class="kick" style="letter-spacing:.14em">{k}</p><h3 style="font-size:19px;margin:8px 0">{n}</h3><p style="font-size:15px;line-height:1.4">{d}</p></div>', i, 3, gap=6, v="8px"),
                   alt=f"{n}. {d}", w=WIDTH / 3) for i, (k, n, d) in enumerate(C.AWARDS)]
    return [section("In the news"),
            [story(0, C.CNBC, "padding-right:4px", photo), story(1, C.CERTIFICATION, "padding-left:19px", badges)],
            awards]

def projects():
    cards = []
    for i, (name, key, url, chip) in enumerate(C.PROJECTS):
        body = (f'<div style="flex:1"><div style="display:flex;align-items:center;gap:8px;margin-bottom:10px">'
                f'{pic(key + "-logo", "width:34px;height:34px;object-fit:contain")}<h3>{name}</h3><span class="tag" style="margin-left:auto">{chip}</span></div>'
                f'<div class="frame" style="height:222px">{pic(key + "-card", "")}</div></div>')
        cards.append(cell(pad(body, i % 2, 2, gap=9, v="10px"), url, f"{name}: {chip}", w=WIDTH / 2))
    return [section("Work of Vishal")] + [cards[i:i + 2] for i in range(0, len(cards), 2)]

def numbers(live):
    return [section("Impact of work done by Vishal", top=0),
            [figures.experience()],
            [figures.passwords(), figures.lineage()],
            [figures.config_review(), figures.faithfulness(), figures.security()],
            [figures.daily(), figures.heron()],
            figures.peaks(),
            [live["live-contributions"]]]

def footer(live):
    each = (WIDTH - 2 * MARGIN - 8 * 4) / len(C.SOCIALS)  # five equal buttons between the page margins
    last = len(C.SOCIALS) - 1
    socials = [cell(pad(f'<div class="solid" style="display:flex;justify-content:center;align-items:center;gap:8px;padding:14px 0;font:13px \'s\';letter-spacing:.14em;text-transform:uppercase;white-space:nowrap">{icon(ref, 16 if ref.startswith("mdi:") else None)}{n}</div>', i, len(C.SOCIALS), gap=4, v="7px"),
                    url, n, w=each + 4 + (MARGIN if i in (0, last) else 4)) for i, (n, ref, url) in enumerate(C.SOCIALS)]
    return [section("My Socials"), socials, [live["live-footer"]]]

# ---------------------------------------------------------------- render
def write(name, c, height):
    (IMG / f"{name}.svg").write_text(svg(c, height))

def build():
    live = live_cells()
    rows = header() + numbers(live) + news() + projects() + footer(live)
    heights = iter(measure([c for row in rows for c in row]))
    jobs = []
    for n, row in enumerate(rows):
        h = math.ceil(max([next(heights) for _ in row]))  # cells in a row share one height
        jobs += [(c["name"] or f"{n:02}-{k}", c, h) for k, c in enumerate(row)]
    shutil.rmtree(IMG, ignore_errors=True)
    IMG.mkdir()
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda j: write(*j), jobs))
    tags = "".join(tag(c, f"newspaper/img/{name}.svg") for name, c, _ in jobs)
    # the 1px image is what makes komarev count a visit; the visible number is redrawn by CI
    counter = f'<picture><img src="{VIEWS_URL}" width="1" height="1" alt="" align="top" /></picture>'
    (ROOT / "README.md").write_text(f'<p align="center">{tags}{counter}</p>\n')
    print(len(jobs), "images,", sum(f.stat().st_size for f in IMG.iterdir()) // 1024, "KB")

def refresh_live():
    for name, c in live_cells().items():
        height = int(re.search(r'height="(\d+)"', (IMG / f"{name}.svg").read_text()).group(1))
        write(name, c, height)
        print(name, c["alt"])

if __name__ == "__main__":
    refresh_live() if "--live" in sys.argv else build()
