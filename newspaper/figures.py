"""The "By the numbers" section: one infographic per figure, drawn as inline SVG."""
import datetime, re

import content as C
from engine import INK, MARGIN, PAPER, SVGNS, WIDTH, cell, get, pad

MONTHS = 8  # how far back the contributions line goes
# colour is kept for progress: red, yellow, blue, then green
RED, YELLOW, BLUE, GREEN = "#c0392b", "#d9a514", "#23527c", "#2da44e"

def _svg(w, h, body):
    return f'<svg {SVGNS} viewBox="0 0 {w} {h}" width="{w}" height="{h}" style="display:block;max-width:100%">{body}</svg>'

def _box(body, i, n, w, href, alt, name=None):
    inner = f'<div style="border:1px solid {INK};flex:1;display:flex;flex-direction:column;padding:14px 16px">{body}</div>'
    return cell(pad(inner, i, n, gap=6, v="6px"), href, alt, w=w, name=name)

def _figure(value, label, note, size):
    return (f'<p class="kick">{label}</p><p style="font:{size}px/1.05 \'h\';padding:2px 0">{value}</p>'
            f'<p style="font:italic 16px/1.3 \'i\'">{note}</p>')

def _marks(shapes, seconds=1.4):
    """Pictogram marks that ink themselves in one after another."""
    return "".join(f'<g class="mark" style="animation-delay:{i * seconds / len(shapes):.2f}s">{s}</g>' for i, s in enumerate(shapes))

# ---------------------------------------------------------------- contributions: real weekly line
def weekly_contributions():
    """-> [(first day of week, count)] for the last MONTHS months of the public profile calendar."""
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
    return weeks

def total_contributions():
    """Every contribution since the account was created, added up one calendar year at a time."""
    total = 0
    for year in range(C.GITHUB_SINCE, datetime.date.today().year + 1):
        page = get(f"https://github.com/users/{C.GITHUB_USER}/contributions?from={year}-01-01&to={year}-12-31").decode()
        total += int(re.search(rf"([\d,]+)\s+contributions?\s+in {year}", page).group(1).replace(",", ""))
    return f"{total:,}"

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
    total, weeks = total_contributions(), weekly_contributions()
    w, base, tall = 800, 142, 112
    # not to scale: a root and a 3-week average stop one huge week flattening all the others
    roots = [count ** 0.4 for _, count in weeks]
    heights = [0.25 * roots[max(i - 1, 0)] + 0.5 * r + 0.25 * roots[min(i + 1, len(roots) - 1)] for i, r in enumerate(roots)]
    peak = max(heights) or 1
    step = (w - 8) / (len(weeks) - 1)
    points = [(4 + i * step, base - h / peak * tall) for i, h in enumerate(heights)]
    line = _smooth(points)
    months, last = "", weeks[0][0].month
    for i, (first, _) in enumerate(weeks[:-1]):
        if first.month != last:
            months += f'<text x="{points[i][0]:.1f}" y="{base + 20}" text-anchor="middle">{first:%b}</text>'
            last = first.month
    grid = "".join(f'<path d="M0 {base - tall * k}H{w}" stroke="{INK}" stroke-opacity=".18" stroke-dasharray="2 4"/>' for k in (0.25, 0.5, 0.75, 1))
    curve = (f'<g class="rise" style="transform-origin:0 {base}px"><path d="{line}L{points[-1][0]:.1f} {base}L{points[0][0]:.1f} {base}Z" fill="{GREEN}" fill-opacity=".18"/>'
             f'<path d="{line}" fill="none" stroke="{GREEN}" stroke-width="2.5" stroke-linecap="round" vector-effect="non-scaling-stroke"/></g>')
    chart = _svg(w, 168, f'<g fill="{INK}">{grid}<g font-family="b" font-size="13">{months}</g></g>{curve}'
                         f'<path d="M0 {base + .5}H{w}" stroke="{INK}"/>')
    body = f'<p class="kick">Contributions on GitHub</p><p style="font:72px/1.05 \'h\'">{total}</p>{chart}'
    return _box(body, 0, 1, WIDTH, href, f"{total} GitHub contributions since {C.GITHUB_SINCE}", name="live-contributions")

