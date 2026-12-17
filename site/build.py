"""Build the static site and the README pictures from guide/en.md and guide/es.md.

Usage: pip install markdown && python site/build.py
"""
import html
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "site/public"
REPO = "https://github.com/LargoLujan/claude-code-for-fabric"
AUTHOR = "https://manuellujanvilchez.onrender.com/"
WEB = AUTHOR + "claude-code-fabric/"  # where site/public is published
# The videos live next to the published site, in videos/, so that cloning this repository stays small
YOUTUBE = {"en": "https://youtu.be/p4UhOStCVsI", "es": "https://youtu.be/5Cag3zm50Ak"}
# Only its own files: no inline scripts or styles, no other servers
POLICY = "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'"
GREEN, AMBER, BLUE, ROSE, LINE, SOFT = "#3ddc97", "#ffcc4d", "#7cb8ff", "#ff8fa3", "#4a5f96", "#b8c3dc"
TEXT = {
    "en": dict(start="Start with step 1", code="See the code", copy="Copy", copied="Copied", nav="Steps", author="Website of Manuel Luján Vílchez", language="Language",
               pic=["Claude", "asks you first", "Development", "Production", "Rules", "Permissions", "Guard", "Review"],
               video="Watch it first", length="Three and a half minutes, from installing the tools to reviewing a change. The voice is mine, generated with AI.", youtube="Watch it on YouTube",
               alt="Claude changes the development workspace, asking first. Three locks, rules, permissions and a guard, keep it out of production, which only changes after a person reviews the work.",
               foot="Made by", rights="MIT license, except the pixel art and the pixel font. Not affiliated with Microsoft or Anthropic."),
    "es": dict(start="Empezar por el paso 1", code="Ver el código", copy="Copiar", copied="Copiado", nav="Pasos", author="Web de Manuel Luján Vílchez", language="Idioma",
               pic=["Claude", "pregunta antes", "Desarrollo", "Producción", "Normas", "Permisos", "Guardián", "Revisión"],
               video="Míralo en vídeo", length="Tres minutos y medio, desde instalar las herramientas hasta revisar un cambio. La voz es la mía, generada con IA.", youtube="Verlo en YouTube",
               alt="Claude cambia el workspace de desarrollo y pregunta antes. Tres cierres, normas, permisos y un guardián, lo dejan fuera de producción, que solo cambia cuando una persona revisa el trabajo.",
               foot="Hecho por", rights="Licencia MIT, salvo el pixel art y la letra pixel. Sin relación con Microsoft ni Anthropic."),
}
LOCK = ["..###..", ".#...#.", ".#...#.", "#######", "###.###", "###.###", "#######"]
CROSS = ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"]
RIGHT, DOWN = ["#..", "##.", "###", "##.", "#.."], ["#####", ".###.", "..#.."]
PICTURE_CSS = 'text{font:600 19px "Segoe UI",system-ui,sans-serif;fill:#e9eef8}.b{font-size:30px;font-weight:700}.g,.b{fill:#06281a}.a{fill:#1b1300}'


