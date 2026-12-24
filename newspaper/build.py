#!/usr/bin/env python3
"""Builds README.md and newspaper/img/ from content.py.

    python3 newspaper/build.py          rebuild everything (needs network and Google Chrome)
    python3 newspaper/build.py --live   only refresh profile views and contributions (used by CI)
"""
import math, pathlib, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
import content as C
from engine import PAPER, WIDTH, cell, get, icon, measure, pad, pic, svg, tag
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

def section(title):
    return full(f'<p class="sec">{title}</p>', alt=title)

def subhead(title):
    return f'<h3 style="border-top:1px solid;border-bottom:1px solid;padding:8px 0;margin-bottom:4px">{title}</h3>'

def chips(items):
    return '<div class="chips">' + "".join(f'<span class="chip">{icon(i)}{t}</span>' for i, t in items) + "</div>"

def button(i, kicker, label, href, alt, solid=False, name=None):
    body = f'<div class="btn {"solid" if solid else ""}"><small>{kicker}</small><b>{label}</b></div>'
    return cell(pad(body, i, 4, gap=5, v="10px"), href, alt, w=WIDTH / 4, name=name)

def stat(i, n, value, label, note, href, alt, name=None):
    edge = f"border-left:1px solid {PAPER};" if i else ""
    bridge = f"margin:0 {0 if i == n - 1 else -14}px 0 {0 if i == 0 else -14}px;"  # close the gutters into one black band
    body = (f'<div class="num" style="{edge}{bridge}"><div class="n">{value}</div><p class="kick">{label}</p>'
            f'<p style="font:italic 15px/1.3 \'i\';padding-top:3px">{note}</p></div>')
    return cell(pad(body, i, n, v="0px"), href, alt, w=WIDTH / n, name=name)

# ---------------------------------------------------------------- live numbers
def live_cells():
    """The three cells that CI redraws, keyed by file name."""
    views = re.findall(r">([\d,]+)<", get(VIEWS_URL).decode())[-1]
    views = f"{int(views.replace(',', '')):,}"
    page = get(f"https://github.com/users/{C.GITHUB_USER}/contributions").decode()
    contrib = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page).group(1)
    cells = [
        button(3, "Profile views", f"{views} ↗", GITHUB, f"Profile views: {views}", name="live-views-button"),
        stat(0, 4, views, "Profile views", "Readers of this page", GITHUB, f"{views} profile views", "live-views"),
        stat(1, 4, contrib, "Contributions", "On GitHub in the last year", GITHUB,
             f"{contrib} GitHub contributions in the last year", "live-contributions"),
    ]
    return {c["name"]: c for c in cells}

# ---------------------------------------------------------------- sections, top to bottom
def header(live):
    left, middle, right = C.DATELINE
    ticker = "".join(f'<p class="rot c" style="animation-delay:{i * 4 - 12}s;font:italic 19px/27px \'i\'">{t}</p>' for i, t in enumerate(C.TICKER))
    masthead = full(f"""
<div class="kick" style="display:flex;justify-content:space-between;border-top:1px solid;border-bottom:1px solid;padding:7px 0"><span>{left}</span><span>❦ &#160;{middle}&#160; ❦</span><span>{right}</span></div>
<h1 class="c" style="font:96px/1.25 'm'">{C.PAPER_NAME}</h1>
<div style="border-top:4px double;border-bottom:1px solid;padding:5px 0"><div style="position:relative;height:27px">{ticker}</div></div>""",
                    C.PORTFOLIO, f"{C.PAPER_NAME}. {middle}.", v="18px")

    roles = "".join(f'<div class="solid" style="display:flex;align-items:center;gap:9px;padding:9px 12px;font:17px \'s\';letter-spacing:.08em;text-transform:uppercase;white-space:nowrap">{icon("mdi:" + i, 20)}{t}</div>'
                    for i, t in C.ROLES)
    intro = full(f"""
<div style="display:flex;gap:24px">
 <div style="flex:1;height:406px;display:flex;flex-direction:column;justify-content:space-between">
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">{roles}</div>
  <h2 style="font:104px/.95 'h';text-transform:uppercase">{"<br/>".join(C.NAME)}</h2>
  <p style="font:italic 24px/1.3 'i';border-bottom:1px solid;padding-bottom:10px">“{C.TAGLINE}”</p>
 </div>
 <div style="width:420px;flex:none">{portrait()}</div>
</div>""", alt=f"{FULL_NAME}. {' | '.join(t for _, t in C.ROLES)}. {C.TAGLINE} A drawing of Vishal.", v="4px")

    buttons = [
        button(0, "Résumé", "Check my CV ↗", C.CV, "Check my CV", solid=True),
        button(1, "Website", "Vishal’s Portfolio ↗", C.PORTFOLIO, "Vishal's portfolio"),
        button(2, "Open to work", f"Full-time, {C.AVAILABLE_FROM}", C.MAIL, f"Open to work: full-time starting {C.AVAILABLE_FROM}"),
        live["live-views-button"],
    ]
    return [masthead, intro, buttons]

