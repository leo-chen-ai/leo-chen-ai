"""Small, linkable GitHub profile panels in light, dark and compact sizes."""

import base64
import unicodedata
from html import escape
from pathlib import Path
from urllib.request import urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "merged"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif"
MONO = "Menlo,SFMono-Regular,Consolas,'Liberation Mono',monospace"
MERGE = '<circle cx="6" cy="5" r="3"/><circle cx="6" cy="19" r="3"/><circle cx="18" cy="17" r="3"/><path d="M6 8v8M6 8c0 4 4 9 9 9"/>'
STAR = '<path d="m12 2 3.12 6.44L22 9.45l-5 4.9 1.2 6.95-6.2-3.28-6.2 3.28L7 14.35l-5-4.9 6.88-1.01Z"/>'
ARROW = '<path d="M5 19 19 5M6 5h13v13"/>'
NOTES = {
    ("StarTrail-org/LEANN", 596): "修复重音词检索误匹配",
    ("QwenAudio/SenseVoice", 406): "修复多语言转写丢字",
}


def avatar(url):
    # Embed GitHub's public avatar so the SVG also works as an isolated image.
    if not url.startswith("https://avatars.githubusercontent.com/"):
        raise ValueError("Expected a GitHub avatar")
    with urlopen(url, timeout=20) as response:
        mime = response.headers.get_content_type()
        data = response.read(100001)
    if mime not in {"image/png", "image/jpeg", "image/webp"} or len(data) > 100000:
        raise ValueError("Unexpected avatar format")
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def shorten(value, limit):
    value = " ".join(value.split())
    width = 0
    for index, char in enumerate(value):
        width += 2 if unicodedata.east_asian_width(char) in "WF" else 1
        if width > limit:
            return value[:index].rstrip() + "…"
    return value


def label(x, y, text, color, size, weight=500, end=False, mono=False):
    font = MONO if mono else FONT
    anchor = "end" if end else "start"
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" '
        f'font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(text))}</text>'
    )


def icon(x, y, size, color, path, fill="none"):
    return (
        f'<g transform="translate({x} {y}) scale({size / 24:.4f})" stroke="{color}" '
        f'fill="{fill}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{path}</g>'
    )


class Panel:
    def __init__(self, compact, dark):
        self.compact = compact
        self.width = 390 if compact else 820
        self.bg, self.line, self.ink, self.muted, self.purple, self.rail = (
            (
                "#0d1117",
                "#30363d",
                "#f0f6fc",
                "#a7b2c0",
                "#bc9cff",
                "#514367",
            )
            if dark
            else (
                "#ffffff",
                "#d5dce5",
                "#1f2328",
                "#59636e",
                "#7541cf",
                "#d8c8f6",
            )
        )

    def svg(self, height, title, parts, gap=0):
        width = self.width
        return "\n".join(
            [
                f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height + gap}" viewBox="0 0 {width} {height + gap}" role="img">',
                f"<title>{escape(title)}</title>",
                f'<g transform="translate(0 {gap})">',
                f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="9" fill="{self.bg}" stroke="{self.line}"/>',
                *parts,
                "</g></svg>",
                "",
            ]
        )

    def summary(self, count, repos):
        small = self.compact
        w = self.width
        x = 14 if small else 18
        height = 48 if small else 52
        cy = height // 2
        primary = f"{count:,} merged PR{'s' if count != 1 else ''}"
        unit = (
            ("repo" if repos == 1 else "repos")
            if small
            else ("repository" if repos == 1 else "repositories")
        )
        secondary = f"{repos:,} {unit}"
        parts = [icon(x, cy - 9, 18, self.purple, MERGE)]
        if not small:
            parts.extend(
                [
                    label(
                        x + 26, cy + 4, "OPEN SOURCE", self.purple, 13, 700, mono=True
                    ),
                    f'<path d="M149 15v22" stroke="{self.line}"/>',
                ]
            )
        stat_x = x + 26 if small else 168
        parts.extend(
            [
                (
                    f'<text x="{stat_x}" y="{cy + 5}" font-family="{FONT}" font-size="{15 if small else 16}" font-weight="650" fill="{self.ink}">{primary}'
                    f'<tspan font-size="14" font-weight="400" fill="{self.muted}">  ·  {secondary}</tspan></text>'
                ),
                label(w - x - 18, cy + 4.5, "View all", self.muted, 13, 500, True),
                icon(w - x - 14, cy - 7, 14, self.muted, ARROW),
            ]
        )
        if not small:
            parts.append(
                f'<g transform="translate(556 {cy}) scale(.46)" fill="none" stroke-linecap="round">'
            )
            parts.append(f'<path d="M0 0H292" stroke="{self.rail}" stroke-width="3"/>')
            for start, y, length in [(12, -25, 84), (76, 25, 92), (144, -25, 97)]:
                end = start + length
                parts.append(
                    f'<path d="M{start} 0c18 0 17 {y} 38 {y}H{end - 35}c19 0 17 {-y} 35 {-y}" stroke="{self.purple}" stroke-width="2.5"/>'
                )
                parts.append(
                    f'<circle cx="{(start + end) // 2}" cy="{y}" r="5.3" fill="{self.bg}" stroke="{self.purple}" stroke-width="2.8"/>'
                )
            for at in (12, 76, 96, 144, 168, 241, 280):
                parts.append(
                    f'<circle cx="{at}" cy="0" r="5" fill="{self.purple if at in (96, 168, 241) else self.rail}" stroke="{self.bg}" stroke-width="1.5"/>'
                )
            parts.append("</g>")
        return self.svg(height, f"{primary} across {secondary}", parts)

    def project(self, project, photo):
        small = self.compact
        name = project["name"]
        count = len(project["prs"])
        number = max(project["prs"])[1]
        description = NOTES.get((name, number), project["titles"][number])
        x, y, size, tx, right = (
            (14, 14, 32, 56, 376) if small else (18, 13, 32, 62, 802)
        )
        height = 60 if small else 58
        radius = 7
        stars = f"{project['stars']:,}"
        merged = f"{count} PR" + ("s" if count != 1 else "")
        info = f"#{number} · {description}"
        title = f"{name} · {stars} stars · {merged} · {info}"
        font_size = 15 if small else 16
        parts = [
            f'<clipPath id="avatar"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}"/></clipPath>',
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}" fill="#fff"/>',
            f'<image clip-path="url(#avatar)" x="{x}" y="{y}" width="{size}" height="{size}" xlink:href="{photo}"/>',
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}" fill="none" stroke="{self.line}" stroke-opacity=".45"/>',
            label(
                tx,
                25 if small else 24,
                shorten(name, 25 if small else 47),
                self.ink,
                font_size,
                650,
            ),
            label(
                tx,
                45 if small else 44,
                shorten(info, 31 if small else 72),
                self.muted,
                13,
            ),
        ]
        star_x, star_y = (right, 25) if small else (right - 106, 34)
        pr_y = 45 if small else 34
        parts.extend(
            [
                icon(
                    star_x - len(stars) * 8 - 18,
                    star_y - 13,
                    15,
                    "#d29922",
                    STAR,
                    "#f5bd45",
                ),
                label(star_x, star_y, stars, self.ink, 14, 600, True),
                icon(right - len(merged) * 8 - 17, pr_y - 12, 14, self.purple, MERGE),
                label(right, pr_y, merged, self.purple, 13, 600, True, True),
            ]
        )
        return self.svg(height, title, parts, gap=4)
