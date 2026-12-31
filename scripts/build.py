#!/usr/bin/env python3
"""Extend the original V1.7.3 HTML; retain every article byte-for-byte."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
baseline = (ROOT / '_ref/baseline/EDU_RADAR_V1.7.3.html').read_text()
rows = re.search(r'<section id="rows">(.*?)</section>', baseline, re.S).group(1)
assert len(re.findall(r'<article\b', rows)) == 710
shell = (ROOT / 'src/shell.html').read_text()
for key, value in {
    'STYLES': (ROOT / 'src/styles.css').read_text(),
    'CORE': (ROOT / 'src/core.js').read_text(),
    'APP': (ROOT / 'src/app.js').read_text(),
    'CONTROLS': (ROOT / 'src/legacy-controls.html').read_text(),
    'NOTES': (ROOT / 'src/legacy-notes.html').read_text(),
    'ROWS': rows,
}.items():
    shell = shell.replace('/* ' + key + ' */', value)
(ROOT / 'public/index.html').write_text(shell)
(ROOT / 'docs').mkdir(exist_ok=True)
(ROOT / 'docs/index.html').write_text(shell)
(ROOT / 'docs/.nojekyll').touch()
(ROOT / 'EDU_RADAR_V1.7.5.html').write_text(shell)
print('Built V1.7.5: 710 original records, standalone HTML, no runtime dependencies.')
