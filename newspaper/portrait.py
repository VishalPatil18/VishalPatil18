"""The animated line-art portrait. The face layers live in assets/face.json."""
import json, math

import content as C
from engine import ASSETS, INK, PAPER, SVGNS

def _move(values, key_times, dur=4.6):
    return f'<animateTransform attributeName="transform" type="translate" dur="{dur}s" repeatCount="indefinite" values="{values}" keyTimes="{key_times}"/>'

def _note(x, y, anchor, lines, path, delay):
    """A handwritten label with an arrow that draws itself."""
    text = "".join(f'<text x="{x}" y="{y + i * 23}">{t}</text>' for i, t in enumerate(lines))
    return (f'<g font-family="i" font-size="23" fill="{INK}" text-anchor="{anchor}">{text}</g>'
            f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="300" stroke-dashoffset="300">'
            f'<animate attributeName="stroke-dashoffset" dur="9s" begin="{delay}s" repeatCount="indefinite" values="300;0;0;300" keyTimes="0;0.12;0.9;1"/></path>')

def portrait():
    """420x406 SVG: sunburst, face (raises brows, glances, blinks), labels, caption."""
    face = {k: v.replace('fill="#000000"', f'fill="{INK}"') for k, v in json.loads((ASSETS / "face.json").read_text()).items()}
    brows = _move("0 0;0 -14;0 -14;0 0;0 0", "0;0.06;0.22;0.3;1")
    glance = _move("0 0;0 0;-7 0;-7 0;0 0;5 0;0 0", "0;0.3;0.34;0.55;0.6;0.8;1")
    blink = 'attributeName="opacity" dur="3.7s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;0.9;0.94"'
    eyes = (f'<g>{glance}<ellipse cx="337" cy="511" rx="22" ry="23"/><ellipse cx="573" cy="503" rx="26" ry="26"/>'
            f'<animate {blink} values="1;0;1"/></g>'
            f'<path d="M305 512q32 12 64 0M538 505q35 12 70 0" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round" opacity="0"><animate {blink} values="0;1;0"/></path>'
            f'<path d="M268 500C290 486 332 481 366 492M500 487C530 472 588 473 615 493" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>')
    ray = lambda a: f"{math.cos(math.radians(a)) * 420:.1f} {math.sin(math.radians(a)) * 420:.1f}"
    rays = "".join(f'<path d="M0 0L{ray(a - 3.5)}L{ray(a + 3.5)}Z"/>' for a in range(0, 360, 15))
    left, right, coffee = C.PORTRAIT_NOTES
    return (f'<svg {SVGNS} viewBox="0 0 420 406" width="420" height="406">'
            f'<defs><clipPath id="f"><rect x="1" y="1" width="418" height="378"/></clipPath>'
            f'<radialGradient id="g"><stop offset=".35" stop-color="{PAPER}" stop-opacity="0"/><stop offset="1" stop-color="{PAPER}"/></radialGradient></defs>'
            # backdrop
            f'<g clip-path="url(#f)"><g transform="translate(210 230)"><g fill="#dddbd5">{rays}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="60s" repeatCount="indefinite"/></g></g>'
            f'<rect x="0" y="0" width="420" height="380" fill="url(#g)"/>'
            # face, clipped by the frame so the shoulders sit on its bottom rule
            f'<g transform="translate(43 49) scale(.327)"><g>{_move("0 0;0 -7;0 0", "0;0.5;1", 5)}{face["back"]}{face["base"]}'
            f'<g>{brows}{face["browL"]}{face["browR"]}</g><g fill="{INK}">{eyes}</g>{face["mouth"]}</g></g></g>'
            f'<rect x=".5" y=".5" width="419" height="379" fill="none" stroke="{INK}"/>'
            + _note(14, 32, "start", left, "M34 66q2 54 52 80", 1.5)
            + _note(406, 32, "end", right, "M374 66q-20 34-70 34", 0)
            + _note(14, 320, "start", coffee, "M44 298q22-38 92-34", 3) +
            f'<text x="210" y="401" text-anchor="middle" font-family="i" font-size="16" fill="{INK}">{C.PORTRAIT_CAPTION}</text></svg>')
