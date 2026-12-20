"""Regenerate with: python3 docs/results.py ../primepcb-website/assets/data/leaderboard.js"""

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape


MODELS = ("GPT-6.2 Astra", "GPT-6.3 Astra")
INK, PAPER, COPPER = "#102b39", "#f4f9f7", "#c36025"
SHADES = ("#e1e9e9", "#afe4cf", "#56b99c", "#00795e")
FIGURES = Path(__file__).parent / "figures"


def load_entries(path):
    name, _, payload = path.read_text(encoding="utf-8").partition("=")
    if name.strip() != "window.PRIMEPCB_LEADERBOARD":
        raise ValueError("Expected a PrimePCB leaderboard.js file")
    board = json.loads(payload.strip().rstrip(";"))
    if (board["taskCount"], board["samplesPerTask"]) != (50, 3):
        raise ValueError("Expected 50 tasks with three attempts each")
    entries = {entry["model"]: entry for entry in board["entries"]}
    tasks = [f"{number:04d}" for number in range(1, 51)]
    if len(entries) != len(board["entries"]):
        raise ValueError("Duplicate model names in leaderboard")
    for model, entry in entries.items():
        counts = entry["taskSuccesses"]
        if set(counts) != set(tasks) or any(
            type(value) is not int or not 0 <= value <= 3 for value in counts.values()
        ):
            raise ValueError(f"Missing or invalid per-task results for {model}")
        coverage = 100 * sum(value > 0 for value in counts.values()) / len(tasks)
        if not 0 <= entry["pass1"] <= entry["pass3"] == coverage:
            raise ValueError(f"Inconsistent pass rates for {model}")
    return entries


def leaderboard(entries, *, mobile):
    ranked = sorted(entries.values(), key=lambda entry: (
        -entry["pass1"], -entry["avg3"], -entry["pass3"], entry["model"].casefold()
    ))
    width, top, step = (640, 146, 69) if mobile else (1160, 118, 42)
    start, span = (26, 588) if mobile else (325, 535)
    height = top + step * len(ranked) + 18
    dark, light = SHADES[3], "#8bd6be"
    muted = "#476372"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" fill="{INK}" '
        'font-family="Arial, Helvetica, sans-serif" font-size="22" font-variant-numeric="tabular-nums">',
        '<title>PrimePCB · Tasks solved on the first attempt and within three attempts</title>',
        '<desc>Dark green shows first-attempt passes. Light green adds tasks first solved '
        'on attempt two or three. The total bar length is pass@3.</desc>',
        f'<rect width="{width}" height="{height}" rx="16" fill="{PAPER}"/>',
    ]

    def label(left, baseline, text, *, size=22, color=INK, weight=400, anchor="start"):
        parts.append(f'<text x="{left}" y="{baseline}" font-size="{size}" fill="{color}" '
                     f'font-weight="{weight}" text-anchor="{anchor}">{escape(text)}</text>')

    for left, baseline, shade, caption in [
        (26, 43, dark, "Passed on attempt 1"),
        (26 if mobile else 310, 81 if mobile else 43, light, "First passed on attempt 2 or 3"),
    ]:
        parts.append(f'<rect x="{left}" y="{baseline - 17}" width="24" height="16" rx="3" fill="{shade}"/>')
        label(left + 36, baseline, caption, size=24 if mobile else 21, weight=600)

    first_col, total_col = width - 160, width - 30
    label(26, top - 17, "Agent system", color=muted, weight=600)
    label(first_col, top - 17, "pass@1", color=dark, weight=700, anchor="end")
    label(total_col, top - 17, "pass@3", weight=700, anchor="end")
    if not mobile:
        for percent in range(0, 101, 25):
            tick = start + span * percent / 100
            label(tick, top - 17, f"{percent}%", size=18, color=muted, anchor="middle")
            parts.append(f'<path d="M{tick} {top}V{height - 18}" stroke="#cedfdc" stroke-dasharray="3 4"/>')
    parts.append(f'<path d="M26 {top}H{width - 26}" stroke="#bdd4ce"/>')

    for index, entry in enumerate(ranked):
        first, total = entry["pass1"], entry["pass3"]
        row = top + index * step
        baseline = row + (31 if mobile else 29)
        size = 25 if mobile else 22
        label(26, baseline, f"{index + 1:02}", color=muted, size=20)
        label(68, baseline, entry["model"], size=size, weight=700 if index < 2 else 400)
        label(first_col, baseline, f"{first:g}%", size=size, color=dark, weight=700, anchor="end")
        label(total_col, baseline, f"{total:g}%", size=size, weight=600, anchor="end")
        bar_top, bar_height = (row + 44, 14) if mobile else (row + 11, 20)
        parts.append(f'<g transform="translate({start} {bar_top})">')
        for value, shade in [(100, "#e3eeeb"), (total, light), (first, dark)]:
            parts.append(f'<rect width="{span * value / 100:g}" height="{bar_height}" rx="3" fill="{shade}"/>')
        parts.append('</g>')
    return "\n".join(parts + ["</svg>", ""])


