#!/bin/sh
# Promo-day famous-answer pass (2026-12-20 evening). Run from the repo root on a clean data/ folder. Idempotent.
set -e
V=scripts/verify
python3 $V/college_coaches_nba.py .                       # + hand list of college coaches the tenure rule missed
python3 $V/merge_dupes.py . football --nick               # Mike/Michael Vick, Matt/Matthew Judon... into one player
python3 $V/fixes/2026-12-20-movies-hand.py .              # 57 famous movies the data lacked
python3 $V/apply_fixes.py . $V/fixes/2026-12-20b.txt      # hand fixes + aliases
python3 $V/nfl_seasons_1970_98.py .                       # 1970-98 season stats (Payton 1,000 yards, Marino 4,000...)
