#!/bin/sh
# Daily check for 2027-01-01 and 2027-01-02. Run from the repo root, in this order; then update the SP sizes in index.html and rebuild Seven Straight.
# (Roster refresh first: scripts/update_current.py, then assistant_coaches.py.)
set -e
python3 scripts/verify/fixes/2027-01-01-coaches.py .
python3 scripts/verify/nfl_facts.py .
python3 scripts/verify/apply_fixes.py . scripts/verify/fixes/2027-01-01.txt
python3 scripts/verify/fixes/2027-01-01-structure.py .
