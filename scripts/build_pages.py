"""Build the GitHub Pages bundle with the same Python CPU as the local server."""
from pathlib import Path
from shutil import copyfile
import sys
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
output = Path(sys.argv[1])
output.mkdir(parents=True, exist_ok=True)
html = (root / "web/index.html").read_text(encoding="utf-8-sig")
html = html.replace('href="/style.css"', 'href="./style.css"')
html = html.replace('<script defer src="/app.js">', '<script defer src="./pages-client.js"></script>\n    <script defer src="./app.js">')
(output / "index.html").write_text(html, encoding="utf-8")
for filename in ("app.js", "style.css", "pages-client.js", "pages-worker.js"):
    copyfile(root / "web" / filename, output / filename)
with ZipFile(output / "coretrace.zip", "w", ZIP_DEFLATED) as archive:
    for path in [root / "cpu.py", root / "simulation.py",
                 *sorted((root / "dualcore").glob("*.py")),
                 *sorted((root / "performance").glob("*.py"))]:
        archive.write(path, path.relative_to(root).as_posix())
