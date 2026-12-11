"""Converte un capitolo Markdown in PDF (HTML + MathJax -> Edge headless).

Uso:  python md2pdf.py ../01_Intro_e_Assembly_x86.md   (il PDF viene creato accanto al .md)
"""
import sys, os, re, subprocess, tempfile, pathlib
import markdown

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: 'Segoe UI', Calibri, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1d1d1f; }
h1 { font-size: 22pt; color: #0b3d63; border-bottom: 3px solid #0b3d63; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 15pt; color: #0b3d63; border-bottom: 1px solid #c9d6e2; padding-bottom: 3px; margin-top: 22px; page-break-after: avoid; }
h3 { font-size: 12.5pt; color: #1f5f8b; margin-top: 16px; page-break-after: avoid; }
h4 { font-size: 11pt; color: #333; page-break-after: avoid; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 9.5pt; background: #f2f4f7; padding: 1px 4px; border-radius: 3px; }
pre { background: #f5f7fa; border: 1px solid #dde3ea; border-left: 4px solid #1f5f8b; padding: 8px 10px; border-radius: 4px; overflow-x: hidden; white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9.5pt; page-break-inside: avoid; }
th, td { border: 1px solid #c9d6e2; padding: 5px 7px; vertical-align: top; text-align: left; }
th { background: #e8eff6; }
tr:nth-child(even) td { background: #fafbfd; }
blockquote { margin: 12px 0; padding: 8px 12px; background: #fff8e1; border-left: 5px solid #f2b705; border-radius: 4px; page-break-inside: avoid; }
blockquote p { margin: 4px 0; }
.admonition { margin: 12px 0; padding: 8px 12px; border-radius: 4px; page-break-inside: avoid; }
.admonition-title { font-weight: bold; margin: 0 0 4px 0; }
.admonition.semplice { background: #e9f7ef; border-left: 5px solid #2e9e5b; }
.admonition.esame { background: #fdecea; border-left: 5px solid #d64541; }
.admonition.esempio { background: #eef3fb; border-left: 5px solid #3a6fc4; }
.admonition.nota { background: #f4f0fa; border-left: 5px solid #7a52b3; }
hr { border: none; border-top: 1px solid #c9d6e2; margin: 18px 0; }
.footer-src { font-size: 8.5pt; color: #777; }
"""

TEMPLATE = """<!doctype html><html lang="it"><head><meta charset="utf-8"><title>{title}</title>
<style>{css}</style>
<script>window.MathJax = {{ tex: {{ inlineMath: [['\\\\(','\\\\)']], displayMath: [['\\\\[','\\\\]']] }}, svg: {{ fontCache: 'global' }} }};</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>
</head><body>{body}</body></html>"""


LIST_RE = re.compile(r"^( +)([-*+]|\d+\.) ")


def normalize_lists(text: str) -> str:
    """python-markdown vuole 4 spazi per i sotto-elenchi: converte 2/3 -> 4 e 5/6 -> 8."""
    out, fence = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else LIST_RE.match(line)
        if m:
            n = len(m.group(1))
            n = {2: 4, 3: 4, 5: 8, 6: 8, 7: 8}.get(n, n)
            line = " " * n + line.lstrip(" ")
        out.append(line)
    return "\n".join(out)


def convert(md_path: pathlib.Path) -> pathlib.Path:
    text = normalize_lists(md_path.read_text(encoding="utf-8"))
    body = markdown.markdown(
        text,
        extensions=["tables", "pymdownx.superfences", "admonition", "sane_lists", "toc",
                    "pymdownx.arithmatex", "pymdownx.tilde", "attr_list"],
        extension_configs={"pymdownx.arithmatex": {"generic": True}},
    )
    title = text.splitlines()[0].lstrip("# ").strip()
    html = TEMPLATE.format(title=title, css=CSS, body=body)
    pdf = md_path.with_suffix(".pdf")
    with tempfile.TemporaryDirectory() as td:
        h = pathlib.Path(td) / "page.html"
        h.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=15000", f"--user-data-dir={td}\\prof",
                        f"--print-to-pdf={pdf}", h.as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return pdf


if __name__ == "__main__":
    for a in sys.argv[1:]:
        p = convert(pathlib.Path(a).resolve())
        print(f"OK -> {p} ({p.stat().st_size // 1024} KB)")
