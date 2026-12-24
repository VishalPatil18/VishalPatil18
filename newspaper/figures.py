"""The "By the numbers" section: one infographic per figure, drawn as inline SVG."""
import datetime, re

import content as C
from engine import INK, PAPER, SVGNS, WIDTH, cell, get, pad

MARK = 100  # one download square stands for this many
MONTHS = 8  # how far back the contributions line goes
# printing-ink accents that sit well on the paper
RED, GREEN, BLUE, OCHRE = "#a63d2f", "#2e7d4f", "#23527c", "#b07d24"

def _svg(w, h, body):
    return f'<svg {SVGNS} viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="display:block;max-width:100%">{body}</svg>'

def _box(body, i, n, w, href, alt, name=None):
    inner = f'<div style="border:1px solid {INK};flex:1;display:flex;flex-direction:column;padding:14px 16px">{body}</div>'
    return cell(pad(inner, i, n, gap=6, v="6px"), href, alt, w=w, name=name)

def _figure(value, label, note, size, colour=INK):
    return (f'<p class="kick">{label}</p><p style="font:{size}px/1.05 \'h\';color:{colour};padding:2px 0">{value}</p>'
            f'<p style="font:italic 16px/1.3 \'i\'">{note}</p>')

def _marks(shapes):
    """Pictogram marks that ink themselves in one after another."""
    return "".join(f'<g class="mark" style="animation-delay:{i * 1.4 / len(shapes):.2f}s">{s}</g>' for i, s in enumerate(shapes))

# ---------------------------------------------------------------- contributions: real weekly line
def weekly_contributions():
    """-> (total, [(first day of week, count)]) for the last MONTHS months of the public profile calendar."""
    page = get(f"https://github.com/users/{C.GITHUB_USER}/contributions").decode()
    days = {cid: datetime.date.fromisoformat(date) for date, cid in re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-\d+-\d+)"', page)}
    today = max(days.values())
    month = today.year * 12 + today.month - 1 - MONTHS
    since = datetime.date(month // 12, month % 12 + 1, min(today.day, 28))
    weeks = {}
    for cid, count in re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>(No|[\d,]+) contribution', page):
        week, date = int(cid.rsplit("-", 1)[1]), days[cid]
        if date < since:
            continue
        first, so_far = weeks.get(week, (date, 0))
        weeks[week] = (min(first, date), so_far + (0 if count == "No" else int(count.replace(",", ""))))
    weeks = [weeks[k] for k in sorted(weeks)]
    return f"{sum(count for _, count in weeks):,}", weeks

def _smooth(points):
    """A curve through the points that never overshoots them (monotone cubic)."""
    slopes = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(points, points[1:])]
    tangents = [slopes[0]] + [0 if p * q <= 0 else 2 * p * q / (p + q) for p, q in zip(slopes, slopes[1:])] + [slopes[-1]]
    path = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for (a, b), m, n in zip(zip(points, points[1:]), tangents, tangents[1:]):
        third = (b[0] - a[0]) / 3
        path += f"C{a[0] + third:.1f} {a[1] + m * third:.1f} {b[0] - third:.1f} {b[1] - n * third:.1f} {b[0]:.1f} {b[1]:.1f}"
    return path

def contributions(href):
    total, weeks = weekly_contributions()
    w, base, tall = 800, 142, 112
    peak = max(count for _, count in weeks) or 1
    step = (w - 8) / (len(weeks) - 1)
    points = [(4 + i * step, base - count / peak * tall) for i, (_, count) in enumerate(weeks)]
    line = _smooth(points)
    months, last = "", weeks[0][0].month
    for i, (first, _) in enumerate(weeks[:-1]):
        if first.month != last:
            months += f'<text x="{points[i][0]:.1f}" y="{base + 20}" text-anchor="middle">{first:%b}</text>'
            last = first.month
    best = max(range(len(weeks)), key=lambda i: weeks[i][1])
    x, y = points[best]
    anchor, dx = ("end", -16) if x > w / 2 else ("start", 16)
    note = (f'<g class="late"><circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{PAPER}" stroke="{RED}" stroke-width="2.5"/>'
            f'<text x="{x + dx:.1f}" y="{y + 5:.1f}" text-anchor="{anchor}" font-family="i" font-size="16">busiest week: {weeks[best][1]} in {weeks[best][0]:%B}</text></g>')
    grid = "".join(f'<path d="M0 {base - tall * k}H{w}" stroke="{INK}" stroke-opacity=".18" stroke-dasharray="2 4"/>' for k in (0.25, 0.5, 0.75, 1))
    curve = (f'<g class="rise" style="transform-origin:0 {base}px"><path d="{line}L{points[-1][0]:.1f} {base}L{points[0][0]:.1f} {base}Z" fill="{RED}" fill-opacity=".14"/>'
             f'<path d="{line}" fill="none" stroke="{RED}" stroke-width="2.5" stroke-linecap="round" vector-effect="non-scaling-stroke"/></g>')
    chart = _svg(w, 168, f'<g fill="{INK}">{grid}<g font-family="b" font-size="13">{months}</g></g>{curve}<g fill="{INK}">{note}</g>'
                         f'<path d="M0 {base + .5}H{w}" stroke="{INK}"/>')
    body = (f'<div style="display:flex;justify-content:space-between;align-items:flex-end">'
            f'<div><p class="kick">Contributions on GitHub</p><p style="font:72px/1.05 \'h\';color:{RED}">{total}</p></div>'
            f'<p style="font:italic 16px \'i\';text-align:right">in the last {MONTHS} months,<br/>week by week</p></div>{chart}')
    return _box(body, 0, 1, WIDTH, href, f"{total} GitHub contributions in the last {MONTHS} months", name="live-contributions")

