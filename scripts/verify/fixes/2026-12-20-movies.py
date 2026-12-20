import json,re
d=json.load(open('data/movies.json')); lab={l:i for i,(t,l) in enumerate(d['cats'])}
idx={}
for i,p in enumerate(d['players']): idx.setdefault((p[0].lower(),str(p[1])),[]).append(i); idx.setdefault((p[0].lower(),None),[]).append(i)
A={
'is part of the X-Men franchise':['X-Men: Dark Phoenix|2019','Dark Phoenix|2019','The New Mutants|2020'],
'was directed by Garry Marshall':['Beaches|1988','Valentine\'s Day|2010','The Flamingo Kid|1984','Nothing in Common|1986'],
'stars Mark Ruffalo':['Thor: Ragnarok|2017','Begin Again|2013','Mickey 17|2025','Just Like Heaven|2005','You Can Count on Me|2000','Reservation Road|2007'],
'stars Shia LaBeouf':['Charlie\'s Angels: Full Throttle|2003','I, Robot|2004','Bobby|2006','Honey Boy|2019','Pieces of a Woman|2020','Megalopolis|2024','American Honey|2016','Nymphomaniac|2013'],
'stars Robert Downey Jr.':['Spider-Man: Homecoming|2017','Chaplin|1992','Natural Born Killers|1994','The Shaggy Dog|2006','A Scanner Darkly|2006','Less Than Zero|1987'],
'stars Josh Hutcherson':['Kicking & Screaming|2005','Little Manhattan|2005'],
'was made or released by Blumhouse':['Get Out|2017','Paranormal Activity|2007','Insidious|2010','The Purge|2013','Sinister|2012','Split|2016','Whiplash|2014','The Invisible Man|2020','M3GAN|2022','The Black Phone|2021','The Black Phone|2022','Halloween|2018','Five Nights at Freddy\'s|2023','Glass|2019','Ouija|2014','The Gift|2015','BlacKkKlansman|2018','Halloween Kills|2021','Halloween Ends|2022','Insidious: Chapter 2|2013','The Purge: Anarchy|2014','Paranormal Activity 2|2010','Paranormal Activity 3|2011','Oculus|2013','Sinister 2|2015','The Visit|2015','Unfriended|2014','Night Swim|2024','Imaginary|2024','Speak No Evil|2024','Wolf Man|2025','M3GAN 2.0|2025','The Exorcist: Believer|2023','Totally Killer|2023','Thanksgiving|2023'],
'stars Josh Duhamel':['Win a Date with Tad Hamilton!|2004','Shotgun Wedding|2022','Love, Simon|2018','The Lovely Bones|2009','New Year\'s Eve|2011'],
'stars Carey Mulligan':['Pride & Prejudice|2005','Public Enemies|2009','Mudbound|2017','She Said|2022','The Dig|2021','Wildlife|2018'],
'stars Joan Cusack':['Toy Story 2|1999','Toy Story 4|2019','Sixteen Candles|1984','Say Anything...|1989','Grosse Pointe Blank|1997','Martian Child|2007','Married to the Mob|1988'],
'stars Abigail Breslin':['August: Osage County|2013','Maggie|2015','Kit Kittredge: An American Girl|2008','Raising Helen|2004','The Princess Diaries 2: Royal Engagement|2004'],
'stars Garrett Hedlund':['Troy|2004','Friday Night Lights|2004','Country Strong|2010','Mudbound|2017','Triple Frontier|2019','Eragon|2006','On the Road|2012'],
'stars Anne Hathaway':['Valentine\'s Day|2010','Colossal|2016','The Idea of You|2024','Armageddon Time|2022','Eileen|2023','Passengers|2008','Havoc|2005','Nicholas Nickleby|2002'],
'has "Woman" in the title':['Kiss of the Spider Woman|1985','Kiss of the Spider Woman|2025','Woman in Gold|2015','The French Lieutenant\'s Woman|1981','Attack of the 50 Foot Woman|1958','Woman Walks Ahead|2017','Gloria Bell|2018'],
'has "Island" in the title':['Treasure Island|1950','The Island of Dr. Moreau|1996','Island of Dr. Moreau|1996','Treasure Island|1934','Treasure Island|1990','Sweet Home Island|2000'],
'stars Judy Greer':['Ant-Man|2015','Ant-Man and the Wasp|2018','Jurassic World|2015','The Wedding Planner|2001','Elizabethtown|2005','Three Kings|1999','Dawn of the Planet of the Apes|2014','Jawbreaker|1999','What Women Want|2000','Adaptation.|2002','Tomorrowland|2015','Halloween Ends|2022'],
'stars Channing Tatum':['She\'s the Man|2006','Public Enemies|2009','The Hateful Eight|2015','Kingsman: The Golden Circle|2017','This Is the End|2013','Hail, Caesar!|2016','Fly Me to the Moon|2024','Blink Twice|2024','Coach Carter|2005','Fighting|2009','Magic Mike\'s Last Dance|2023','The Dilemma|2011','Stop-Loss|2008'],
'was directed by Rob Reiner':['Ghosts of Mississippi|1996','North|1994','The Story of Us|1999','LBJ|2016','Spinal Tap II: The End Continues|2025','And So It Goes|2014','Alex & Emma|2003','The Sure Thing|1985'],
'stars Rachel McAdams':['Doctor Strange in the Multiverse of Madness|2022','Southpaw|2015','Disobedience|2017','Are You There God? It\'s Me, Margaret.|2023','To the Wonder|2012','Passion|2012','The Lucky One|2012'],
'stars Tom Wilkinson':['The Full Monty|1997','Shakespeare in Love|1998','Batman Begins|2005','Michael Clayton|2007','The Grand Budapest Hotel|2014','The Patriot|2000','Sense and Sensibility|1995','Girl with a Pearl Earring|2003','The Ghost Writer|2010','Mission: Impossible – Ghost Protocol|2011','Mission: Impossible - Ghost Protocol|2011','The Lone Ranger|2013','In the Name of the Father|1993','Belle|2013','Separate Lies|2005'],
'stars Jamie Foxx':['Spider-Man: No Way Home|2021','Ali|2001','Booty Call|1997','Back in Action|2025','They Cloned Tyrone|2023','Day Shift|2022','Strays|2023','Sleepless|2017','The Great White Hype|1996','Valentine\'s Day|2010','Held Up|1999','Bait|2000','Shade|2003','Breakin\' All the Rules|2004'],
'stars Emma Stone':['Superbad|2007','Birdman|2014','Birdman or (The Unexpected Virtue of Ignorance)|2014','Kinds of Kindness|2024','Magic in the Moonlight|2014','Ghosts of Girlfriends Past|2009','Friends with Benefits|2011','Paper Man|2009','Movie 43|2013'],
'stars Matthew Lillard':['Scream|1996','Hackers|1995','She\'s All That|1999','SLC Punk!|1998','Without a Paddle|2004','Summer Catch|2001','Wing Commander|1999','Senseless|1998','Good Night, and Good Luck|2005'],
'was directed by John Hillcoat':['The Proposition|2005'],
'stars Jon Heder':['Just Like Heaven|2005','School for Scoundrels|2006','The Benchwarmers|2006','Moms\' Night Out|2014'],
'stars Anthony Anderson':['Me, Myself & Irene|2000','Barbershop|2002','Kangaroo Jack|2003','Romeo Must Die|2000','The Departed|2006','Big Momma\'s House|2000','Hustle & Flow|2005','My Baby\'s Daddy|2004','Agent Cody Banks 2: Destination London|2004','See Spot Run|2001','Two Can Play That Game|2001','Urban Legends: Final Cut|2000'],
'stars Karen Allen':['Animal House|1978','National Lampoon\'s Animal House|1978','The Wanderers|1979','Shoot the Moon|1982','The Perfect Storm|2000','Indiana Jones and the Dial of Destiny|2023','In the Bedroom|2001','The Sandlot|1993'],
'stars Kevin Dunn':['Transformers|2007','Transformers: Revenge of the Fallen|2009','Transformers: Dark of the Moon|2011','Godzilla|1998','Small Soldiers|1998','Mississippi Burning|1988','Ghostbusters II|1989','Dave|1993','Hot Shots!|1991','Stir of Echoes|1999','Warrior|2011','Taken 2|2012','Jobs|2013','The Sixth Day|2000','Nixon|1995','Chaplin|1992','Only the Lonely|1991','1492: Conquest of Paradise|1992'],
'was directed by Francis Lawrence':['Slumberland|2022','The Long Walk|2025'],
'stars Jon Bernthal':['The Wolf of Wall Street|2013','Baby Driver|2017','Sicario|2015','Widows|2018','King Richard|2021','Wind River|2017','The Accountant 2|2025','Snitch|2013','Date Night|2010','The Ghost Writer|2010','Me and Earl and the Dying Girl|2015','Shot Caller|2017','Small Engine Repair|2021','Night at the Museum: Battle of the Smithsonian|2009','World Trade Center|2006'],
'stars Jennifer Coolidge':['Legally Blonde|2001','Legally Blonde 2: Red, White & Blonde|2003','American Pie|1999','American Pie 2|2001','American Wedding|2003','Best in Show|2000','A Mighty Wind|2003','Shotgun Wedding|2022','Despicable Me 4|2024','Click|2006','For Your Consideration|2006','Soul Men|2008','Gentlemen Broncos|2009','Pootie Tang|2001','Freaky Friday|2003'],
'stars Sacha Baron Cohen':['Ali G Indahouse|2002','Les Misérables|2012','Grimsby|2016','The Brothers Grimsby|2016','Alice Through the Looking Glass|2016'],
'is a satire':['Dr. Strangelove or: How I Learned to Stop Worrying and Love the Bomb|1964','Dr. Strangelove|1964','Network|1976','Idiocracy|2006','Team America: World Police|2004','Hot Shots!|1991','Thank You for Smoking|2005','Jojo Rabbit|2019','Triangle of Sadness|2022','Starship Troopers|1997','Life of Brian|1979','Monty Python\'s Life of Brian|1979','Blazing Saddles|1974','Zoolander|2001','The Interview|2014','Election|1999','American Fiction|2023','The Naked Gun: From the Files of Police Squad!|1988','Office Space|1999','The Truman Show|1998'],
'is a documentary':['Fahrenheit 9/11|2004','An Inconvenient Truth|2006','Free Solo|2018','Won\'t You Be My Neighbor?|2018','Man on Wire|2008','Hoop Dreams|1994','Senna|2010','20 Feet from Stardom|2013','Exit Through the Gift Shop|2010','Blackfish|2013','The Act of Killing|2012','Jiro Dreams of Sushi|2011','Grizzly Man|2005','The Fog of War|2003','Bowling for Columbine|2002','Supersize Me|2004','My Octopus Teacher|2020','Summer of Soul|2021','Icarus|2017','Navalny|2022','Jackass: The Movie|2002'],
}
R={'is a documentary':['Hacksaw Ridge|2016','Rescue Dawn|2007','Our Brand Is Crisis|2015']}
n=0; log=[]
for lbl,lst in list(A.items())+[(k,v) for k,v in R.items()]:
  ci=lab[lbl]; add = lbl in A and lst is A[lbl]
  for t in lst:
    title,yr=t.rsplit('|',1)
    hit=idx.get((title.lower(),yr),[])
    if len(hit)!=1: continue
    p=d['players'][hit[0]]
    if add and ci not in p[4]: p[4].append(ci); p[4].sort(); n+=1; log.append(f'add  {p[0]} ({p[1]}) | {lbl}')
    if not add and ci in p[4]: p[4].remove(ci); n+=1; log.append(f'drop {p[0]} ({p[1]}) | {lbl}')
# junk re-release entries: strip so they're never answers
for p in d['players']:
  if re.search(r'Re-released in 3-D|The IMAX Experience', p[0]) and p[4]: log.append(f'strip junk entry {p[0]} ({p[1]}), {len(p[4])} categories'); p[4]=[]; n+=1
open('data/movies.json','w').write(json.dumps(d,separators=(',',':'),ensure_ascii=False))
print('\n'.join(log)); print(n)
