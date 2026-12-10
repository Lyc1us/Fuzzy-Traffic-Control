"""Draw a phase-start snapshot. The simulation models one queue per axis."""
from html import escape


def intersection(snapshot, active, labels):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 340">',
             '<rect width="640" height="340" rx="20" fill="#142e36"/>',
             '<path d="M320 0v340M0 170h640" stroke="#49606a" stroke-width="92"/>',
             '<path d="M320 0v120m0 100v120M0 170h270m100 0h270" stroke="#c8d2ce" stroke-width="2" stroke-dasharray="8 9"/>']
    for axis, x, y in (("NS", 26, 38), ("EW", 406, 252)):
        green = axis == active
        color = "#79edb8" if green else "#ff9b95"
        name, state = labels[axis]
        parts.append(f'<circle cx="{x+9}" cy="{y-6}" r="7" fill="{color}"/>')
        for offset, text, size in [(0, f"{name} · {state}", 17), (34, str(snapshot[axis]), 32)]:
            parts.append(f'<text x="{x+25}" y="{y+offset}" fill="white" font-family="sans-serif" font-size="{size}">{escape(text)}</text>')
        for i in range(min(snapshot[axis], 10)):
            lane, pos = i % 2, i // 2
            if axis == "NS":
                cx, cy = (296, 115-pos*20) if lane == 0 else (344, 225+pos*20)
                width, height = 10, 16
            else:
                cx, cy = (263-pos*22, 193) if lane == 0 else (377+pos*22, 147)
                width, height = 16, 10
            parts.append(f'<rect x="{cx-width/2}" y="{cy-height/2}" width="{width}" height="{height}" rx="3" fill="{color}"/>')
    arrow = "↕" if active == "NS" else "↔"
    parts.append(f'<text x="320" y="188" text-anchor="middle" font-size="53" fill="#79edb8">{arrow}</text></svg>')
    return "".join(parts)
