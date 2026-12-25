"""Facts scripts/update_current.py can't reach (Connor 2026-12-25: every player's questions and stats up to date). Safe to re-run.
Usage: python3 scripts/verify/fixes/2026-12-25-current.py <repo>, then set the SP sizes in index.html.
- 8+ seasons with one franchise that changed its name (franchise rule): Oilers/Titans, Nationals/76ers, SuperSonics/Thunder,
  Nordiques/Avalanche, Thrashers/Jets, Indians/Guardians. At least 8 seasons each (nflverse rosters for football).
- Other names and numbers for two players from the end of the 2025-26 NBA season (hoopR box scores)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..'), os.path.join(HERE, '..')]
from update_current import Sport
repo = sys.argv[1]; ONE = 'spent 8+ seasons and his whole career with one team'
for sport, names in {
    'football': [('Brad Hopkins', 1993), ('Bruce Matthews', 1983), ('Erik Norgard', 1990), ('Steve Jackson', 1991)],
    'basketball': [('Al Bianchi', 1956), ('Dolph Schayes', 1949), ('Hal Greer', 1958), ('Nick Collison', 2004)],
    'hockey': [('Bryan Little', 2007), ('Jim Slater', 2005), ('Joe Sakic', 1988), ('Toby Enstrom', 2007)],
    'baseball': [('Jose Ramirez', 2013)]}.items():
    s = Sport(repo, sport, 2025 if sport == 'basketball' else 2026)
    for n, y in names:
        m = [p for p in s.d['players'] if p[0] == n and not str(p[1]).startswith('College') and s.years(p)[0] == y]; assert len(m) == 1, (n, m)
        s.add(m[0], ONE)
    if sport == 'basketball':
        for n, other, num in [('Tre Scott', 'Trevon Scott', 13), ('Adama-Alpha Bal', 'Adama Bal', 72)]:
            p = next(p for p in s.d['players'] if p[0] == n); s.add(p, f'wore #{num}')
            if len(p) == 5: p.append(other); print('basketball also known as', n, '=', other)
    s.save(False)
