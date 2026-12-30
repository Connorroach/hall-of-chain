#!/bin/sh
# Daily check for 2026-12-30 and 2026-12-31. Run from the repo root, in this order; then update the SP sizes in index.html.
# (Roster refresh first: scripts/update_current.py, 2026-12-22-nfl-names.py, assistant_coaches.py.)
set -e
python3 scripts/verify/apply_fixes.py . scripts/verify/fixes/2026-12-30.txt
python3 scripts/verify/fixes/2026-12-28-structure.py .
python3 scripts/verify/fixes/2026-12-24-structure.py .
python3 scripts/verify/fixes/2026-12-22-merge.py .