def news():
    def story(i, item, style, visual):
        body = (f'<div style="flex:1;display:flex;flex-direction:column;{style}"><p class="kick">{item["kicker"]}</p>'
                f'<h3 style="font-size:31px;margin:5px 0 10px">{item["title"]}</h3>{visual}'
                f'<p class="j" style="font-size:17px;margin-top:8px">{item["text"]}</p><p style="font:italic 15px \'i\'">{item["footer"]}</p></div>')
        return cell(pad(body, i, 2, gap=16 if i == 0 else 0), item["url"], item["alt"], w=WIDTH / 2)

    photo = f'<div class="frame" style="height:270px">{pic(C.CNBC["image"], "object-position:top")}</div>'
    badges = "".join(pic(n, "width:126px;height:126px") for n in C.CERTIFICATION["badges"])
    badges = f'<div class="frame" style="height:270px;display:flex;flex-wrap:wrap;justify-content:center;align-content:center;gap:4px 22px">{badges}</div>'
    awards = [cell(pad(f'<div class="c" style="border:1px solid;padding:12px 14px;flex:1"><p class="kick" style="letter-spacing:.14em">{k}</p><h3 style="font-size:19px;margin:8px 0">{n}</h3><p style="font-size:15px;line-height:1.4">{d}</p></div>', i, 3, gap=6, v="8px"),
                   alt=f"{n}. {d}", w=WIDTH / 3) for i, (k, n, d) in enumerate(C.AWARDS)]
    return [section("In the news"),
            [story(0, C.CNBC, "padding-right:4px", photo), story(1, C.CERTIFICATION, "border-left:1px solid;padding-left:18px", badges)],
            awards]

def projects():
    cards = []
    for i, (name, key, url, tags) in enumerate(C.PROJECTS):
        side = "border-left:1px solid;padding-left:16px" if i % 2 else "padding-right:2px"
        labels = "".join(f'<span class="tag">{t}</span>' for t in tags)
        body = (f'<div style="flex:1;{side}"><div style="display:flex;align-items:center;gap:8px;margin-bottom:10px">'
                f'{pic(key + "-logo", "width:34px;height:34px;object-fit:contain")}<h3>{name}</h3><div style="display:flex;gap:4px;margin-left:auto">{labels}</div></div>'
                f'<div class="frame" style="height:222px">{pic(key + "-card", "")}</div></div>')
        cards.append(cell(pad(body, i % 2, 2, gap=0, v="10px"), url, f"{name}: {', '.join(tags)}", w=WIDTH / 2))
    return [section("Built by the author")] + [cards[i:i + 2] for i in range(0, len(cards), 2)]

