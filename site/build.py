"""Build the static site from guide/en.md and guide/es.md.

Usage: pip install markdown && python site/build.py
"""
import html
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "site/public"
REPO = "https://github.com/LargoLujan/claude-code-for-fabric"
TEXT = {
    "en": dict(other="es", other_name="Español", home="/", other_home="/es/", start="Start with step 1", code="See the code", copy="Copy", copied="Copied", nav="Steps",
               pic=["Claude", "asks you first", "Development", "Production", "Rules", "Permissions", "Guard", "Review"],
               alt="Claude changes the development workspace, asking first. Three locks, rules, permissions and a guard, keep it out of production, which only changes after a person reviews the work.",
               foot="Made by Manuel Luján. MIT license. Not affiliated with Microsoft or Anthropic."),
    "es": dict(other="en", other_name="English", home="/es/", other_home="/", start="Empezar por el paso 1", code="Ver el código", copy="Copiar", copied="Copiado", nav="Pasos",
               pic=["Claude", "pregunta antes", "Desarrollo", "Producción", "Normas", "Permisos", "Guardián", "Revisión"],
               alt="Claude cambia el workspace de desarrollo y pregunta antes. Tres cierres, normas, permisos y un guardián, lo dejan fuera de producción, que solo cambia cuando una persona revisa el trabajo.",
               foot="Hecho por Manuel Luján. Licencia MIT. Sin relación con Microsoft ni Anthropic."),
}


def books(x, y, width, colors):
    """A shelf of books: position and size repeat in a fixed pattern."""
    shapes, left, n = [], x, 0
    while left + 12 < x + width:
        wide, tall = (12, 17, 10, 14, 20)[n % 5], (40, 34, 44, 30, 38, 42)[n % 6]
        shapes.append(f'<rect x="{left}" y="{y - tall}" width="{wide}" height="{tall}" fill="{colors[n % len(colors)]}"/>')
        left, n = left + wide + 3, n + 1
    return "".join(shapes)


def picture(t):
    claude, asks, dev, prod, rules, permissions, guard, review = t["pic"]
    lock = lambda y, name: f'<rect x="16" y="{y}" width="196" height="46" rx="4" class="k"/><path d="M34 {y + 22}v-5a7 7 0 0 1 14 0v5" class="o"/><rect x="31" y="{y + 21}" width="20" height="15" rx="2" class="p"/><text x="64" y="{y + 30}" class="w">{name}</text>'
    case = lambda y, kind, name, text: f'<rect x="276" y="{y}" width="188" height="176" rx="4" class="{kind}"/><text x="292" y="{y + 31}" class="{text}">{name}</text><path d="M288 {y + 100}h164M288 {y + 160}h164" class="s {text}"/>'
    return f'''<svg viewBox="0 0 480 500" role="img" aria-label="{html.escape(t["alt"])}">
<rect x="16" y="16" width="196" height="92" rx="4" class="p"/><text x="34" y="56" class="b">{claude}</text><text x="34" y="84" class="t">{asks}</text>
<path d="M212 62h52m-12-9 12 9-12 9" class="l"/>
{case(16, "v", dev, "t")}{books(292, 114, 150, ["#111", "#00a86b", "#ffd6e0"])}{books(292, 174, 96, ["#00a86b", "#111", "#ffd6e0"])}
<path d="M114 108v34" class="l"/>{lock(142, rules)}{lock(198, permissions)}{lock(254, guard)}
<path d="M114 300v96h96" class="l d"/><path d="m222 384 24 24m0-24-24 24" class="l"/>
<path d="M370 192v104m-9-12 9 12 9-12" class="l"/><rect x="310" y="222" width="120" height="38" rx="19" class="p"/><text x="370" y="247" text-anchor="middle" class="t">{review}</text>
{case(308, "k", prod, "w")}{books(292, 406, 156, ["#fff", "#ffd6e0", "#00a86b"])}{books(292, 466, 156, ["#ffd6e0", "#fff", "#00a86b"])}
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
    first = re.sub(r"\s+", " ", intro).strip()
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(first)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(first)}">
<meta property="og:type" content="article">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<header class="band hero"><div class="row">
<div><p class="top"><a href="{REPO}">GitHub</a><a href="{up}{"es/" if lang == "en" else ""}index.html" lang="{t["other"]}">{t["other_name"]}</a></p>
<h1>{html.escape(title)}</h1><p class="intro">{html.escape(first)}</p>
<p class="go"><a class="main" href="#step-1">{t["start"]}</a><a href="{REPO}">{t["code"]}</a></p></div>
<figure>{picture(t)}</figure></div></header>
<nav class="scroll" aria-label="{t["nav"]}">{"".join(nav)}</nav>
<main>{"".join(sections)}</main>
<footer class="band"><p>{t["foot"]}</p></footer>
<script>
{{
  for (const c of document.querySelectorAll('.stack td')) c.dataset.l = c.closest('table').rows[0].cells[c.cellIndex].textContent;
  for (const pre of document.querySelectorAll('pre')) {{
    const box = document.createElement('div'), b = document.createElement('button');
    box.className = 'code'; b.type = 'button'; b.textContent = '{t["copy"]}';
    pre.before(box); box.append(pre, b); pre.tabIndex = 0;
    b.onclick = async () => {{ await navigator.clipboard.writeText(pre.innerText.trimEnd()); b.textContent = '{t["copied"]}'; setTimeout(() => b.textContent = '{t["copy"]}', 1600); }};
  }}
}}
</script>
</body>
</html>
'''


if __name__ == "__main__":
    (OUT / "es").mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(page("en"), encoding="utf-8", newline="\n")
    (OUT / "es/index.html").write_text(page("es"), encoding="utf-8", newline="\n")
    print("Built", OUT)
