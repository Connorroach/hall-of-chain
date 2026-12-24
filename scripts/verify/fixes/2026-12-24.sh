#!/bin/sh
# Daily check for 2026-12-24 and 2026-12-25. Run from the repo root, in this order; then update the SP sizes in index.html.
set -e
python3 scripts/verify/fixes/2026-12-24-movies-hand.py .
python3 scripts/verify/apply_fixes.py . scripts/verify/fixes/2026-12-24.txt
python3 scripts/verify/fixes/2026-12-24-structure.py .
python3 scripts/verify/fixes/2026-12-22-merge.py .   # combined animal questions follow the new answers