def numbers(live):
    top = [live["live-views"], live["live-contributions"]]
    top += [stat(i, 4, v, label, note, url, f"{v} {label}: {note}") for i, (v, label, note, url) in enumerate(C.STATS_TOP, 2)]
    bottom = [stat(i, 3, v, label, note, url, f"{v} {label}: {note}") for i, (v, label, note, url) in enumerate(C.STATS_BOTTOM)]
    return [section("By the numbers"), top, bottom]

def experience():
    title = full(f'<h2 class="c" style="font:42px/1.15 \'h\';text-transform:uppercase">{C.HEADLINE}</h2><p class="c" style="font:italic 19px \'i\'">{C.BYLINE}</p>',
                 C.ARTICLE_URL, C.HEADLINE, v="8px")
    subsections = "".join(f'<div style="break-inside:avoid"><h4 class="kick" style="margin:10px 0 3px">{a}</h4><p>{t}</p></div>' for a, t in C.STORY)
    article = full(f'<div class="j" style="column-count:3;column-gap:28px;column-rule:1px solid"><p class="cap">{C.LEAD}</p>{subsections}</div>',
                   alt=" ".join([C.LEAD] + [t for _, t in C.STORY]))
    employers = [cell(pad(f'<div class="c" style="flex:1;{"border-left:1px solid;" if i else ""}padding:0 8px"><div class="frame" style="height:110px;display:flex;justify-content:center;align-items:center">{pic(logo, "width:104px;height:104px;object-fit:contain")}</div><h3 style="font-size:19px;margin:8px 0 3px">{n}</h3><p style="line-height:1.4">{role}</p><p style="font:italic 15px \'i\'">{when} ↗</p></div>', i, 3, gap=0),
                      url, f"{n}: {role}", w=WIDTH / 3) for i, (logo, n, role, when, url) in enumerate(C.EMPLOYERS)]
    return [section("Experience"), title, article, employers]

def off_the_record():
    names = lambda items: ", ".join(t for _, t in items)
    halves = [cell(pad(subhead(title) + chips(items), i, 2, gap=16), alt=f"{title}: {names(items)}", w=WIDTH / 2)
              for i, (title, items) in enumerate([("Favourite tech", C.FAVOURITE_TECH), ("Interests", C.INTERESTS)])]
    return [section("Off the record"), halves, full(subhead("Tools I use") + chips(C.TOOLS), alt=f"Tools I use: {names(C.TOOLS)}")]

def footer():
    heading = full(f'<div class="c" style="border-top:4px double;padding-top:22px"><p class="kick">Open for full-time opportunities starting {C.AVAILABLE_FROM}</p>'
                   '<h2 style="font:46px/1.3 \'h\';text-transform:uppercase">Get in touch</h2><p style="font:italic 20px \'i\'">College Park. Open to relocate.</p></div>',
                   alt="Get in touch")
    socials = [cell(pad(f'<div class="solid" style="display:flex;justify-content:center;align-items:center;gap:10px;padding:14px;font:15px \'s\';letter-spacing:.22em;text-transform:uppercase">{icon(ref, 17 if ref.startswith("mdi:") else None)}{n}</div>', i % 3, 3, gap=7, v="7px"),
                    url, n, w=WIDTH / 3) for i, (n, ref, url) in enumerate(C.SOCIALS)]
    colophon = [cell(pad(f'<div style="display:flex;justify-content:space-between;align-items:center;border-top:1px solid;border-bottom:4px double;padding:6px 0"><span class="kick">{FULL_NAME}</span><span style="font:30px \'m\'">{C.PAPER_NAME}</span><span class="kick">{C.PORTFOLIO.split("//")[1].strip("/")} ↗</span></div>', v="22px"),
                     C.PORTFOLIO, "Vishal's portfolio")]
    return [heading] + [socials[i:i + 3] for i in range(0, len(socials), 3)] + [colophon]

# ---------------------------------------------------------------- render
def write(name, c, height):
    (IMG / f"{name}.svg").write_text(svg(c, height))

def build():
    live = live_cells()
    rows = header(live) + news() + projects() + numbers(live) + experience() + off_the_record() + footer()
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
