#!/bin/sh
# Daily check for 2027-01-02 and 2027-01-03. Run from the repo root, in this order; then update the SP sizes in index.html.
# (Roster refresh first: scripts/update_current.py, then assistant_coaches.py and nfl_facts.py.)
set -e
python3 scripts/verify/fixes/2027-01-02-structure.py .
python3 scripts/verify/apply_fixes.py . scripts/verify/fixes/2027-01-02.txt