# ---------------------------------------------------------------- pictograms
def _plain(value, label, note, size, colour):
    """A number on its own, centred in its box."""
    return f'<div class="c" style="flex:1;display:flex;flex-direction:column;justify-content:center">{_figure(value, label, note, size, colour)}</div>'

def downloads():
    value, label, note, url = C.DOWNLOADS
    count = value // MARK
    squares = [f'<rect x="{i % 20 * 23}" y="{i // 20 * 23}" width="17" height="17" fill="{BLUE}"/>'
               f'<path d="M{i % 20 * 23 + 8.5} {i // 20 * 23 + 4}v8m-3.5-3.5 3.5 3.5 3.5-3.5" fill="none" stroke="{PAPER}" stroke-width="1.8"/>'
               for i in range(count)]
    body = (_figure(f"{value:,}+", label, note, 92, BLUE) + f'<div style="margin-top:auto;padding-top:14px">{_svg(454, count // 20 * 23 - 6, _marks(squares))}'
            f'<p class="kick" style="padding-top:8px;font-size:10px">Each square is {MARK} downloads</p></div>')
    return _box(body, 0, 2, 540, url, f"{value:,}+ downloads: {note}")

def users():
    value, label, note, url = C.PROBOT_USERS
    return _box(_plain(f"{value:,}+", label, note, 92, GREEN), 1, 2, WIDTH - 540, url, f"{value:,}+ ProBot users")

def tomatoes():
    value, label, note, url = C.TOMATO
    return _box(_plain(f"{value:,}+", label, note, 68, RED), 0, 3, 266, url, f"{value:,}+ Tomato downloads")

def views(count, href):
    """An odometer; redrawn by CI."""
    digits = "".join(f'<span style="border:1px solid {INK};background:#fff;font:40px/54px \'h\';width:32px;text-align:center;border-radius:3px">{d}</span>'
                     if d != "," else "<span style=\"font:30px/62px 'h'\">,</span>" for d in count)
    body = (f'<p class="kick c">Profile views</p><div style="flex:1;display:flex;justify-content:center;align-items:center;gap:3px;padding:14px 0">{digits}</div>'
            f'<p class="c" style="font:italic 16px/1.3 \'i\'">readers of this page, and counting</p>')
    return _box(body, 1, 3, WIDTH - 2 * 266, href, f"{count} profile views", name="live-views")

def blogs():
    value, label, note, url = C.BLOGS
    return _box(_plain(f"{value}+", label, note, 68, OCHRE), 2, 3, 266, url, f"{value}+ blogs and articles")

# ---------------------------------------------------------------- experience timeline
XS = (90, 245, 372, 505)  # uneven, so the long role names do not collide

def experience():
    years, label, note, url = C.EXPERIENCE
    stops, career = "", C.CAREER + [C.NEXT]
    for i, (place, role) in enumerate(career):
        x, nxt = XS[i], i == len(career) - 1
        stops += ((f'<circle class="ping" cx="{x}" cy="40" r="11" fill="none" stroke="{GREEN}" stroke-width="2"/>' if nxt else "")
                  + f'<circle cx="{x}" cy="40" r="{11 if nxt else 8}" fill="{INK if nxt else PAPER}" stroke="{INK}" stroke-width="2"/>'
                  f'<text x="{x}" y="20" text-anchor="middle" font-family="h" font-size="{21 if nxt else 24}">{place}</text>'
                  f'<text x="{x}" y="72" text-anchor="middle" font-family="i" font-size="15">{role}</text>')
    line = f'<path class="draw" d="M10 40H{XS[len(career) - 1]}" stroke="{INK}" stroke-width="2" stroke-dasharray="600"/>'
    body = (f'<div style="display:flex;align-items:center;gap:18px"><div style="width:170px;border-right:1px solid;padding-right:12px">{_figure(f"{years}+", label, note, 64)}</div>'
            f'{_svg(590, 82, f"<g fill={chr(34)}{INK}{chr(34)}>{line}{stops}</g>")}</div>')
    return _box(body, 0, 1, WIDTH, url, f"{years}+ years of experience: " + ", ".join(f"{p} {r}" for p, r in C.CAREER) + f". {C.NEXT[1]}")