def dots(count, height):
    color = "white" if count == 3 else INK
    return "".join(
        f'<circle cx="{23 + (2 * index - count + 1) * 6}" cy="{height}" r="3.6" fill="{color}"/>'
        for index in range(count)
    )


def repeatability(panels, *, stacked=False):
    width, height = (604, 984) if stacked else (1200, 504)
    origins = ((36, 0), (36, 416)) if stacked else ((36, 0), (632, 0))
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"',
        f'     role="img" font-family="Arial, Helvetica, sans-serif" font-weight="bold" fill="{INK}">',
        '<title>PrimePCB: passing attempts per task</title>',
        '<desc>Each grid runs from task 01 to 50 in row order. Each dot represents one pass in three attempts.</desc>',
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
    ]
    for (left, top), (model, counts) in zip(origins, panels):
        parts.append(f'<g transform="translate({left} {top})"><text y="58" font-size="35">{model}</text>')
        for number, count in enumerate(counts, 1):
            row, column = divmod(number - 1, 10)
            color = "white" if count == 3 else INK
            parts.append(f'<g transform="translate({54 * column} {86 + 64 * row})">')
            parts.append(f'<title>Task {number:02d}: {count}/3</title>')
            if number == 27:
                parts.append(
                    f'<rect x="-3" y="-3" width="52" height="62" rx="10" '
                    f'fill="none" stroke="{COPPER}" stroke-width="4"/>'
                )
            parts.append(f'<rect width="46" height="56" rx="7" fill="{SHADES[count]}"/>')
            parts.append(
                f'<text x="23" y="29" text-anchor="middle" font-size="24" fill="{color}">{number:02d}</text>'
            )
            parts.append(dots(count, 43) + '</g>')
        parts.append('</g>')

    legend_top = origins[1][1] + 436
    parts.append(f'<g transform="translate(0 {legend_top})" font-size="24"><text x="36" y="25">Passes per task</text>')
    for count, shade in enumerate(SHADES):
        parts.append(f'<g transform="translate({263 + count * 84} 0)">')
        parts.append(f'<rect width="46" height="32" rx="6" fill="{shade}"/>{dots(count, 16)}')
        parts.append(f'<text x="55" y="25">{count}</text></g>')
    highlight = '36 64' if stacked else '634 0'
    parts.append(f'<g transform="translate({highlight})">')
    parts.append(f'<rect width="44" height="32" rx="6" fill="none" stroke="{COPPER}" stroke-width="4"/>')
    parts.append('<text x="22" y="24" text-anchor="middle" font-size="22">27</text>')
    parts.append('<text x="61" y="25">Dual-LFO synthesizer panel</text></g></g></svg>')
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("leaderboard", type=Path)
    entries = load_entries(parser.parse_args().leaderboard)
    panels = [(model, [count for _, count in sorted(entries[model]["taskSuccesses"].items())])
              for model in MODELS]
    for mobile, suffix in ((False, ""), (True, "-mobile")):
        (FIGURES / f"leaderboard{suffix}.svg").write_text(leaderboard(entries, mobile=mobile), encoding="utf-8")
        (FIGURES / f"repeatability{suffix}.svg").write_text(repeatability(panels, stacked=mobile), encoding="utf-8")
