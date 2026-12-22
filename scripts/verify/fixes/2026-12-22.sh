#!/bin/sh
# Daily check for 2026-12-22 and 2026-12-23. Run from the repo root, in this order; then update the SP sizes in index.html.
set -e
python3 scripts/verify/fixes/2026-12-22-merge.py .
python3 scripts/verify/fixes/2026-12-22-movies-hand.py .
python3 scripts/verify/apply_fixes.py . scripts/verify/fixes/2026-12-22.txt
python3 scripts/verify/fixes/2026-12-22-merge.py .   # again: combined animal questions follow the new answers