# ---------------------------------------------------------------- from the day job
def passwords():
    d = C.PASSWORDS
    short = 500 * d["after"] / d["before"]
    hatch = "".join(f'<path d="M{x} 46l24 -24" stroke="{PAPER}" stroke-opacity=".55" stroke-width="3"/>' for x in range(-20, 500, 11))
    servers = "".join(f'<rect x="{i % 40 * 12.6:.1f}" y="{i // 40 * 14}" width="8" height="10" fill="{BLUE}"/>' for i in range(d["servers"]))
    chart = (f'<clipPath id="h"><rect y="22" width="500" height="24"/></clipPath>'
             f'<g fill="{INK}" font-family="i" font-size="15"><text y="14">Before: {d["before_text"]}</text>'
             f'<rect class="draw-x" y="22" width="500" height="24" fill="{RED}"/><g clip-path="url(#h)">{hatch}</g>'
             f'<text y="72">After: {d["after_text"]}</text><rect class="draw-x" y="80" width="{short:.1f}" height="24" fill="{GREEN}"/>'
             f'</g>')
    body = (f'<p class="kick">Password rotation · {d["at"]}</p><p style="font:66px/1.1 \'h\';color:{GREEN}">{d["saved"]}% faster</p>'
            f'<div style="padding:6px 0 12px">{_svg(504, 108, chart)}</div>'
            f'<div style="margin-top:auto">{_svg(504, 26, servers)}<p style="font:italic 16px/1.3 \'i\'">{d["servers"]} servers (drawn above) and '
            f'{d["services"]} microservices</p></div>')
    return _box(body, 0, 2, 540, C.EXPERIENCE[3], f'Password rotation cut from {d["before_text"]} to {d["after_text"]}')

def lineage():
    d = C.LINEAGE
    nodes = [(16, 62), (78, 22), (84, 104), (142, 62), (196, 18), (206, 108), (252, 66), (146, 130), (140, 8)]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 6), (2, 7), (7, 5), (1, 8), (8, 4)]
    wires = "".join(f'<path class="flow" d="M{nodes[a][0]} {nodes[a][1]}L{nodes[b][0]} {nodes[b][1]}" stroke="{INK}" stroke-width="1.4" stroke-dasharray="6 5"/>'
                    for a, b in links)
    dots = _marks([f'<circle cx="{x}" cy="{y}" r="{11 if i in (0, 3, 6) else 7}" fill="{BLUE if i in (0, 3, 6) else PAPER}" stroke="{BLUE}" stroke-width="2"/>'
                   for i, (x, y) in enumerate(nodes)])
    body = (_figure(d["value"], f'{d["label"]} · {d["at"]}', d["note"], 66, BLUE) +
            f'<div style="margin-top:auto;padding-top:8px">{_svg(268, 142, wires + dots)}</div>')
    return _box(body, 1, 2, WIDTH - 540, C.EXPERIENCE[3], f'{d["value"]} {d["label"]} {d["note"]}')

def config_review():
    d = C.CONFIG_REVIEW
    share = d["after"] / d["before"] * 100
    ring = (f'<circle cx="80" cy="80" r="62" fill="none" stroke="{INK}" stroke-opacity=".14" stroke-width="22"/>'
            f'<circle class="sweep" cx="80" cy="80" r="62" fill="none" stroke="{BLUE}" stroke-width="22" pathLength="100" '
            f'stroke-dasharray="{100 - share:.1f} 100" transform="rotate(-90 80 80)"/>'
            f'<text x="80" y="92" text-anchor="middle" font-family="h" font-size="38" fill="{INK}">{d["saved"]}%</text>')
    body = (f'<p class="kick c">Config review · {d["at"]}</p><div style="display:flex;justify-content:center;padding:8px 0">{_svg(160, 160, ring)}</div>'
            f'<p class="c" style="font:italic 16px/1.3 \'i\';margin-top:auto">time saved:<br/>{d["before_text"]} down to {d["after_text"]}</p>')
    return _box(body, 0, 3, 286, C.EXPERIENCE[3], f'Config review time cut from {d["before_text"]} to {d["after_text"]}')