# ---------------------------------------------------------------- three peaks, heights to one scale
def _peak(i, stat, colour, biggest, w):
    """A hill that rises from flat, with its number counting up as it rides the summit."""
    value, label, note, url = stat
    frames, high, base, mid = 45, 58, 236, w / 2
    top = base - 170 * value / biggest
    hill = f"M8 {base}C{mid - 62} {base} {mid - 52} {top:.1f} {mid} {top:.1f}S{mid + 62} {base} {w - 8} {base}"
    strip = "".join(f'<text x="{w / 2}" y="{(k - frames) * high + 46}" text-anchor="middle">{round(value * (1 - (1 - k / frames) ** 2)):,}+</text>'
                    for k in range(frames + 1))
    ease = "cubic-bezier(.25,.46,.45,.94)"
    art = (f'<style>@keyframes count{{0%{{transform:translateY({frames * high}px);animation-timing-function:steps({frames})}}30%,100%{{transform:translateY(0)}}}}'
           f'@keyframes hill{{0%{{transform:scaleY(.01);animation-timing-function:{ease}}}30%,100%{{transform:scaleY(1)}}}}'
           f'@keyframes ride{{0%{{transform:translateY({base - top:.1f}px);animation-timing-function:{ease}}}30%,100%{{transform:translateY(0)}}}}</style>'
           f'<g style="transform-origin:0 {base}px;animation:hill 10s infinite"><path d="{hill}Z" fill="{colour}" fill-opacity=".16"/>'
           f'<path d="{hill}" fill="none" stroke="{colour}" stroke-width="2.5" vector-effect="non-scaling-stroke"/></g>'
           f'<path d="M0 {base}H{w}" stroke="{INK}"/>'
           f'<g style="animation:ride 10s infinite"><svg x="0" y="{top - high - 8:.1f}" width="{w}" height="{high}">'
           f'<g style="animation:count 10s infinite" font-family="h" font-size="50" fill="{INK}">{strip}</g></svg>'
           f'<circle cx="{mid}" cy="{top:.1f}" r="5" fill="{PAPER}" stroke="{colour}" stroke-width="2.5"/></g>')
    body = (f'{_svg(w, 238, art)}<p class="kick c" style="padding-top:8px">{label}</p>'
            f'<p class="c" style="font:italic 16px/1.3 \'i\';min-height:21px;padding:0 8px">{note}</p>')
    return cell(body, url, f"{value:,}+ {label}: {note}", w=w)

def peaks():
    stats = (C.DOWNLOADS, C.PROBOT_USERS, C.TOMATO)
    biggest = max(stat[0] for stat in stats)
    each = (WIDTH - 2 * MARGIN) // 3
    last = WIDTH - 2 * MARGIN - 2 * each
    out = []
    for i, (stat, colour) in enumerate(zip(stats, (BLUE, GREEN, RED))):
        inner = last if i == 2 else each
        c = _peak(i, stat, colour, biggest, inner - (i != 1))  # less the side border
        left, right = MARGIN if i == 0 else 0, MARGIN if i == 2 else 0
        sides = ("border-left:1px solid;" if i == 0 else "") + ("border-right:1px solid;" if i == 2 else "")
        out.append(cell(f'<div style="padding:6px {right}px 6px {left}px;flex:1;display:flex;flex-direction:column">'
                        f'<div style="flex:1;border-top:1px solid;border-bottom:1px solid;{sides}padding:12px 0 8px">{c["html"]}</div></div>',
                        c["href"], c["alt"], w=inner + left + right))
    return out

# ---------------------------------------------------------------- experience timeline
def experience():
    years, label, note, url = C.EXPERIENCE
    career, widths, y = C.CAREER + [C.NEXT], (164, 136, 166, 120), 74  # sized to the longest text in each
    stops = ""
    for i, (name, short, role, dates) in enumerate(career):
        x, nxt = sum(widths[:i]) + widths[i] // 2, i == len(career) - 1
        stops += ((f'<circle class="ping" cx="{x}" cy="{y}" r="11" fill="none" stroke="{INK}" stroke-width="2"/>' if nxt else "")
                  + f'<circle cx="{x}" cy="{y}" r="{11 if nxt else 8}" fill="{INK if nxt else PAPER}" stroke="{INK}" stroke-width="2"/>'
                  f'<g text-anchor="middle"><text x="{x}" y="24" font-family="h" font-size="15">{name}</text>'
                  f'<text x="{x}" y="45" font-family="b" font-size="14">{short}</text>'
                  f'<text x="{x}" y="108" font-family="i" font-size="15">{role}</text>'
                  f'<text x="{x}" y="128" font-family="b" font-size="13">({dates})</text></g>')
    line = f'<path class="draw" d="M10 {y}H{sum(widths) - widths[-1] // 2}" stroke="{INK}" stroke-width="2" stroke-dasharray="700"/>'
    total = (f'<div style="flex:1;text-align:center"><p style="font:76px/1 \'h\'">{years}+</p><p style="font:32px/1.1 \'h\'">years</p>'
             f'<p style="font:italic 18px/1.3 \'i\';padding-top:4px">{note}</p></div>')
    body = (f'<p class="kick">{label}</p><div style="display:flex;align-items:center;justify-content:space-between;padding-top:6px;margin:0 -4px">{total}'
            f'{_svg(sum(widths), 144, f"<g fill={chr(34)}{INK}{chr(34)}>{line}{stops}</g>")}</div>')
    return _box(body, 0, 1, WIDTH, url, f"{years}+ years of experience: " + ", ".join(f"{n} {r}, {d}" for n, _, r, d in career))

