// Journeyman: guess the player from their career path. One puzzle a day per sport, four rounds, one player per round.
// Data: data/journeyman/<sport>.json, built by scripts/journeyman (README there), and <sport>-more.json with everyone else you can name. p = players [name, position, path, other name], r = four lists of [player, hint].
{
const $=i=>document.getElementById(i),MAX=4,START=new Date(2026,11,27);
const SPORT={football:'Football',basketball:'Basketball',baseball:'Baseball',hockey:'Hockey',soccer:'Soccer'},KEYS=Object.keys(SPORT);
const NOTE={football:'A team counts if the player got into a regular-season game for it. Players entered the NFL in 1970 or later.',
basketball:'A team counts if the player got into a regular-season game for it. Years are seasons, so after a mid-season trade both teams share a year. Players entered the league in 1970 or later.',
baseball:'A team counts if the player got into a game for it. Players reached the majors in 1965 or later.',
hockey:'A team counts if the player got into a regular-season game for it. Years are seasons, so after a mid-season trade both teams share a year. Players entered the NHL in 1971 or later.',
soccer:'Senior clubs only, in the order the player joined them. Loans are marked. Reserve and national teams are left out.'};
// name, main color, trim, accent (facemask, brim, stripes), lettering, letters if they differ from the code
const TEAM={football:{ARI:['Cardinals','#fff','#97233f','#8a8d8f','#97233f'],ATL:['Falcons','#17171a','#a71930','#17171a','#fff'],BAL:['Ravens','#1a1433','#9e7c0c','#1a1433','#fff'],BUF:['Bills','#fff','#c60c30','#00338d','#00338d'],CAR:['Panthers','#b4babd','#101820','#101820','#0076b6'],CHI:['Bears','#0b162a','#c83803','#0b162a','#ff7a3d'],CIN:['Bengals','#fb4f14','#111','#111','#111'],CLE:['Browns','#ff3c00','#311d00','#5b4a3f','#fff'],DAL:['Cowboys','#b9c1c9','#003594','#8a9299','#003594'],DEN:['Broncos','#0a2343','#fb4f14','#0a2343','#fff'],DET:['Lions','#aeb7bd','#0076b6','#0076b6','#005a8b'],GB:['Packers','#ffb612','#203731','#203731','#203731'],HOU:['Texans','#03202f','#a71930','#a71930','#fff'],IND:['Colts','#fff','#003b7b','#8a9299','#003b7b'],JAX:['Jaguars','#111417','#d7a22a','#111417','#2fb4c2'],KC:['Chiefs','#d3122f','#ffb81c','#f4f4f4','#fff'],LA:['Rams','#003594','#ffd100','#003594','#ffd100'],LAC:['Chargers','#fff','#ffc20e','#ffc20e','#0073b3'],LV:['Raiders','#b3b9bd','#111','#8a9299','#111'],MIA:['Dolphins','#fff','#008e97','#008e97','#c94700'],MIN:['Vikings','#4f2683','#ffc62f','#2c1450','#fff'],NE:['Patriots','#c3c9cd','#c60c30','#c60c30','#002244'],NO:['Saints','#d3bc8d','#111','#111','#111'],NYG:['Giants','#0b2265','#d1112b','#a5acaf','#fff'],NYJ:['Jets','#125740','#fff','#101f19','#fff'],PHI:['Eagles','#00474f','#a5acaf','#16181a','#fff'],PIT:['Steelers','#131313','#ffb612','#131313','#ffb612'],SEA:['Seahawks','#0a2244','#69be28','#0a2244','#fff'],SF:['49ers','#c9a96a','#aa0000','#8a8d8f','#aa0000'],TB:['Buccaneers','#6b6460','#d50a0a','#2a2523','#fff'],HOI:['Oilers','#fff','#c8102e','#c8102e','#2f7fc1','HOU'],TEN:['Titans','#0c2340','#4b92db','#a5acaf','#fff'],WAS:['Washington','#5a1414','#ffb612','#ffb612','#ffb612']},
basketball:{ATL:['Hawks','#e03a3e','#fdb927','','#fff'],BOS:['Celtics','#007a33','#fff','','#fff'],BKN:['Nets','#111','#fff','','#fff'],CHA:['Hornets','#00788c','#1d1160','','#fff'],CHB:['Bobcats','#f26532','#0e2a54','','#fff','CHA'],CHI:['Bulls','#ce1141','#111','','#fff'],CLE:['Cavaliers','#6f263d','#ffb81c','','#ffb81c'],DAL:['Mavericks','#0053bc','#bbc4ca','','#fff'],DEN:['Nuggets','#0e2240','#fec524','','#fec524'],DET:['Pistons','#1d42ba','#c8102e','','#fff'],GSW:['Warriors','#1d428a','#ffc72c','','#ffc72c','GS'],HOU:['Rockets','#ce1141','#c4ced4','','#fff'],IND:['Pacers','#002d62','#fdbb30','','#fdbb30'],LAC:['Clippers','#fff','#c8102e','','#1d428a'],LAL:['Lakers','#fdb927','#552583','','#552583'],MEM:['Grizzlies','#5d76a9','#12173f','','#fff'],MIA:['Heat','#111','#c0143c','','#fff'],MIL:['Bucks','#00471b','#eee1c6','','#eee1c6'],MIN:['Timberwolves','#0c2340','#78be20','','#fff'],NOP:['Pelicans','#0c2340','#c8a96a','','#fff','NO'],NOH:['Hornets','#0b8fa8','#280071','','#fff','NO'],NYK:['Knicks','#006bb6','#f58426','','#ffa35c','NY'],OKC:['Thunder','#007ac1','#ef3b24','','#fff'],SEA:['SuperSonics','#00653a','#ffc200','','#ffc200'],ORL:['Magic','#0077c0','#111','','#fff'],PHI:['76ers','#fff','#ed174c','','#006bb6'],PHX:['Suns','#3b1b7a','#e56020','','#ff9a5c'],POR:['Trail Blazers','#111','#e03a3e','','#fff'],SAC:['Kings','#5a2d81','#b3bac0','','#fff'],SAS:['Spurs','#c4ced4','#111','','#111','SA'],TOR:['Raptors','#ce1141','#111','','#fff'],UTA:['Jazz','#002b5c','#f9a01b','','#f9a01b'],BUL:['Bullets','#fff','#c8102e','','#0a3a8c','WAS'],BUF:['Braves','#5aa9dd','#fff','','#fff'],WAS:['Wizards','#fff','#e31837','','#002b5c']},
baseball:{ARI:['D-backs','#a71930','#e3d4ad','#111','#fff'],ATH:['Athletics','#003831','#efb21e','#efb21e','#efb21e',"A's"],ATL:['Braves','#13274f','#fff','#ce1141','#fff'],BAL:['Orioles','#df4601','#fff','#111','#fff'],BOS:['Red Sox','#0c2340','#fff','#0c2340','#ff5a6a'],CWS:['White Sox','#27251f','#fff','#27251f','#fff'],CHC:['Cubs','#0e3386','#fff','#0e3386','#ff6b70'],CIN:['Reds','#c6011f','#fff','#c6011f','#fff'],CLE:['Guardians','#00385d','#e50022','#e50022','#fff'],CLI:['Cleveland','#00385d','#e50022','#e50022','#fff','CLE'],COL:['Rockies','#33006f','#c4ced4','#111','#fff'],DET:['Tigers','#0c2340','#fff','#0c2340','#fff'],HOU:['Astros','#002d62','#eb6e1f','#eb6e1f','#fff'],KC:['Royals','#004687','#fff','#004687','#fff'],LAA:['Angels','#ba0021','#fff','#ba0021','#fff'],LAD:['Dodgers','#005a9c','#fff','#005a9c','#fff','LA'],MIA:['Marlins','#111','#00a3e0','#ef3340','#5fd0f5'],MIL:['Brewers','#12284b','#ffc52f','#ffc52f','#ffc52f'],MIN:['Twins','#002b5c','#d31145','#d31145','#fff'],MON:['Expos','#fff','#003087','#e4002b','#003087'],NYM:['Mets','#002d72','#ff5910','#ff5910','#ff8a55','NY'],NYY:['Yankees','#0c2340','#fff','#0c2340','#fff','NY'],PHI:['Phillies','#e81828','#fff','#e81828','#fff'],PIT:['Pirates','#111','#fdb827','#111','#fdb827'],SD:['Padres','#2f241d','#ffc425','#ffc425','#ffc425'],SEA:['Mariners','#0c2c56','#c4ced4','#005c5c','#fff'],SF:['Giants','#111','#fd5a1e','#fd5a1e','#ff7a45'],STL:['Cardinals','#c41e3a','#fff','#0c2340','#fff'],TB:['Rays','#092c5c','#8fbce6','#8fbce6','#fff'],TEX:['Rangers','#003278','#c0111f','#c0111f','#fff'],TOR:['Blue Jays','#134a8e','#e8291c','#134a8e','#fff'],WSA:['Senators','#0a2a6b','#c8102e','#c8102e','#fff','WAS'],SEP:['Pilots','#0a3a8c','#ffc52f','#ffc52f','#ffc52f','SEA'],WSH:['Nationals','#ab0003','#fff','#14225a','#fff']},
hockey:{ANA:['Ducks','#111','#f47a38','#b9975b','#ff9a62'],BOS:['Bruins','#111','#fcb514','#fcb514','#fcb514'],BUF:['Sabres','#003087','#ffb81c','#fff','#ffb81c'],CGY:['Flames','#c8102e','#f1be48','#f1be48','#f1be48'],CAR:['Hurricanes','#ce1126','#111','#a4a9ad','#fff'],HFD:['Whalers','#00823e','#0c2f87','#fff','#fff','HFD'],CHI:['Blackhawks','#cf0a2c','#111','#fff','#fff'],COL:['Avalanche','#6f263d','#236192','#a2aaad','#fff'],QUE:['Nordiques','#7fb4e6','#fff','#c8102e','#0a2a5e'],CBJ:['Blue Jackets','#002654','#ce1126','#a4a9ad','#fff'],DAL:['Stars','#006847','#111','#a2aaad','#fff'],MNS:['North Stars','#00713f','#ffc72c','#111','#ffc72c','MIN'],DET:['Red Wings','#ce1126','#fff','#fff','#fff'],EDM:['Oilers','#041e42','#ff4c00','#ff4c00','#fff'],FLA:['Panthers','#c8102e','#041e42','#b9975b','#fff'],LAK:['Kings','#111','#a2aaad','#fff','#fff','LA'],MIN:['Wild','#154734','#a6192e','#ddcba4','#fff'],MTL:['Canadiens','#af1e2d','#192168','#fff','#fff'],NSH:['Predators','#ffb81c','#041e42','#fff','#041e42'],NJD:['Devils','#ce1126','#111','#fff','#fff','NJ'],NYI:['Islanders','#00539b','#f47d30','#fff','#fff'],NYR:['Rangers','#0038a8','#ce1126','#fff','#fff'],OTT:['Senators','#111','#c52032','#c2912c','#fff'],PHI:['Flyers','#f74902','#111','#fff','#111'],PIT:['Penguins','#111','#fcb514','#fff','#fcb514'],SJS:['Sharks','#006d75','#111','#ea7200','#fff','SJ'],SEA:['Kraken','#001628','#99d9d9','#e9072b','#99d9d9'],STL:['Blues','#002f87','#fcb514','#fff','#fcb514'],TBL:['Lightning','#002868','#fff','#fff','#fff','TB'],TOR:['Maple Leafs','#00205b','#fff','#fff','#fff'],UTA:['Utah Mammoth','#111','#6cace4','#fff','#8fc6f5'],ARI:['Coyotes','#8c2633','#e2d6b5','#111','#fff'],WIN:['Jets','#003f87','#c8102e','#fff','#fff','WPG'],VAN:['Canucks','#00205b','#00843d','#fff','#fff'],VGK:['Golden Knights','#333f42','#b4975a','#c8102e','#e5cf9a'],WSH:['Capitals','#c8102e','#041e42','#fff','#fff'],WPG:['Jets','#041e42','#55a0dc','#fff','#fff'],AFM:['Atlanta Flames','#c8102e','#f1be48','#fff','#f1be48','ATL'],CLR:['Rockies','#0a3a8c','#c8102e','#f1be48','#f1be48','COL'],KCS:['Scouts','#0a3a8c','#c8102e','#f1be48','#f1be48','KC'],CGS:['Golden Seals','#00797a','#f1be48','#fff','#fff','CAL'],CLE:['Barons','#c8102e','#111','#fff','#fff'],ATL:['Thrashers','#041e42','#5c88da','#c45a1f','#fff']}};
// teams that moved or changed name are one team when guesses are compared
const FR={HOI_football:'TEN',BUL_basketball:'WAS',BUF_basketball:'LAC',WSA_baseball:'TEX',SEP_baseball:'MIL',AFM_hockey:'CGY',CLR_hockey:'NJD',KCS_hockey:'NJD',SEA_basketball:'OKC',NOH_basketball:'NOP',CHB_basketball:'CHA',CLI_baseball:'CLE',MON_baseball:'WSH',QUE_hockey:'COL',HFD_hockey:'CAR',MNS_hockey:'DAL',ATL_hockey:'WPG',ARI_hockey:'UTA',WIN_hockey:'UTA'};
// soccer shirts: main color, second color, pattern (p plain, s sleeves, v stripes, h hoops, l halves, b band, d sash). Clubs not listed get a plain gray shirt.
const KIT={};`AC Milan,c8102e,111,v|Ajax,fff,c8102e,b|Al Hilal,0a5bd3,fff,p|Al Nassr,ffd200,0b4aa2,s|Al-Ahli,00703c,fff,p|Al-Ittihad,ffd200,111,v|Angel City,111,f0a9a0,s|Arsenal,db0007,fff,s|Aston Villa,670e36,95bfe5,s|Atalanta,1e71b8,111,v|Athletic Bilbao,d8122c,fff,v|Atlanta United,a71930,111,v|Atlético Madrid,cb3524,fff,v|Austin FC,00b140,111,v|Barcelona,a50044,004d98,v|Bayer Leverkusen,111,e32221,s|Bayern Munich,dc052d,fff,p|Benfica,e20613,fff,p|Beşiktaş,111,fff,v|Blackburn Rovers,fff,009ee0,l|Boca Juniors,0b3c8c,f9c80e,b|Bolton,fff,263c7e,s|Borussia Dortmund,fde100,111,s|Bournemouth,b50e12,111,v|Brentford,d20000,fff,v|Brighton,0057b8,fff,v|Burnley,6c1d45,99d6ea,s|CF Montréal,111,1a4fa3,v|Celtic,00854a,fff,h|Charlotte FC,1a85c8,111,p|Chelsea,034694,fff,p|Chivas (Guadalajara),d00027,fff,v|Club América,ffe66d,0a2a6b,s|Corinthians,fff,111,p|Crystal Palace,1b458f,c4122e,v|D.C. United,111,d61018,s|Eintracht Frankfurt,111,e1000f,v|Everton,003399,fff,p|FC Cincinnati,003087,fe5000,s|FC Dallas,c6093b,1f3e7c,h|Fenerbahçe,163a7d,ffed00,v|Feyenoord,d5001c,fff,l|Fiorentina,592c82,fff,p|Flamengo,c8102e,111,h|Fulham,fff,111,s|Galatasaray,a90432,fdb912,l|Gotham FC,111,9adbe8,s|Hamburg,fff,d4001f,s|Inter Miami,f7b5cd,111,p|Inter Milan,0b5cad,111,v|Juventus,fff,111,v|LAFC,111,c39e6d,s|Lazio,87d8f7,fff,p|Leeds United,fff,1d428a,p|Leicester City,003090,fdbe11,p|Lille,e01e13,20325f,s|Liverpool,c8102e,fff,p|Lyon,fff,da001a,b|Manchester City,6cabdd,fff,p|Manchester United,da291c,111,p|Marseille,fff,2faee0,s|Middlesbrough,e11b22,fff,b|Minnesota United,8cd2f4,231f20,s|Monaco,e51b22,fff,d|Monterrey,06315b,fff,v|Mönchengladbach,fff,111,s|Napoli,12a0d7,fff,p|Nashville SC,ece83a,1f1646,p|New York City FC,6cace4,041e42,s|Newcastle United,111,fff,v|Nottingham Forest,dd0000,fff,p|Orlando City,61259e,fff,p|PSV,ed1c24,fff,v|Palmeiras,006437,fff,p|Paris Saint-Germain,004170,da291c,b|Parma,fff,111,b|Porto,00428c,fff,v|Portsmouth,001489,fff,p|RB Leipzig,fff,dd0741,s|Rangers,0a4fa3,fff,p|Real Betis,0bb363,fff,v|Real Madrid,fff,d9d2e9,p|Real Salt Lake,b30838,013a81,s|Real Sociedad,0067b1,fff,v|River Plate,fff,e4002b,d|Roma,8e1f2f,f0bc42,s|San Diego FC,697a7c,f89e1a,s|Santos,fff,111,p|Schalke,004d9d,fff,p|Sevilla,fff,d4021d,s|Southampton,d71920,fff,v|Sporting CP,008057,fff,h|Sporting Kansas City,91b0d5,002f65,s|St. Louis City,dd004a,0b1a2b,s|Stoke City,e03a3e,fff,v|Stuttgart,fff,e32219,b|Sunderland,eb172b,fff,v|São Paulo,fff,d9002a,b|Tigres,fdb71a,0053a0,p|Toronto FC,b81137,455560,p|Tottenham,fff,132257,p|Valencia,fff,ee3524,s|Villarreal,ffe667,005187,p|Werder Bremen,1d9053,fff,p|West Ham,7a263a,1bb1e7,s|Wolfsburg,65b32e,fff,p|Wolves,fdb913,111,p|Wrexham,d6001c,fff,p|Chicago Fire,b6002a,0a174a,b|Chicago Stars (Red Stars),41b6e6,e4002b,s|Colorado Rapids,862633,8bb8e8,s|Columbus Crew,fedd00,111,p|Houston Dash,ff6b00,111,s|Houston Dynamo,ff6b00,111,p|Kansas City Current,62cbc9,cf3339,s|LA Galaxy,fff,00245d,d|New England Revolution,0a2240,ce0e2d,s|New York Cosmos,fff,00843d,s|New York Red Bulls,fff,ed1e36,s|North Carolina Courage,01426a,a6192e,s|Orlando Pride,5f259f,61b4e4,s|Philadelphia Union,071b2c,b49759,b|Portland Thorns,a61c30,111,s|Portland Timbers,00482b,ebe72b,s|San Diego Wave,2b6cb0,ff66c4,s|San Jose Earthquakes,0067b1,111,s|Seattle Reign,1b2a5b,d4af6a,s|Seattle Sounders,5d9741,005595,p|Vancouver Whitecaps,fff,00245e,b|Washington Spirit,111,ede939,s|Genoa,a7192b,0a2240,l|Sampdoria,1b5497,fff,b|Dinamo Zagreb,0a4595,fff,p|Rennes,e13327,111,s|Olympiacos,d81e2c,fff,v|Torino,8a1e03,fff,p|Udinese,fff,111,v|West Brom,122f67,fff,v|Hertha BSC,005ca9,fff,v|Birmingham City,0000ff,fff,p|Watford,fbee23,111,v|Bologna,a21c26,1a2f48,v|Cagliari,b01028,002350,l|Anderlecht,533b8f,fff,p|Bordeaux,001b50,fff,p|Swansea City,fff,111,p|Grêmio,0d80bf,111,v|Espanyol,007fc8,fff,v|Palermo,f0a6c0,111,p|Panathinaikos,007a3d,fff,p|Red Bull Salzburg,fff,d50032,s|CSKA Moscow,d4021d,0a4595,l|Mallorca,e20613,111,p|Deportivo La Coruña,0072ce,fff,v|AEK Athens,f7d117,111,s|Málaga,6bb3e6,fff,v|Saint-Étienne,009b3a,fff,p|TSG Hoffenheim,1961b5,fff,p|Zenit,0095da,fff,p|Trabzonspor,7a1c3a,6cb7e6,v|Nice,c8102e,111,v|Spartak Moscow,d4021d,fff,b|Fluminense,7a1c3a,00613c,v|Köln,fff,ed1c24,s|Internacional,e20613,fff,p|Lokomotiv Moscow,d4021d,00613c,s|Atlético Nacional,00843d,fff,v|Dynamo Kyiv,fff,0a4595,p|Cruzeiro,0a3a9e,fff,p|Wigan Athletic,1d59af,fff,v|Basel,d4021d,0a4595,l|Cardiff City,0070b5,fff,p|Hannover 96,c8102e,111,p|Hellas Verona,003e7e,ffd400,s|Reading,004494,fff,h|Nantes,fcd405,00843d,p|Lens,ffd700,e2001a,v|Vasco da Gama,111,fff,d|QPR,1d5ba4,fff,h|Celta,8ac3ee,fff,p|Zaragoza,fff,0a4595,p|Red Star Belgrade,d4021d,fff,v|Partizan,111,fff,v|Hull City,f5a12d,111,v|Girona,cd2534,fff,v|Racing Club,75b5e6,fff,v|AZ Alkmaar,d4021d,fff,p|Norwich City,fff200,00a650,p|Botafogo,111,fff,v|Atlético Mineiro,111,fff,v|Mainz 05,d4021d,fff,p|Club Brugge,0a4595,111,v|Shakhtar Donetsk,f58220,111,v|Getafe,005999,fff,p|Metz,7a1c3a,fff,p|Toulouse,5b2c83,fff,p|Levante,0a4595,a50044,v|Leganés,0a5bd3,fff,v|Sassuolo,00a752,111,v|SC Freiburg,d4021d,111,p|Montpellier,1b3a7a,f58220,p|Derby County,fff,111,p|Alavés,0761af,fff,v|Strasbourg,009fe3,fff,p|Sheffield United,ee2737,fff,v|Charlton Athletic,d4021d,fff,p|Como,1a4f9c,fff,p|Las Palmas,ffe400,0a4595,p|Copenhagen,fff,0a4595,p|Union Berlin,d4021d,fff,p|Estudiantes,d4021d,fff,v|Independiente,d4021d,fff,p|San Lorenzo,0a3a7a,d4021d,v|Nacional,fff,0a3a7a,p|Peñarol,ffd200,111,v`.split('|').forEach(x=>{const[n,a,b,p]=x.split(',');KIT[n]=['#'+a,'#'+b,p]});

const L='stroke="#8d8078" stroke-width="1.6" stroke-linejoin="round"',
word=(t,x,y,s,c)=>`<text x="${x}" y="${y}" text-anchor="middle" font-family="Saira Extra Condensed,Arial Narrow,sans-serif" font-weight="800" font-size="${s}" fill="${c}">${t}</text>`,
svg=(n,s)=>`<svg viewBox="0 0 120 92" role="img" aria-label="${n}">${s}</svg>`;
let uid=0;
const ART={
football:(k,[n,a,b,c,t,w])=>{const i='h'+uid++,B='M9 48C9 24 30 6 58 6c27 0 46 15 48.500 37 .3 2.700-1.200 4.200-3.800 4.500L84 49.800c-5 .6-7.300 3.500-6.700 8.200l2.100 16.500c.6 4.900-2.200 8-7.200 8H61c-3.800 0-6.600-1.300-8.800-4.300-2-2.700-4.700-3.900-8.400-3.900H26.500c-4.800 0-7.900-1.900-10-6.200C11.700 61.500 9 55 9 48Z',m='<path d="M103.500 48.500c7.500 8 9.500 20 6.500 34.500H94.500L79.500 72.500M77.500 60h34.300M80 71.500h32M95.500 60 98 83"/>';
return `<clipPath id="${i}"><path d="${B}"/></clipPath><path d="${B}" fill="${a}"/><g clip-path="url(#${i})"><path d="M24 13C42 2 82 3 104 46" fill="none" stroke="${b}" stroke-width="7.500"/><path d="M0 58c30 11 58 9 80-4l10 40H0Z" fill="#000" opacity=".09"/></g><path d="${B}" fill="none" stroke="#8d8078" stroke-width="1.300"/><g fill="none" stroke-linecap="round" stroke-linejoin="round"><g stroke="#8d8078" stroke-width="5">${m}</g><g stroke="${c}" stroke-width="3.400">${m}</g></g><circle cx="67.500" cy="62" r="3.400" fill="#000" opacity=".45"/>${word(w||k,46,55,31,t)}`},
basketball:(k,[n,a,b,c,t,w])=>`<g ${L}><path d="M38 5h11c1 11 5 17 11 17S70 16 71 5h11c0 17 5 27 14 31v52H24V36c9-4 14-14 14-31Z" fill="${a}"/><path d="M38 5h5c1 16 7 23 17 23S76 21 77 5h-6c-1 11-5 17-11 17S50 16 49 5ZM24 36c9-4 14-14 14-31l4 0c0 20-7 31-18 36ZM96 36C87 32 82 22 82 5h-4c0 20 7 31 18 36ZM24 80h72v8H24Z" fill="${b}"/></g>${word(w||k,60,67,34,t)}`,
baseball:(k,[n,a,b,c,t,w])=>`<g ${L}><path d="M62 62c18-6 42-5 54 7 3 4 0 7-5 6-16-4-33-3-48 1Z" fill="${c}"/><path d="M8 66C6 32 24 12 50 12c28 0 44 20 44 50-24-6-60-5-86 4Z" fill="${a}"/><path d="M50 12c-9 12-13 30-13 47M50 12c13 10 20 28 21 46" fill="none" stroke="${b}" stroke-opacity=".28"/><ellipse cx="50" cy="12" rx="5" ry="3" fill="${b}"/></g>${word(w||k,53,53,31,t)}`,
hockey:(k,[n,a,b,c,t,w])=>`<g ${L}><path d="M44 6h32l20 8 18 50-17 7-9-21v37H32V50l-9 21-17-7 18-50Z" fill="${a}"/><path d="M32 70h56v9H32ZM12.500 47l17 7-3.500 8.500L9 56ZM107.500 47l-17 7 3.500 8.500L111 56Z" fill="${b}"/><path d="M32 79h56v3H32Z" fill="${c}"/><path d="M44 6c4 9 10 12 16 12s12-3 16-12Z" fill="${b}"/></g>${word(w||k,60,56,28,t)}`,
soccer:k=>{const[a,b,p]=KIT[k]||['#cfcac6','#8f8781','p'],i='k'+uid++,B='M44 7h32l18 8 18 24-16 12-9-10v46H33V41l-9 10L8 39l18-24Z';
const f={p:'',s:'<path d="M26 15 8 39l16 12 9-10V12ZM94 15l18 24-16 12-9-10V12Z"/>',v:'<path d="M42 0h9v92h-9ZM60 0h9v92h-9ZM78 0h9v92h-9ZM24 0h9v92h-9ZM8 0h8v92H8ZM102 0h9v92h-9Z"/>',h:'<path d="M0 18h120v10H0ZM0 38h120v10H0ZM0 58h120v10H0ZM0 78h120v10H0Z"/>',l:'<path d="M60 0h60v92H60Z"/>',b:'<path d="M33 36h54v17H33Z"/>',d:'<path d="M30 8l16-4 44 74-12 14Z"/>'}[p];
return `<clipPath id="${i}"><path d="${B}"/></clipPath><path d="${B}" fill="${a}"/><g clip-path="url(#${i})" fill="${b}">${f}</g><path d="M44 7c4 9 10 12 16 12s12-3 16-12l-5 0c-3 5-7 7-11 7s-8-2-11-7Z" fill="${b}"/><path d="${B}" fill="none" ${L}/>`}};
const ICON={football:'KC',basketball:'CHI',baseball:'BOS',hockey:'EDM',soccer:'Barcelona'};
const ARR='<svg class="arr" viewBox="0 0 26 16" aria-hidden="true"><path d="M2 8h21M16 2l7 6-7 6" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/ø/g,'o').replace(/ł/g,'l').replace(/đ/g,'d').replace(/ı/g,'i').replace(/[.'’]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
const parse=s=>s.split(',').map(x=>{const m=x.match(/^(.+)\|(\d+)-(\d+|now)(L?)$/);return{t:m[1],a:m[2],b:m[3],loan:!!m[4]}});
const years=p=>p.b==='now'?p.a+'–now':p.a===p.b?p.a:p.a+'–'+p.b.slice(2);
const dayNow=()=>{const n=new Date();return Math.max(0,Math.round((new Date(n.getFullYear(),n.getMonth(),n.getDate())-START)/864e5))};
const team=(s,k)=>s==='soccer'?k:TEAM[s][k][0],fr=(s,k)=>FR[k+'_'+s]||k;
const track=(e,f)=>window.bkTrack&&window.bkTrack(e,{game:'journeyman',sport:sp,level:'daily',mode:'daily',...f});
const DATA={};let sp='football',P=[],Z=null,KEY=[],DUP=new Set(),hits=[],sel=0;
const fresh=()=>({cur:0,games:[0,1,2,3].map(()=>({g:[],end:''}))});
let S={day:dayNow(),s:{}};
try{const o=JSON.parse(localStorage.getItem('jm-daily'));if(o&&o.s&&o.day===S.day)S=o}catch(e){}
const save=()=>{try{localStorage.setItem('jm-daily',JSON.stringify(S))}catch(e){}};
const R=()=>S.s[sp]||(S.s[sp]=fresh()),G=()=>R().games[R().cur];
const reach=r=>{const k=r.games.findIndex(q=>!q.end);return k<0?3:k}; // furthest round reached
const over=k=>!!S.s[k]&&S.s[k].games.every(q=>q.end),wins=r=>r.games.filter(q=>q.end==='win').length;
const puz=(c=R().cur)=>{const[i,hint]=Z[c][S.day%Z[c].length];return{i,hint,p:P[i],path:parse(P[i][2])}};
const li=(t,s)=>{const e=document.createElement('li'),b=document.createElement('span'),m=document.createElement('small');b.textContent=t;m.textContent=s;e.append(b,m);return e};

