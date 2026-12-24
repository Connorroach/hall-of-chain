# Fetch the Wikipedia draft pages slowly (rate limits), then parse and apply
mkdir -p /tmp/drafts; for y in $(seq 1936 1973); do t=${y}_NFL_draft; [ $y -ge 1967 ] && [ $y -le 1969 ] && t="${y}_NFL/AFL_draft"; curl -s -A "HallOfChainData/1.0" "https://en.wikipedia.org/w/index.php?title=$t&action=raw" -o /tmp/drafts/${y}_NFL.txt; sleep 15; done
for y in $(seq 1960 1966); do curl -s -A "HallOfChainData/1.0" "https://en.wikipedia.org/w/index.php?title=${y}_American_Football_League_draft&action=raw" -o /tmp/drafts/${y}_AFL.txt; sleep 15; done
# pages under 5 KB are rate-limit errors: fetch them again
python3 scripts/verify/fixes/old_drafts_parse.py && python3 scripts/verify/fixes/2026-12-24-old-drafts.py . /tmp/dp/picks.json --write