# ---------------------------------------------------------------- from the day job
def passwords():
    d = C.PASSWORDS
    fall = "M12 46H150C250 46 240 128 340 128H492"
    chart = (f'<style>@keyframes trace{{0%{{stroke-dasharray:0 200}}35%,100%{{stroke-dasharray:100 200}}}}</style>'
             f'<path d="{fall}V150H12Z" fill="{INK}" fill-opacity=".07"/><path d="M0 150.5H504" stroke="{INK}"/>'
             f'<path d="{fall}" pathLength="100" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="100 200" style="animation:trace 10s ease-in-out infinite"/>'
             f'<circle cx="12" cy="46" r="7" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
             f'<circle class="ping" cx="492" cy="128" r="7" fill="none" stroke="{GREEN}" stroke-width="2"/><circle cx="492" cy="128" r="7" fill="{GREEN}"/>'
             f'<g fill="{INK}" font-family="h" font-size="28"><text x="4" y="30">{d["before_text"][0]}</text>'
             f'<text x="500" y="108" text-anchor="end">{d["after_text"][0]}</text></g>'
             f'<g fill="{INK}" font-family="i" font-size="15"><text x="90" y="30">{d["before_text"][1]}</text><text x="500" y="84" text-anchor="end">{d["after_text"][1]}</text></g>')
    body = (f'<p class="kick">Password rotation · {d["at"]}</p><p style="font:66px/1.1 \'h\'">{d["saved"]}% faster</p>'
            f'<div style="padding:10px 0">{_svg(504, 152, chart)}</div>'
            f'<p style="font:italic 16px/1.3 \'i\';margin-top:auto">across {d["servers"]} servers and {d["services"]} microservices</p>')
    return _box(body, 0, 2, 540, C.EXPERIENCE[3], f'Password rotation cut from {d["before_text"][0]} to {d["after_text"][0]}')

def lineage():
    d = C.LINEAGE
    nodes = [(16, 62), (78, 22), (84, 104), (142, 62), (196, 18), (206, 108), (252, 66), (146, 130), (140, 8)]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 6), (2, 7), (7, 5), (1, 8), (8, 4)]
    wires = "".join(f'<path class="flow" d="M{nodes[a][0]} {nodes[a][1]}L{nodes[b][0]} {nodes[b][1]}" stroke="{INK}" stroke-width="1.4" stroke-dasharray="6 5"/>'
                    for a, b in links)
    dots = _marks([f'<circle cx="{x}" cy="{y}" r="{11 if i in (0, 3, 6) else 7}" fill="{BLUE if i in (0, 3, 6) else PAPER}" stroke="{BLUE}" stroke-width="2"/>'
                   for i, (x, y) in enumerate(nodes)])
    body = (_figure(d["value"], f'{d["label"]} · {d["at"]}', d["note"], 66) +
            f'<div style="margin-top:auto;padding-top:8px">{_svg(268, 142, wires + dots)}</div>')
    return _box(body, 1, 2, WIDTH - 540, C.EXPERIENCE[3], f'{d["value"]} {d["label"]} {d["note"]}')

STAGES = (0, 5, 13, 24, 40)  # % of the 10s loop at which each colour starts and the last one ends
COLOURS = (RED, YELLOW, BLUE, GREEN)

def _stages(key, path, cuts, width, colours=COLOURS):
    """Arcs of one path (pathLength 100) between successive cuts, drawn in turn."""
    out = ""
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        out += (f'<style>@keyframes {key}{i}{{0%,{STAGES[i]}%{{stroke-dasharray:0 200}}{STAGES[i + 1]}%,100%{{stroke-dasharray:{b - a:.1f} 200}}}}</style>'
                f'<path d="{path}" pathLength="100" fill="none" stroke="{colours[i]}" stroke-width="{width}" stroke-dasharray="{b - a:.1f} 200" '
                f'stroke-dashoffset="{-a:.1f}" style="animation:{key}{i} 10s linear infinite"/>')
    return out