function tabs(){$('sports').innerHTML=KEYS.map(k=>`<a href="#${k}"${k===sp?' aria-current="page"':''}>${svg('',ART[k](ICON[k],k==='soccer'?0:[...TEAM[k][ICON[k]].slice(0,5),' '])).replace('role="img" aria-label=""','aria-hidden="true"')}<b>${SPORT[k]}</b><small>${over(k)?wins(S.s[k])+' of 4':S.s[k]&&S.s[k].games.some(q=>q.g.length||q.end)?'Playing':'Play'}</small></a>`).join('')}
function draw(){
  const run=R(),g=G(),z=puz(),n=z.path.length,far=reach(run),all=over(sp);
  tabs();$('note').textContent=NOTE[sp];
  $('steps').innerHTML=run.games.map((q,i)=>`<button data-i="${i}" aria-current="${i===run.cur}"${i>far?' disabled':''}>Round ${i+1}<small>${q.end==='win'?'Got it in '+(q.g.length+1):q.end?'Missed':i===far?'Up now':'Locked'}</small></button>`).join('');
  $('lv').textContent=`${SPORT[sp]} #${S.day+1}`;
  $('left').textContent=g.end?'':`${MAX-g.g.length} ${MAX-g.g.length===1?'guess':'guesses'} left`;
  $('path').style.setProperty('--w',(n<=2?168:n===3?150:n===4?128:n<=6?108:92)+'px');$('path').classList.toggle('many',n>4);
  $('path').innerHTML=z.path.map((x,i)=>`<li><div class="stop">${svg(team(sp,x.t).replace(/"/g,''),ART[sp](x.t,TEAM[sp]&&TEAM[sp][x.t]))}<b></b><span class="yr${x.b==='now'?' now':''}">${years(x)}</span></div>${i<n-1?ARR:''}</li>`).join('');
  [...$('path').children].forEach((e,i)=>{const x=z.path[i];e.querySelector('b').textContent=team(sp,x.t)+(x.loan?' (loan)':'')});
  const w=z.p[0].replace(/ (Jr\.?|Sr\.?|I{2,3}|IV|V)$/,'').split(/[\s]+/).map(x=>x[0].toUpperCase()).join('. ')+'.',h=z.hint.split(': ');
  const hs=[['Position',z.p[1]],h[1]?h:['College',h[0]],['Initials',w]].slice(0,g.end?2:g.g.length);
  $('hints').replaceChildren(...hs.map(([a,b])=>{const s=document.createElement('span'),k=document.createElement('b');k.textContent=b;s.append(a+': ',k);return s}));
  $('log').replaceChildren(...g.g.map(x=>x.n?li(x.n,x.t.length?'Also played for: '+x.t.join(', '):'None of these teams'):li('Took a hint','')));
  $('play').hidden=!!g.end;$('done').hidden=!g.end;
  if(g.end){
    $('dw').textContent=g.end==='win'?g.g.length?`You got it in ${g.g.length+1}.`:'First guess. Nice.':'It was';$('dw').className=g.end==='win'?'ok':'bad';
    $('dn').textContent=z.p[0];$('next').hidden=all;$('next').textContent=`Go to round ${far+1}`;
  }
  $('sum').hidden=!all;
  if(all){window.bkStreak&&window.bkStreak.show($('streak'));const nx=KEYS.find(k=>!over(k));$('sh').textContent=`${wins(run)} of 4 today`;$('sq').textContent=nx?'New puzzle at midnight.':'That’s every sport. New puzzles at midnight.';$('other').hidden=!nx;if(nx){$('other').textContent=`Play ${SPORT[nx].toLowerCase()}`;$('other').href='#'+nx}}
}
const say=(t,c)=>{$('msg').textContent=t;$('msg').className=c||''};
const clear=()=>{$('ans').value='';hits=[];show();say('')};
function ended(){const r=R();if(r.games.every(q=>q.end))track('finish',{won:wins(r)===4,moves:wins(r),points:wins(r)})}
function begun(){const r=R();if(!r.on){r.on=1;track('start')}}
function newDay(){if(S.day===dayNow())return false;S={day:dayNow(),s:{}};save();clear();draw();say('A new day started, so here are the new puzzles.');return true}
function miss(x,txt){begun();const g=G();g.g.push(x);if(g.g.length>=MAX){g.end='loss';say('');ended()}else say(txt,'bad');save();draw()}
function guess(i){
  if(newDay())return;const g=G(),z=puz();if(g.end)return;
  $('ans').value='';hits=[];show();
  if(P[i][2]===z.p[2]){begun();g.end='win';say('');ended();save();draw();return}
  const id=P[i][0]+(P[i][2]||P[i][5]);
  if(g.g.some(x=>x.i===id))return say(`You already tried ${P[i][0]}.`,'bad');
  const mine=new Set(P[i][4]||parse(P[i][2]).map(x=>fr(sp,x.t))),t=[...new Set(z.path.filter(x=>mine.has(fr(sp,x.t))).map(x=>team(sp,x.t)))];
  miss({n:P[i][0],i:id,t},`Not ${P[i][0]}.`);
}
function search(){
  const q=norm($('ans').value);hits=[];sel=0;say('');
  if(q.length>1){const a=[[],[]];for(let i=0;i<KEY.length;i++){const k=KEY[i],r=k.some(x=>x===q||x.startsWith(q))?0:k.some(x=>x.includes(' '+q))?1:-1;if(r>=0)a[r].push(i)}
    // best known first whichever name matches; exact full names go on top
    hits=a.flat().sort((x,y)=>(KEY[y].includes(q)-KEY[x].includes(q))||x-y);hits=hits.slice(0,Math.max(12,hits.findIndex(x=>!KEY[x].includes(q))))}
  show();if(q.length>2&&!hits.length)say(DATA[sp].more?'No player found by that name.':'Still loading the full list of names.','bad');
}
// tells two players with the same name apart
const tag=p=>p[2]?`${p[1]}, from ${p[2].match(/\|(\d+)/)[1]}`:[p[1],p[5]&&(sp==='soccer'?'born ':'from ')+p[5]].filter(Boolean).join(', ');
function show(){
  $('list').replaceChildren(...hits.map((i,n)=>{const p=P[i],e=li(p[0],DUP.has(p[0])?tag(p):'');e.id='o'+n;e.setAttribute('role','option');e.setAttribute('aria-selected',n===sel);e.dataset.i=i;e.onclick=()=>guess(i);return e}));
  $('ans').setAttribute('aria-expanded',!!hits.length);
  if(hits.length)$('ans').setAttribute('aria-activedescendant','o'+sel);else $('ans').removeAttribute('aria-activedescendant');
  fit();
  const c=$('list').children[sel];if(c){const b=$('list');if(c.offsetTop<b.scrollTop)b.scrollTop=c.offsetTop;else if(c.offsetTop+c.offsetHeight>b.scrollTop+b.clientHeight)b.scrollTop=c.offsetTop+c.offsetHeight-b.clientHeight}
}
$('ans').oninput=search;$('ans').onfocus=()=>{if($('ans').value&&!hits.length)search()};
// Phones: closing the keyboard takes the focus off the box, so losing focus must not hide the names (a tap then hit nothing, or the
// hint button under them). They stay until a tap lands outside, and a tap picks the name the finger first touched. Same idea as tapSug in index.html.
document.addEventListener('pointerdown',e=>{if(hits.length&&!$('entry').contains(e.target)){hits=[];show()}},true);
{let t=null;const L=$('list');
L.addEventListener('touchstart',e=>{const b=e.target.closest('li'),p=e.touches[0];t=b&&e.touches.length===1?{i:+b.dataset.i,x:p.clientX,y:p.clientY}:null},{passive:true});
L.addEventListener('touchmove',e=>{const p=e.touches[0];if(t&&Math.hypot(p.clientX-t.x,p.clientY-t.y)>12)t=null},{passive:true});
L.addEventListener('touchcancel',()=>{t=null});
L.addEventListener('touchend',e=>{if(!t)return;const i=t.i;t=null;e.preventDefault();guess(i)});
L.addEventListener('mousedown',e=>e.preventDefault())}
// the names get the room between the box and the keyboard; the page only moves when fewer than about three would show
function fit(){
  const L=$('list');if(!hits.length)return;
  const v=window.visualViewport,top=v?v.offsetTop:0,end=top+(v?v.height:innerHeight),q=$('ans').getBoundingClientRect(),need=Math.min(L.scrollHeight,150)+14;
  const d=Math.min(q.bottom+need-end,q.top-top-8);if(d>1)scrollBy(0,d);
  L.style.maxHeight=Math.max(96,Math.min(300,end-$('ans').getBoundingClientRect().bottom-14))+'px';
}
if(window.visualViewport)visualViewport.addEventListener('resize',fit);
$('ans').onkeydown=e=>{if(!hits.length)return;if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:hits.length-1))%hits.length;show()}else if(e.key==='Enter'){e.preventDefault();guess(hits[sel])}else if(e.key==='Escape'||e.key==='Tab'){hits=[];show()}};
$('hint').onclick=()=>{if(newDay())return;clear();miss({},G().g.length===MAX-1?'':'Hint added.')};
$('give').onclick=()=>{if(newDay())return;begun();G().end='loss';clear();ended();save();draw()};
$('steps').onclick=e=>{const b=e.target.closest('button');if(b&&!b.disabled){R().cur=+b.dataset.i;clear();save();draw()}};
$('next').onclick=()=>{if(newDay())return;const r=R();r.cur=reach(r);clear();save();draw();$('card').scrollIntoView({block:'nearest'})};
$('copy').onclick=async()=>{const t=`Journeyman ${SPORT[sp]} #${S.day+1}\n`+R().games.map((q,i)=>`Round ${i+1}: ${'🟥'.repeat(q.end==='win'?q.g.length:Math.max(1,q.g.length))}${q.end==='win'?'🟩':''}`).join('\n')+`\n${location.origin}/journeyman#${sp}`;
  try{await navigator.clipboard.writeText(t);say('Copied. Paste it anywhere.','ok')}catch(e){say('Your browser blocked copying.','bad')}};
