#!/bin/sh
# Downloads everything the builders read into /tmp/journeyman (about 600 MB). Needs curl, pandas, pyarrow and pylahman.
D=$(dirname "$(readlink -f "$0")"); Y=${1:-2026}; mkdir -p /tmp/journeyman/nfl /tmp/journeyman/nba /tmp/journeyman/soc; cd /tmp/journeyman/nfl
N=https://github.com/nflverse/nflverse-data/releases/download
{ for y in $(seq 1999 $Y); do echo "stats_player stats_player_week_$y.csv"; [ $y -ge 2012 ] && echo "snap_counts snap_counts_$y.csv"; [ $y -ge 2002 ] && echo "weekly_rosters roster_weekly_$y.csv"; done; echo "players players.csv"; } |
  xargs -P 8 -L 1 sh -c 'curl -sfL -m 100 -o $1 '$N'/$0/$1 || echo FAIL $1'
cd ../nba; H=https://raw.githubusercontent.com/sportsdataverse/hoopR-nba-data/main/nba
seq 2002 $((Y+1)) | xargs -P 6 -I{} sh -c 'curl -sfL -m 90 -o box_{}.parquet '$H'/player_box/parquet/player_box_{}.parquet || echo FAIL {}'
curl -sfL -o ros.parquet $H/rosters/parquet/rosters_$((Y+1)).parquet
mkdir -p ../nflr; seq 1950 2001 | xargs -P 8 -I{} curl -sfL -m 60 -o ../nflr/r{}.csv $N/rosters/roster_{}.csv # only for legends.py
python3 "$D/nhl_fetch.py"; python3 "$D/soccer_fetch.py"