def config_review():
    d = C.CONFIG_REVIEW
    circle = "M80 18a62 62 0 1 1 0 124a62 62 0 1 1 0-124"
    ring = (f'<path d="{circle}" fill="none" stroke="{INK}" stroke-opacity=".12" stroke-width="22"/>{_stages("ring", circle, (0, 25, 50, 75, d["saved"]), 22)}'
            f'<text x="80" y="92" text-anchor="middle" font-family="h" font-size="38" fill="{INK}">{d["saved"]}%</text>')
    body = (f'<p class="kick c">Config review · {d["at"]}</p><div style="display:flex;justify-content:center;padding:8px 0">{_svg(160, 160, ring)}</div>'
            f'<p class="c" style="font:italic 16px/1.3 \'i\';margin-top:auto">time saved:<br/>{d["before_text"]} down to {d["after_text"]}</p>')
    return _box(body, 0, 3, 286, C.EXPERIENCE[3], f'Config review time cut from {d["before_text"]} to {d["after_text"]}')

def faithfulness():
    d = C.FAITHFULNESS
    arc = "M20 110A90 90 0 0 1 200 110"
    low, high = 0.75, 0.95  # the dial is zoomed in, so 0.83 to 0.91 is visible
    stops = (low, d["before"], (d["before"] + d["after"]) / 2, d["after"])
    cuts = [(v - low) / (high - low) * 100 for v in stops]
    cuts[0] = 0
    def turn(cut):
        return cut * 1.8 - 90
    frames = "".join(f'{at}%{{transform:rotate({turn(c):.1f}deg)}}' for at, c in zip(STAGES, cuts))
    ticks = "".join(f'<path d="M110 12v9" stroke="{INK}" transform="rotate({turn(k * 10):.0f} 110 110)"/>' for k in range(11))
    gauge = (f'<style>@keyframes needle{{{frames}100%{{transform:rotate({turn(cuts[-1]):.1f}deg)}}}}</style>'
             f'<path d="{arc}" fill="none" stroke="{INK}" stroke-opacity=".12" stroke-width="18"/>{_stages("gauge", arc, cuts, 18, COLOURS[1:])}{ticks}'
             f'<g fill="{INK}" font-family="b" font-size="12" text-anchor="middle"><text x="20" y="128">{low}</text><text x="200" y="128">{high}</text></g>'
             f'<path d="M106 110L110 32L114 110Z" fill="{INK}" style="transform-origin:110px 110px;transform:rotate({turn(cuts[-1]):.1f}deg);animation:needle 10s linear infinite"/>'
             f'<circle cx="110" cy="110" r="8" fill="{INK}"/>')
    body = (f'<p class="kick c">RAG faithfulness · {d["at"]}</p><div style="display:flex;justify-content:center;padding:14px 0 6px">{_svg(220, 132, gauge)}</div>'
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

def heron():
    d = C.HERON
    roc = "M1 101V9Q1 2 9 2H267"
    chart = (f'<style>@keyframes roc{{0%{{stroke-dasharray:0 200}}30%,100%{{stroke-dasharray:100 200}}}}</style>'
             f'<path d="{roc}V101Z" fill="{INK}" fill-opacity=".07"/><path d="M1 0V101H268" fill="none" stroke="{INK}"/>'
             f'<path d="M1 101L267 2" stroke="{INK}" stroke-opacity=".4" stroke-dasharray="4 5"/>'
             f'<path d="{roc}" pathLength="100" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="100 200" style="animation:roc 10s ease-out infinite"/>'
             f'<text x="262" y="90" text-anchor="end" font-family="b" font-size="14" fill="{INK}">ROC-AUC {d["auc"]}</text>')
    body = (f'<p class="kick">Phishing detector · Heron</p><p style="font:54px/1.1 \'h\'">{d["accuracy"]}</p>'
            f'<p style="font:italic 16px/1.3 \'i\'">{d["note"]}</p><div style="margin-top:auto;padding-top:10px">{_svg(269, 102, chart)}</div>')
    return _box(body, 1, 2, WIDTH - 540, d["url"], f'Heron: {d["accuracy"]} {d["note"]}')