def faithfulness():
    d = C.FAITHFULNESS
    arc = "M20 110A90 90 0 0 1 200 110"
    def turn(score):
        return score * 180 - 90
    ticks = "".join(f'<path d="M110 12v9" stroke="{INK}" transform="rotate({turn(k / 10):.0f} 110 110)"/>' for k in range(11))
    gauge = (f'<path d="{arc}" fill="none" stroke="{INK}" stroke-opacity=".14" stroke-width="18"/>'
             f'<path class="sweep" d="{arc}" fill="none" stroke="{OCHRE}" stroke-width="18" pathLength="100" stroke-dasharray="{d["after"] * 100:.0f} 100"/>{ticks}'
             f'<path d="M110 110V46" stroke="{INK}" stroke-width="1.5" stroke-dasharray="3 3" transform="rotate({turn(d["before"]):.1f} 110 110)"/>'
             f'<path d="M106 110L110 32L114 110Z" fill="{INK}" transform="rotate({turn(d["after"]):.1f} 110 110)"/><circle cx="110" cy="110" r="8" fill="{INK}"/>')
    body = (f'<p class="kick c">RAG faithfulness · {d["at"]}</p><div style="display:flex;justify-content:center;padding:14px 0 6px">{_svg(220, 122, gauge)}</div>'
            f'<p class="c" style="font:40px/1.1 \'h\'">{d["before"]} → {d["after"]}</p>'
            f'<p class="c" style="font:italic 16px/1.3 \'i\';margin-top:auto">scored with RAGAS</p>')
    return _box(body, 1, 3, WIDTH - 2 * 286, C.EXPERIENCE[3], f'RAG faithfulness raised from {d["before"]} to {d["after"]}')

def security():
    d = C.SECURITY
    stamp = (f'<g class="mark" style="animation-delay:.6s"><g transform="rotate(-12 80 80)" fill="none" stroke="{GREEN}">'
             f'<circle cx="80" cy="80" r="72" stroke-width="4"/><circle cx="80" cy="80" r="62" stroke-width="1.5"/>'
             f'<g fill="{GREEN}" stroke="none" text-anchor="middle"><text x="80" y="102" font-family="h" font-size="70">{d["grade"]}</text>'
             f'<text x="80" y="40" font-family="b" font-size="13" letter-spacing="3">VERACODE</text>'
             f'<text x="80" y="130" font-family="b" font-size="13" letter-spacing="3">GRADE</text></g></g></g>')
    body = (f'<p class="kick c">Security · {d["at"]}</p><div style="display:flex;justify-content:center;padding:8px 0">{_svg(160, 160, stamp)}</div>'
            f'<p class="c" style="font:italic 16px/1.3 \'i\';margin-top:auto">{d["fixed"]}+ critical<br/>vulnerabilities fixed</p>')
    return _box(body, 2, 3, 286, C.EXPERIENCE[3], f'{d["fixed"]}+ critical vulnerabilities fixed, {d["grade"]} Veracode grade')

def daily():
    d = C.DAILY
    pipe = f'<path class="flow" d="M60 26H470" stroke="{INK}" stroke-width="6" stroke-dasharray="4 7"/>'
    for i, stage in enumerate(d["stages"]):
        pipe += (f'<rect x="{i * 194 + 1}" y="6" width="116" height="40" fill="{INK}"/>'
                 f'<text x="{i * 194 + 59}" y="31" text-anchor="middle" font-family="b" font-size="15" fill="{PAPER}">{stage}</text>')
    body = (f'<p class="kick">Event pipeline · {d["at"]}</p><p style="font:66px/1.1 \'h\'">{d["value"]}</p>'
            f'<p style="font:italic 16px/1.3 \'i\'">{d["note"]}</p><div style="margin-top:auto;padding-top:14px">{_svg(505, 52, pipe)}</div>')
    return _box(body, 0, 2, 540, C.EXPERIENCE[3], f'{d["value"]} {d["note"]}')

def sql():
    d = C.SQL
    left = 100 - d["faster"]
    bars = (f'<g fill="{INK}" font-family="i" font-size="15"><text y="14">before</text><rect class="draw-x" y="20" width="262" height="14" fill="{RED}"/>'
            f'<text y="54">after</text><rect class="draw-x" y="60" width="{262 * left / 100:.0f}" height="14" fill="{GREEN}"/></g>')
    body = (f'<p class="kick">Query speed · {d["at"]}</p><p style="font:54px/1.1 \'h\';color:{GREEN}">{d["faster"]}% faster</p>'
            f'<div style="padding:8px 0">{_svg(268, 78, bars)}</div><p style="font:italic 16px/1.3 \'i\';margin-top:auto">{d["note"]}</p>')
    return _box(body, 1, 2, WIDTH - 540, C.EXPERIENCE[3], f'{d["faster"]}% faster: {d["note"]}')
