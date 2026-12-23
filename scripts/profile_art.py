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
                f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="12" fill="{self.bg}" stroke="{self.line}"/>',
                *parts,
                "</g></svg>",
                "",
            ]
        )

    def summary(self, count, repos):
        small = self.compact
        w = self.width
        x = 18 if small else 27
        baseline = 106 if small else 118
        size = (49 if small else 66) - 6 * max(0, len(str(count)) - 3)
        offset = x + int(size * len(f"{count:,}") * 0.63) + (10 if small else 16)
        primary = "merged PR" if count == 1 else "merged PRs"
        secondary = f"across {repos:,} " + (
            "repository" if repos == 1 else "repositories"
        )
        parts = [
            icon(x, 14 if small else 17, 18 if small else 20, self.purple, MERGE),
            label(
                x + 26,
                28 if small else 32,
                "OPEN SOURCE CONTRIBUTIONS",
                self.purple,
                13 if small else 14,
                700,
                mono=True,
            ),
            label(
                w - x - 19,
                28 if small else 32,
                "View all",
                self.muted,
                13 if small else 14,
                500,
                True,
            ),
            icon(w - x - 15, 16 if small else 19, 15, self.muted, ARROW),
            f'<path d="M{x} {43 if small else 50}H{w - x}" stroke="{self.line}"/>',
            label(x - 2, baseline, f"{count:,}", self.ink, size, 700),
            label(
                offset,
                baseline - (21 if small else 26),
                primary,
                self.ink,
                18 if small else 22,
                650,
            ),
            label(offset, baseline - 1, secondary, self.muted, 14 if small else 16),
        ]
        # A decorative Git branch motif, independent of the statistics.
        if not small or offset < 108:
            scale = 0.43 if small else 1
            left = w - x - round(294 * scale)
            parts.append(
                f'<g transform="translate({left} {88 if small else 96}) scale({scale})" fill="none" stroke-linecap="round">'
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
        return self.svg(127 if small else 143, f"{count} {primary} {secondary}", parts)

    def project(self, project, photo):
        small = self.compact
        name = project["name"]
        count = len(project["prs"])
        number = max(project["prs"])[1]
        description = NOTES.get((name, number), project["titles"][number])
        x, y, size, tx, right = (
            (16, 19, 38, 64, 373) if small else (27, 19, 46, 90, 793)
        )
        height = 76 if small else 86
        radius = 9 if small else 11
        stars = f"{project['stars']:,}"
        merged = f"{count} PR" + ("s" if count != 1 else "")
        info = f"#{number} · {description}"
        title = f"{name} · {stars} stars · {merged} · {info}"
        font_size = 16 if small else 20
        parts = [
            f'<clipPath id="avatar"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}"/></clipPath>',
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}" fill="#fff"/>',
            f'<image clip-path="url(#avatar)" x="{x}" y="{y}" width="{size}" height="{size}" xlink:href="{photo}"/>',
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}" fill="none" stroke="{self.line}" stroke-opacity=".45"/>',
            label(
                tx,
                31 if small else 38,
                shorten(name, 25 if small else 47),
                self.ink,
                font_size,
                650,
            ),
            label(
                tx,
                54 if small else 63,
                shorten(info, 31 if small else 72),
                self.muted,
                13 if small else 15,
            ),
            icon(
                right - len(stars) * (8 if small else 10) - (19 if small else 23),
                18 if small else 22,
                15 if small else 18,
                "#d29922",
                STAR,
                "#f5bd45",
            ),
            label(
                right,
                31 if small else 37,
                stars,
                self.ink,
                14 if small else 17,
                600,
                True,
            ),
            icon(
                right - len(merged) * (7 if small else 8.5) - (18 if small else 22),
                43 if small else 49,
                14 if small else 16,
                self.purple,
                MERGE,
            ),
            label(
                right,
                55 if small else 62,
                merged,
                self.purple,
                13 if small else 14,
                600,
                True,
                True,
            ),
        ]
        return self.svg(height, title, parts, gap=8 if small else 10)
