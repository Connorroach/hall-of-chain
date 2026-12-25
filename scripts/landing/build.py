"""Build the sport pages: python3 scripts/landing/build.py  (from the repo root)
Writes nfl-trivia.html, nba-trivia.html, mlb-trivia.html and nhl-trivia.html. The game on them comes from index.html (landing.js),
so rebuild only to change the text or refresh the numbers. Every example is checked against data/<sport>.json; a wrong one stops the build."""
import html, json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
U = 'https://www.hallofchaingame.com/'
ASOF = 'December 2026'
PAGES = {
 'nfl-trivia': dict(sport='football', lg='NFL', nav='NFL trivia',
  title='NFL Trivia Game – Daily Football Player Chain | Hall of Chain',
  desc='Play a free daily NFL trivia game. Name a player who fits the clue, then keep naming players linked by team, college, number or draft. 25 seconds an answer.',
  load='The daily NFL trivia game. Name a player who fits the clue, then keep naming players who connect to your last answer. How long can your chain get?',
  h1='NFL trivia, one player at a time',
  intro=['Today’s football puzzle is at the top of this page. It opens with a team or a college, and you name anyone who fits. From there the clues come from your own answers, so knowing where a player went to school matters as much as knowing where he played.',
         'The list has {n} NFL players going back to 1920, from Hall of Famers to one-season backups. Current college players count too, but only when the clue is about a college.'],
  chain=[('played for the Packers','Charles Woodson'),('won the Heisman Trophy','Barry Sanders'),('played for the Lions','Calvin Johnson'),('went to Georgia Tech','Demaryius Thomas')],
  chainnote='Four answers, and the clues have gone from a team to an award to a team to a college. Woodson could just as easily have led to the Raiders or Michigan.',
  clues=['played wide receiver','won a Super Bowl','made a Pro Bowl','was a No. 1 overall pick','has a dad who also played in the league','ran for 15 touchdowns in a season','was "Mr. Irrelevant," the last pick of a draft'],
  days=[('went to Miami','Ray Lewis, Reggie Wayne, Michael Irvin'),('played for the Jets','Brett Favre, LaDainian Tomlinson, Don Maynard'),('went to UCLA','Troy Aikman, Jonathan Ogden, Maurice Jones-Drew'),('played for the Browns','Baker Mayfield, Joe Flacco, Lou Groza'),('played for the Packers','Aaron Rodgers, Julius Peppers, Bart Starr')],
  tips=['<b>Use journeymen to stay alive.</b> A quarterback with six teams gives the game easy team clues to pick from. A one-team star can push it to harder ones sooner.',
        '<b>Learn colleges.</b> Every other day opens with one, and they keep coming back mid-chain.',
        '<b>Old teams count.</b> Houston Oilers players also count for the Titans, because it is the same franchise.'],
  faq=[('Do rookies count?','Yes. Players from the current season are on the list.'),
       ('Does a player count for a team he barely played for?','If he was on that team’s roster in our records, he counts.'),
       ('Do coaches come up?','Yes. Some clues ask for someone who played for a certain coach, and assistant and coordinator jobs count too.')]),
 'nba-trivia': dict(sport='basketball', lg='NBA', nav='NBA trivia',
  title='NBA Trivia Game – Daily Player Connection Chain | Hall of Chain',
  desc='A free daily NBA trivia game that links players by team, college, awards and stats. Name one who fits, then keep the chain going. New puzzle every midnight.',
  load='The daily NBA trivia game. Name a player who fits the clue, then link him to the next one by team, college, award or stat. How long can your chain get?',
  h1='NBA trivia that links player to player',
  intro=['Today’s basketball puzzle is at the top of this page. Name a player who fits the opening clue, and the next clue comes from that player: a team he played for, his college, an award, or a stat line he put up.',
         'All {n} NBA players since 1946 are on the list, so a Hall of Fame center and a ten-day-contract guard both count.'],
  chain=[('played for the Raptors','Vince Carter'),('went to UNC','Michael Jordan'),('played for the Wizards','Russell Westbrook'),('had 10+ triple-doubles in a season','Nikola Jokić')],
  chainnote='Jordan is the interesting link. Most people would expect the Bulls next, but the game can pick the Wizards instead.',
  clues=['played center','won an NBA title','was an All-Star','won Sixth Man of the Year','went straight from high school to the NBA','had 10+ triple-doubles in a season','won Clutch Player of the Year'],
  days=[('went to Houston','Hakeem Olajuwon, Clyde Drexler, Elvin Hayes'),('played for the Wizards','Michael Jordan, Paul Pierce, Dwight Howard'),('went to Michigan State','Magic Johnson, Draymond Green, Zach Randolph'),('played for the Raptors','Kyle Lowry, Kawhi Leonard, Tracy McGrady'),('played for the 76ers','Allen Iverson, Wilt Chamberlain, James Harden')],
  tips=['<b>Remember the odd stops.</b> Hakeem Olajuwon finished in Toronto and Patrick Ewing in Orlando. Late-career moves are what save a chain.',
        '<b>Know who skipped college.</b> High school and overseas players never give you a college clue, so the game goes to stats and awards sooner.',
        '<b>Old teams count.</b> Seattle SuperSonics players also count for the Thunder.'],
  faq=[('Do ABA seasons count?','The player list covers the NBA and the league it grew out of, the BAA, from 1946 on.'),
       ('What stats can come up?','Season marks like 20 points a game or 10 triple-doubles, and career marks like 10,000 points.'),
       ('Does a drafted player count for the team that picked him?','The “drafted by” clue means the team that made the pick. “Played for” means he actually played there.')]),
 'mlb-trivia': dict(sport='baseball', lg='MLB', nav='MLB trivia',
  title='MLB Trivia Game – Daily Baseball Player Chain | Hall of Chain',
  desc='Free daily MLB trivia with every era of baseball. Name a player who fits the clue, then link the next one by team, manager, milestone or birthplace.',
  load='The daily MLB trivia game. Name a player who fits the clue, then link him to the next one by team, manager or milestone. How long can your chain get?',
  h1='MLB trivia from 1871 to today',
  intro=['Today’s baseball puzzle is at the top of this page. Name a player who fits the opening clue, then follow the clues your answers create, from teams and positions to managers, milestones and birthplaces.',
         'Baseball has the longest history of any sport here: {n} major leaguers, starting in 1871. Knowing one era well is enough to get going. Knowing three will take you much further.'],
  chain=[('played for the Padres','Tony Gwynn'),('had 3,000+ career hits','Ichiro Suzuki'),('played for the Mariners','Randy Johnson'),('struck out 3,000+ career batters','Nolan Ryan')],
  chainnote='The milestone clues are the tight ones. Only a few dozen players have 3,000 hits, and even fewer pitchers have 3,000 strikeouts.',
  clues=['was a pitcher','won a World Series','was an All-Star','won a Gold Glove','was a switch hitter','has a father who also played in the majors','struck out 3,000+ career batters'],
  days=[('went to California','Jeff Kent, Marcus Semien, Jackie Jensen'),('played for the Giants','Willie Mays, Barry Bonds, Randy Johnson'),('went to Miami','Ryan Braun, Alex Cora, Greg Vaughn'),('played for the Padres','Tony Gwynn, Dave Winfield, Rickey Henderson'),('played for the White Sox','Frank Thomas, Jim Thome, Tom Seaver')],
  tips=['<b>Lean on trade-deadline players.</b> Veterans who moved every summer fit a long list of team clues.',
        '<b>Know your lefties and switch hitters.</b> How a player bats and throws comes up in the middle of a chain.',
        '<b>Old teams count.</b> Montreal Expos players also count for the Nationals.'],
  faq=[('Do players from the 1800s count?','Yes. The list starts with the 1871 season, and early clubs can come up as clues.'),
       ('Do managers come up?','Yes. A clue can ask for someone who played for a certain manager.'),
       ('Do college clues come up?','Only from question 30 on. Few fans know where baseball players went to school, so those clues wait until you are deep into a chain.')]),
 'nhl-trivia': dict(sport='hockey', lg='NHL', nav='NHL trivia',
  title='NHL Trivia Game – Daily Hockey Player Chain | Hall of Chain',
  desc='A free daily NHL trivia game. Start with a team, name a player, then link the next by sweater number, birthplace, position or Stanley Cup win.',
  load='The daily NHL trivia game. Name a player who fits the clue, then link him to the next one by team, number or birthplace. How long can your chain get?',
  h1='NHL trivia for people who know their sweater numbers',
  intro=['Today’s hockey puzzle is at the top of this page. It always opens with a team. After that, expect sweater numbers, birthplaces, positions and Stanley Cup winners, all drawn from the players you name.',
         'The list has {n} NHL players going back to 1917, from the first season to this one.'],
  chain=[('played for the Oilers','Mark Messier'),('played for the Rangers','Brian Leetch'),('was born in the USA','Patrick Kane'),('played for the Blackhawks','Chris Chelios')],
  chainnote='Birthplace clues reach further than they look. The USA is a wide one, while a country like Latvia narrows the list to a few dozen names.',
  clues=['played defense','won the Stanley Cup','was a goalie','was born in the USA','played for both the Rangers and the Islanders','was born in Latvia','is a goalie who catches right'],
  days=[('played for the Panthers','Jaromir Jagr, Eric Staal, Joe Nieuwendyk'),('played for the Kraken','Mark Giordano, Jordan Eberle, Philipp Grubauer'),('played for the Oilers','Mark Messier, Paul Coffey, Corey Perry'),('played for the Predators','Steven Stamkos, Ryan O\'Reilly, Jason Arnott'),('played for the Blackhawks','Stan Mikita, Bobby Hull, Marc-Andre Fleury')],
  tips=['<b>Sort players by country.</b> Knowing a handful of Swedes, Finns and Czechs pays off quickly.',
        '<b>Remember the goalies.</b> They have clues of their own, including which hand they catch with.',
        '<b>Old teams count.</b> Quebec Nordiques players also count for the Avalanche, and Hartford Whalers for the Hurricanes.'],
  faq=[('Why are there no college clues?','We don’t have reliable college records for hockey yet, so every puzzle opens with a team.'),
       ('Do trophies like the Hart or Vezina come up?','Not yet. Stanley Cup wins do.'),
       ('Which sweater numbers count?','Any number we have on record for a player. Some early players have none listed.')]),
}
e = lambda t: html.escape(t, quote=False)
def cap(t): return t[0].upper() + t[1:]
def nice(l):  # clue wording as the game says it
    return 'Name a player who ' + l
