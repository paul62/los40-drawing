#!/usr/bin/env python3
"""Build the editable LOS-40 SVG and its PNG preview using local source files."""
from pathlib import Path
import argparse
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--svg-only', action='store_true', help='Skip the Inkscape PNG render.')
args = parser.parse_args()

for script in ['layout.py', 'pipe_gaps.py', 'export_svg.py']:
    subprocess.run([sys.executable, str(ROOT / 'src' / script)], check=True, cwd=ROOT)

if not args.svg_only:
    inkscape = shutil.which('inkscape')
    if not inkscape:
        parser.exit(1, 'SVG создан. Для PNG установите Inkscape или используйте --svg-only.\n')
    subprocess.run([
        inkscape, str(ROOT / 'output/LOS40_editable.svg'),
        '--export-type=png',
        '--export-filename=' + str(ROOT / 'output/LOS40_preview.png'),
    ], check=True, cwd=ROOT)

print('Готово: ' + str(ROOT / 'output'))