function add(k,rows){const D=DATA[k];for(const x of rows){if(D.seen.has(x[0]))D.dup.add(x[0]);D.seen.add(x[0]);D.p.push(x);D.key.push([x[0],...(x[3]?x[3].split(', '):[])].map(norm))}}
// everyone else who played: names you can guess but who are never the answer. They load after the puzzle, so it still opens fast.
async function more(k){
  const D=DATA[k];if(D.more||D.busy)return;D.busy=1;
  try{const r=await fetch(`data/journeyman/${k}-more.json`);if(!r.ok)throw 0;const d=await r.json();
    for(let i=0;i<d.p.length;i+=8000){add(k,d.p.slice(i,i+8000).map(s=>{const[n,p,y,t,o]=s.split('|');return[n,p,'',o,t?t.split(',').map(j=>d.t[j]):[],y||'']}));await new Promise(f=>setTimeout(f))}
    D.more=1;if(sp===k&&$('ans').value&&!hits.length)search()}
  catch(e){}
  D.busy=0;
}
async function go(){
  const h=location.hash.slice(1),k=sp=KEYS.includes(h)?h:sp;clear();tabs();
  if(!DATA[k]){Z=null;$('body').hidden=true;$('lv').textContent=SPORT[k];$('left').textContent='Loading';
    try{const r=await fetch(`data/journeyman/${k}.json`);if(!r.ok)throw 0;const d=await r.json();DATA[k]={p:[],r:d.r,dup:new Set(),seen:new Set(),key:[]};add(k,d.p)}
    catch(e){if(sp===k){$('left').textContent='';say('This sport did not load. Refresh to try again.','bad')}return}}
  more(k);if(sp!==k)return;({p:P,r:Z,dup:DUP,key:KEY}=DATA[k]);$('body').hidden=false;R().cur=Math.min(R().cur,reach(R()));draw();
}
addEventListener('hashchange',go);document.addEventListener('visibilitychange',()=>{if(!document.hidden&&Z)newDay()});
go();
}