for slug, p in PAGES.items():
    d = json.load(open(os.path.join(ROOT, 'data', p['sport'] + '.json'), encoding='utf-8'))
    P = d['players']; idx = {}
    for i, c in enumerate(d['cats']): idx.setdefault(c[1], i)
    names = {}
    for q in P: names.setdefault(q[0], set()).update(q[4])
    pros = sum(1 for q in P if not str(q[1]).startswith('College'))
    count = lambda l: sum(1 for q in P if idx[l] in q[4])
    def check(name, l): assert name in names and idx[l] in names[name], (slug, name, l)
    for l, n in p['chain']: check(n, l)
    for a, b in zip(p['chain'], p['chain'][1:]): check(a[1], b[0])  # the next clue is true of the last answer
    for l, ns in p['days']:
        for n in ns.split(', '): check(n, l)
    url = U + slug
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': url, 'url': url, 'name': p['title'], 'description': p['desc'], 'inLanguage': 'en', 'isPartOf': {'@id': U + '#website'}, 'about': {'@id': U + '#game'}},
        {'@type': 'VideoGame', '@id': U + '#game', 'name': 'Hall of Chain', 'url': U, 'gamePlatform': 'Web browser', 'applicationCategory': 'GameApplication', 'operatingSystem': 'Any', 'image': U + 'og.png',
         'offers': {'@type': 'Offer', 'name': 'Daily games', 'price': '0', 'priceCurrency': 'USD'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Hall of Chain', 'item': U}, {'@type': 'ListItem', 'position': 2, 'name': p['nav'], 'item': url}]}]}
    chain = ''.join(f'<li>{e(nice(l))}. <b>{e(n)}</b></li>\n' for l, n in p['chain'])
    clues = ''.join(f'<tr><td>{e(cap(l))}</td><td>{count(l):,}</td></tr>\n' for l in p['clues'])
    days = ''.join(f'<li><b>December {17+i}:</b> {e(nice(l))}. Answers that worked include {e(", ".join(ns.split(", ")[:-1]))} and {e(ns.split(", ")[-1])}.</li>\n' for i, (l, ns) in enumerate(p['days']))
    faq = ''.join(f'<details><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>\n' for q, a in p['faq'])
    more = ''.join(f'<li><a href="/{s}">{q["nav"]}</a></li>\n' for s, q in PAGES.items() if s != slug)
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(p['title'])}</title>
<meta name="description" content="{html.escape(p['desc'])}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#101611">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website"><meta property="og:site_name" content="Hall of Chain"><meta property="og:locale" content="en_US">
<meta property="og:title" content="{html.escape(p['title'])}"><meta property="og:description" content="{html.escape(p['desc'])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{U}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Hall of Chain, the daily sports trivia chain game">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(p['title'])}"><meta name="twitter:description" content="{html.escape(p['desc'])}"><meta name="twitter:image" content="{U}og.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script><script defer src="/_vercel/insights/script.js"></script>
<link rel="preload" href="/data/{p['sport']}.json" as="fetch" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://cdn.jsdelivr.net">
<style>
body{{margin:0;background:#0d120e;color:#f3f6f2;font:16px/1.5 Inter,system-ui,sans-serif}}
.top,#landtop{{min-height:67px}}#landtop{{box-sizing:border-box;padding:18px 16px;background:#080a09;border-bottom:3px solid #ff6a13;font-weight:800}}#landtop a{{color:#fff;text-decoration:none}}
@media(max-width:979px){{.top,#landtop{{min-height:114px}}}}@media(max-width:640px){{.top,#landtop{{min-height:104px}}}}
#main{{min-height:calc(100vh - 60px)}}.loading{{text-align:center;padding:60px 16px}}
.land{{background:#0d120e}}.about{{max-width:760px;margin:0 auto;padding:44px 16px 40px;color:#c9d1cb;font-size:15px;line-height:1.6}}
.land h1{{margin:0 0 12px;font:400 36px/1.1 'Bebas Neue',Impact,sans-serif;letter-spacing:.05em;color:#fff}}
.about h2{{margin:30px 0 8px;font:400 28px/1.1 'Bebas Neue',Impact,sans-serif;letter-spacing:.06em;color:#fff}}
.land a{{color:#ffd23f}}.land b{{color:#fff}}
.land table{{width:100%;border-collapse:collapse;margin:0 0 10px}}.land th,.land td{{text-align:left;padding:8px 6px;border-bottom:1px solid rgba(255,255,255,.14)}}.land th{{color:#fff}}.land th:last-child,.land td:last-child{{text-align:right;white-space:nowrap}}
.about details{{border-top:1px solid rgba(255,255,255,.14)}}.about summary{{cursor:pointer;padding:12px 0}}.about summary h3{{display:inline;margin:0;font:700 15px/1.4 Inter,system-ui,sans-serif;color:#fff}}
</style>
</head>
<body data-s="{p['sport']}" data-sport="{p['sport']}">
<div id="landtop"><a href="/">Hall of Chain</a></div>
<main id="main"><div class="loading"><p style="max-width:560px;margin:0 auto 12px;font-size:18px">{e(p['load'])}</p><p>Loading today’s {p['lg']} puzzle…</p><noscript><p>The game needs JavaScript. You can still read how it works below.</p></noscript></div></main>
<div class="land"><section class="about">
<h1>{e(p['h1'])}</h1>
''' + ''.join(f'<p>{e(t.format(n=f"{pros:,}"))}</p>\n' for t in p['intro']) + f'''<h2>A sample {p['lg']} chain</h2>
<ol>
{chain}</ol>
<p>{e(p['chainnote'])}</p>
<h2>How hard the clues get</h2>
<p>Early clues can fit thousands of players. Later ones can fit a few dozen or fewer. These are real clues, with how many players in our list fit each one as of {ASOF}.</p>
<table><thead><tr><th>Clue</th><th>Players who fit</th></tr></thead><tbody>
{clues}</tbody></table>
<h2>Recent opening clues</h2>
<ul>
{days}</ul>
<h2>Tips for a longer chain</h2>
<ul>
''' + ''.join(f'<li>{t}</li>\n' for t in p['tips']) + f'''</ul>
<h2>{p['lg']} questions</h2>
{faq}<h2>More daily games</h2>
<ul>
{more}<li><a href="/">All subjects, full rules and FAQ</a></li>
</ul>
</section></div>
<script src="/landing.js"></script>
</body>
</html>
'''
    open(os.path.join(ROOT, slug + '.html'), 'w', encoding='utf-8').write(page); print(slug, len(page), f'{pros:,} players', [count(l) for l in p['clues']])
