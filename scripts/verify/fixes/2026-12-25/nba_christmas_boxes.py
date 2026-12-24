"""Step 1 for basketball.txt: Christmas Day box scores (hoopR). Needs pandas + pyarrow; writes /tmp/nba_xmas.csv. Then run nba_christmas.py."""
import pandas as pd, os, subprocess, json
rows=[]
for y in range(2002,2028):
    f=f'/tmp/x/s{y}.parquet'
    if not os.path.exists(f): subprocess.run(['curl','-sL','-m','90','-o',f,f'https://raw.githubusercontent.com/sportsdataverse/hoopR-nba-data/main/nba/player_box/parquet/player_box_{y}.parquet'])
    try: d=pd.read_parquet(f)
    except Exception as e: print(y,'ERR',e); continue
    if y==2002: print(list(d.columns))
    x=d[d.game_date.astype(str).str.endswith('12-25')]
    m=pd.to_numeric(x.minutes,errors='coerce').fillna(0); x=x[m>0]
    print(y,d.game_date.astype(str).min(),d.game_date.astype(str).max(),len(x),x.game_id.nunique(),sorted(x.team_abbreviation.unique()))
    rows.append(x[['game_date','athlete_display_name','team_name','athlete_position_abbreviation']].assign(season=y))
pd.concat(rows).to_csv('/tmp/nba_xmas.csv',index=False)