def rect(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'


def glyph(rows, x, y, size, color):
    """Pixel icon: one square for each #."""
    return "".join(rect(x + c * size, y + r * size, size, size, color) for r, row in enumerate(rows) for c, cell in enumerate(row) if cell == "#")


def frame(x, y, w, h, fill, line):
    """Panel with stepped corners."""
    def shape(i, color):
        a, b, c, d, n = x + i, y + i, x + w - i, y + h - i, 5
        return f'<path d="M{a + n} {b}H{c - n}V{b + n}H{c}V{d - n}H{c - n}V{d}H{a + n}V{d - n}H{a}V{b + n}H{a + n}Z" fill="{color}"/>'
    return shape(0, line) + shape(2.5, fill)


def shelf(x, y, width, full=1):
    """Blocks on a board: position and size repeat in a fixed pattern."""
    shapes, left, n = [rect(x, y, width, 4, LINE)], x + 4, 0
    while left + 12 < x + width * full:
        wide, tall = (12, 17, 10, 14, 20)[n % 5], (40, 34, 44, 30, 38, 42)[n % 6]
        wide = min(wide, x + width - left)
        shapes.append(rect(left, y - tall, wide, tall, (GREEN, AMBER, BLUE)[n % 3]))
        left, n = left + wide + 3, n + 1
    return "".join(shapes)


def picture(t, attributes='viewBox="0 0 480 500"', style=""):
    claude, asks, dev, prod, rules, permissions, guard, review = t["pic"]
    lock = lambda y, name: frame(16, y, 196, 46, "#1b2542", LINE) + glyph(LOCK, 32, y + 12, 3, AMBER) + f'<text x="66" y="{y + 30}">{name}</text>'
    case = lambda y, name, line, full: frame(276, y, 188, 176, "#141c33", line) + f'<text x="292" y="{y + 31}">{name}</text>' + shelf(292, y + 98, 156) + shelf(292, y + 158, 156, full)
    dots = "".join(rect(112, 306 + v, 4, 4, ROSE) for v in range(0, 91, 13)) + "".join(rect(127 + v, 394, 4, 4, ROSE) for v in range(0, 79, 13))
    return f'''<svg {attributes} role="img" aria-label="{html.escape(t["alt"])}">{style}
{rect(16, 16, 196, 92, GREEN)}<text x="34" y="56" class="b">{claude}</text><text x="34" y="86" class="g">{asks}</text>
{rect(212, 60, 44, 4, SOFT)}{glyph(RIGHT, 256, 49.5, 5, SOFT)}{rect(112, 108, 4, 34, SOFT)}
{case(16, dev, GREEN, .6)}
{lock(142, rules)}{lock(198, permissions)}{lock(254, guard)}
{dots}{glyph(CROSS, 222, 383.5, 5, ROSE)}
{rect(368, 192, 4, 98, SOFT)}{glyph(DOWN, 357.5, 290, 5, SOFT)}{rect(310, 224, 120, 38, AMBER)}<text x="370" y="249" text-anchor="middle" class="a">{review}</text>
{case(308, prod, AMBER, 1)}
</svg>'''


def page(lang):
    t = TEXT[lang]
    source = (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8")
    title, rest = re.match(r"# (.+?)\n\n(.*)", source, re.S).groups()
    intro, body = rest.split("\n## ", 1)
    nav, sections = [], []
    for number, part in enumerate(body.split("\n## ")):
        heading, text = part.split("\n", 1)
        step = re.match(r"(\d+)\. (.+)", heading)
        anchor = f"step-{step[1]}" if step else f"part-{number}"
        content = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        content = content.replace("<table>", '<table class="stack">')
        name = step[2] if step else heading
        nav.append(f'<a href="#{anchor}">{step[1] + " · " if step else ""}{html.escape(name)}</a>')
        sections.append(f'<section id="{anchor}" class="band"><div class="row"><h2>{f"<b>{step[1]}</b>" if step else ""}<span>{html.escape(name)}</span></h2><div class="text">{content}</div></div></section>')
    up = "" if lang == "en" else "../"
    other = f'{up}{"es/" if lang == "en" else ""}index.html'
    here = ' aria-current="true"'
    languages = "".join(f'<a lang="{code}" href="{"#top" if code == lang else other}"{here if code == lang else ""}>{code.upper()}</a>' for code in ("es", "en"))
    media = f"{up}../videos/claude-code-for-fabric-{lang}"
    video = f'''<div class="band video"><div class="row"><div><h2><span>{t["video"]}</span></h2><p>{t["length"]}</p>{f'<p><a href="{YOUTUBE[lang]}">{t["youtube"]}</a></p>' if YOUTUBE[lang] else ""}</div>
<video controls playsinline preload="none" width="1920" height="1080" poster="{up}art/video-{lang}.webp"><source src="{media}.mp4" type="video/mp4"><track kind="captions" srclang="{lang}" label="{"English" if lang == "en" else "Español"}" src="{media}.vtt"></video></div></div>
'''
    first = re.sub(r"\s+", " ", intro).strip()
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{POLICY}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(first)}">
<meta name="author" content="Manuel Luján Vílchez">
<link rel="canonical" href="{WEB}{"es/" if lang == "es" else ""}">
<link rel="alternate" hreflang="en" href="{WEB}">
<link rel="alternate" hreflang="es" href="{WEB}es/">
<meta name="theme-color" content="#0b1020">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(first)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{WEB}{"es/" if lang == "es" else ""}">
<meta property="og:image" content="{WEB}art/cover-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}art/icon.png" type="image/png">
<link rel="preload" href="{up}fonts/pixel.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{up}style.css">
</head>
<body id="top" data-copy="{t["copy"]}" data-copied="{t["copied"]}">
<div class="progress" aria-hidden="true"><span></span></div>
<header class="bar"><a class="brand" href="{AUTHOR}" aria-label="{t["author"]}"><img src="{up}art/icon.png" alt="" width="28" height="28">MLV</a>
<nav aria-label="{t["nav"]}">{"".join(nav)}</nav>
<div class="lang" role="group" aria-label="{t["language"]}">{languages}</div></header>
<div class="band hero"><canvas id="scene" width="480" height="270" aria-hidden="true"></canvas><div class="row">
<div><h1>{html.escape(title)}</h1><p class="intro">{html.escape(first)}</p>
<p class="go"><a class="main" href="#step-1">{t["start"]}</a><a href="{REPO}">{t["code"]}</a></p>
<div class="desk" aria-hidden="true"><img src="{up}art/desk.webp" alt=""></div></div>
<figure>{picture(t)}</figure></div></div>
{video}<main>{"".join(sections)}</main>
<footer class="band"><p>{t["foot"]} <a href="{AUTHOR}">Manuel Luján Vílchez</a>. {t["rights"]}</p></footer>
<script src="{up}art/scene-data.js"></script>
<script src="{up}art/scene.js"></script>
<script src="{up}guide.js"></script>
</body>
</html>
'''


if __name__ == "__main__":
    (OUT / "es").mkdir(parents=True, exist_ok=True)
    for lang, path in (("en", "index.html"), ("es", "es/index.html")):
        (OUT / path).write_text(page(lang), encoding="utf-8", newline="\n")
        svg = picture(TEXT[lang], 'xmlns="http://www.w3.org/2000/svg" width="560" height="560" viewBox="-40 -30 560 560"', f"<style>{PICTURE_CSS}</style>" + rect(-40, -30, 560, 560, "#0b1020"))
        (ROOT / f"images/overview-{lang}.svg").write_text(svg + "\n", encoding="utf-8", newline="\n")
    print("Built", OUT)
