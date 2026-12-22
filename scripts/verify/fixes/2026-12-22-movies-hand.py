"""Famous movies the data lacked (daily check 2026-12-22/23: Jackie Chan, Bruce Lee, Hopkins, 1959, 1981, "Black"/"Last"/"American" titles...). Adds each film with year, director, cast, studio, genre,
source and Oscar facts, using only categories that already exist (no new questions). Idempotent.
Usage: python3 2026-12-22-movies-hand.py <repo>"""
import json, re, sys, unicodedata
repo = sys.argv[1]
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
W, N, BP = 'won', 'nom', 'bp'
# title, year, director, cast, studio, genres, based-on, oscars, aliases, series
F = [
('Rumble in the Bronx', '1996', 'Stanley Tong', ['Jackie Chan', 'Anita Mui'], 'New Line Cinema', ['martial arts movie', 'action movie', 'comedy'], [], [], [], []),
('Drunken Master', '1978', 'Yuen Woo-ping', ['Jackie Chan'], '', ['martial arts movie', 'action movie', 'comedy'], [], [], [], []),
('The Legend of Drunken Master', '1994', 'Lau Kar-leung', ['Jackie Chan'], '', ['martial arts movie', 'action movie', 'comedy'], ['sequel'], [], ['Drunken Master II', 'Drunken Master 2'], []),
('Police Story', '1985', 'Jackie Chan', ['Jackie Chan', 'Maggie Cheung'], '', ['martial arts movie', 'action movie', 'crime movie'], [], [], [], []),
('Supercop', '1992', 'Stanley Tong', ['Jackie Chan', 'Michelle Yeoh'], '', ['martial arts movie', 'action movie'], ['sequel'], [], ['Police Story 3'], []),
('Project A', '1983', 'Jackie Chan', ['Jackie Chan', 'Sammo Hung'], '', ['martial arts movie', 'action movie', 'comedy'], [], [], [], []),
('Operation Condor', '1991', 'Jackie Chan', ['Jackie Chan'], '', ['martial arts movie', 'action movie'], ['sequel'], [], ['Armour of God II'], []),
('Who Am I?', '1998', 'Jackie Chan', ['Jackie Chan'], '', ['martial arts movie', 'action movie'], [], [], [], []),
('Cannonball Run II', '1984', 'Hal Needham', ['Burt Reynolds', 'Jackie Chan', 'Dom DeLuise', 'Dean Martin', 'Shirley MacLaine', 'Frank Sinatra'], 'Warner Bros.', ['comedy', 'action movie'], ['sequel'], [], ['Cannonball Run 2'], []),
('Karate Kid: Legends', '2025', 'Jonathan Entwistle', ['Jackie Chan', 'Ralph Macchio', 'Ben Wang', 'Joshua Jackson', 'Ming-Na Wen'], 'Columbia Pictures', ['martial arts movie', 'drama', 'action movie'], ['sequel'], [], [], ['is part of The Karate Kid franchise']),
('The Nut Job 2: Nutty by Nature', '2017', 'Cal Brunker', ['Will Arnett', 'Katherine Heigl', 'Jackie Chan', 'Maya Rudolph', 'Bobby Moynihan'], '', ['animated', 'comedy'], ['sequel'], [], ['The Nut Job 2'], []),
('New Police Story', '2004', 'Benny Chan', ['Jackie Chan'], '', ['martial arts movie', 'action movie', 'crime movie'], [], [], [], []),
('Skiptrace', '2016', 'Renny Harlin', ['Jackie Chan', 'Johnny Knoxville', 'Fan Bingbing'], '', ['action movie', 'comedy'], [], [], [], []),
('Fist of Fury', '1972', 'Lo Wei', ['Bruce Lee'], '', ['martial arts movie', 'action movie'], [], [], ['The Chinese Connection'], []),
('The Way of the Dragon', '1972', 'Bruce Lee', ['Bruce Lee', 'Chuck Norris'], '', ['martial arts movie', 'action movie'], [], [], ['Return of the Dragon'], []),
('The Big Boss', '1971', 'Lo Wei', ['Bruce Lee'], '', ['martial arts movie', 'action movie'], [], [], ['Fists of Fury'], []),
('Game of Death', '1978', 'Robert Clouse', ['Bruce Lee', 'Gig Young'], '', ['martial arts movie', 'action movie'], [], [], [], []),
('Fist of Legend', '1994', 'Gordon Chan', ['Jet Li'], '', ['martial arts movie', 'action movie'], ['remake'], [], [], []),
('Once Upon a Time in China', '1991', 'Tsui Hark', ['Jet Li'], '', ['martial arts movie', 'action movie'], [], [], [], []),
('Ip Man', '2008', 'Wilson Yip', ['Donnie Yen'], '', ['martial arts movie', 'action movie', 'biopic'], ['true story'], [], [], []),
('Kung Fu Hustle', '2004', 'Stephen Chow', ['Stephen Chow'], '', ['martial arts movie', 'action movie', 'comedy'], [], [], [], []),
('Shaolin Soccer', '2001', 'Stephen Chow', ['Stephen Chow'], '', ['martial arts movie', 'sports movie', 'comedy'], [], [], [], []),
('Ong-Bak', '2003', 'Prachya Pinkaew', ['Tony Jaa'], '', ['martial arts movie', 'action movie'], [], [], ['Ong Bak: Muay Thai Warrior'], []),
('3 Ninjas', '1992', 'Jon Turteltaub', ['Victor Wong'], '', ['martial arts movie', 'comedy', 'action movie'], [], [], ['Three Ninjas'], []),
('Beverly Hills Ninja', '1997', 'Dennis Dugan', ['Chris Farley', 'Nicollette Sheridan', 'Robin Shou', 'Chris Rock'], '', ['martial arts movie', 'comedy'], [], [], [], []),
('The Last Dragon', '1985', 'Michael Schultz', ['Taimak', 'Vanity', 'Julius Carry'], '', ['martial arts movie', 'action movie'], [], [], ["Berry Gordy's The Last Dragon"], []),
('The Father', '2020', 'Florian Zeller', ['Anthony Hopkins', 'Olivia Colman', 'Imogen Poots', 'Rufus Sewell', 'Olivia Williams'], '', ['drama'], ['play or stage musical'], [W, N], [], []),
('Howards End', '1992', 'James Ivory', ['Anthony Hopkins', 'Emma Thompson', 'Helena Bonham Carter', 'Vanessa Redgrave'], '', ['drama', 'romance'], ['novel or book'], [W, N], [], []),
('The Elephant Man', '1980', 'David Lynch', ['John Hurt', 'Anthony Hopkins', 'Anne Bancroft', 'John Gielgud'], 'Paramount', ['drama', 'biopic', 'historical movie'], ['true story'], [N], [], []),
('Magic', '1978', 'Richard Attenborough', ['Anthony Hopkins', 'Ann-Margret', 'Burgess Meredith'], '20th Century Fox', ['horror movie', 'thriller'], ['novel or book'], [], [], []),
('Shadowlands', '1993', 'Richard Attenborough', ['Anthony Hopkins', 'Debra Winger'], '', ['drama', 'romance', 'biopic'], ['true story', 'play or stage musical'], [N], [], []),
('Proof', '2005', 'John Madden', ['Gwyneth Paltrow', 'Anthony Hopkins', 'Jake Gyllenhaal', 'Hope Davis'], '', ['drama'], ['play or stage musical'], [], [], []),
('Under the Skin', '2013', 'Jonathan Glazer', ['Scarlett Johansson'], '', ['sci-fi movie', 'horror movie'], ['novel or book'], [], [], []),
('Fly Me to the Moon', '2024', 'Greg Berlanti', ['Scarlett Johansson', 'Channing Tatum', 'Woody Harrelson', 'Ray Romano', 'Jim Rash'], 'Columbia Pictures', ['romance', 'comedy'], [], [], [], []),
("He's Just Not That into You", '2009', 'Ken Kwapis', ['Ben Affleck', 'Jennifer Aniston', 'Drew Barrymore', 'Jennifer Connelly', 'Bradley Cooper', 'Scarlett Johansson', 'Ginnifer Goodwin', 'Justin Long'], 'New Line Cinema', ['romance', 'comedy'], ['novel or book'], [], [], []),
('Chef', '2014', 'Jon Favreau', ['Jon Favreau', 'Sofía Vergara', 'John Leguizamo', 'Scarlett Johansson', 'Robert Downey Jr.', 'Dustin Hoffman', 'Bobby Cannavale'], '', ['comedy', 'drama'], [], [], [], []),
('Girl with a Pearl Earring', '2003', 'Peter Webber', ['Scarlett Johansson', 'Colin Firth', 'Tom Wilkinson', 'Cillian Murphy'], '', ['drama', 'romance'], ['novel or book'], [N], [], []),
("The Man Who Wasn't There", '2001', 'Joel Coen', ['Billy Bob Thornton', 'Frances McDormand', 'James Gandolfini', 'Scarlett Johansson', 'Tony Shalhoub'], '', ['crime movie', 'drama', 'film noir'], [], [N], [], []),
('The Phoenician Scheme', '2025', 'Wes Anderson', ['Benicio del Toro', 'Mia Threapleton', 'Michael Cera', 'Tom Hanks', 'Bryan Cranston', 'Scarlett Johansson', 'Benedict Cumberbatch', 'Riz Ahmed', 'Jeffrey Wright', 'Bill Murray'], '', ['comedy'], [], [], [], []),
('Ali', '2001', 'Michael Mann', ['Will Smith', 'Jamie Foxx', 'Jon Voight', 'Mario Van Peebles', 'Jada Pinkett Smith'], 'Columbia Pictures', ['biopic', 'sports movie', 'drama'], ['true story'], [N], [], []),
('Suicide Squad', '2016', 'David Ayer', ['Will Smith', 'Margot Robbie', 'Jared Leto', 'Viola Davis', 'Joel Kinnaman', 'Jai Courtney', 'Cara Delevingne'], 'Warner Bros.', ['superhero movie', 'action movie'], ['comic book'], [W], [], []),
('Six Degrees of Separation', '1993', 'Fred Schepisi', ['Will Smith', 'Stockard Channing', 'Donald Sutherland', 'Ian McKellen'], '', ['drama', 'comedy'], ['play or stage musical'], [N], [], []),
('Emancipation', '2022', 'Antoine Fuqua', ['Will Smith', 'Ben Foster'], '', ['drama', 'action movie', 'historical movie'], ['true story'], [], [], []),
('Krull', '1983', 'Peter Yates', ['Ken Marshall', 'Liam Neeson', 'Robbie Coltrane'], 'Columbia Pictures', ['fantasy movie', 'sci-fi movie'], [], [], [], []),
('The Marksman', '2021', 'Robert Lorenz', ['Liam Neeson'], '', ['action movie', 'thriller'], [], [], [], []),
('The Ice Road', '2021', 'Jonathan Hensleigh', ['Liam Neeson', 'Laurence Fishburne'], 'Netflix', ['action movie', 'thriller'], [], [], [], []),
('Memory', '2022', 'Martin Campbell', ['Liam Neeson', 'Guy Pearce', 'Monica Bellucci'], '', ['action movie', 'thriller'], ['remake', 'novel or book'], [], [], []),
('Still Alice', '2014', 'Richard Glatzer', ['Julianne Moore', 'Alec Baldwin', 'Kristen Stewart', 'Kate Bosworth'], '', ['drama'], ['novel or book'], [W, N], [], []),
('Love Lies Bleeding', '2024', 'Rose Glass', ['Kristen Stewart', "Katy O'Brian", 'Ed Harris', 'Dave Franco', 'Jena Malone'], 'A24', ['thriller', 'crime movie', 'romance'], [], [], [], []),
('Crimes of the Future', '2022', 'David Cronenberg', ['Viggo Mortensen', 'Léa Seydoux', 'Kristen Stewart'], '', ['sci-fi movie', 'horror movie'], [], [], [], []),
('Happiest Season', '2020', 'Clea DuVall', ['Kristen Stewart', 'Mackenzie Davis', 'Alison Brie', 'Aubrey Plaza', 'Dan Levy', 'Victor Garber'], '', ['Christmas movie', 'romance', 'comedy'], [], [], [], []),
('A Scanner Darkly', '2006', 'Richard Linklater', ['Keanu Reeves', 'Robert Downey Jr.', 'Woody Harrelson', 'Winona Ryder'], '', ['animated', 'sci-fi movie', 'thriller'], ['novel or book'], [], [], []),
('Lucas', '1986', 'David Seltzer', ['Corey Haim', 'Kerri Green', 'Charlie Sheen', 'Winona Ryder'], '20th Century Fox', ['romance', 'comedy', 'drama'], [], [], [], []),
('Great Balls of Fire!', '1989', 'Jim McBride', ['Dennis Quaid', 'Winona Ryder', 'Alec Baldwin'], '', ['biopic', 'drama'], ['true story', 'novel or book'], [], [], []),
('The Dilemma', '2011', 'Ron Howard', ['Vince Vaughn', 'Kevin James', 'Jennifer Connelly', 'Winona Ryder', 'Channing Tatum', 'Queen Latifah'], 'Universal', ['comedy', 'drama'], [], [], [], []),
('Fred Claus', '2007', 'David Dobkin', ['Vince Vaughn', 'Paul Giamatti', 'Miranda Richardson', 'John Michael Higgins', 'Rachel Weisz', 'Kathy Bates', 'Kevin Spacey', 'Elizabeth Banks'], 'Warner Bros.', ['Christmas movie', 'comedy'], [], [], [], []),
('Bad Santa 2', '2016', 'Mark Waters', ['Billy Bob Thornton', 'Kathy Bates', 'Tony Cox', 'Christina Hendricks'], '', ['Christmas movie', 'comedy', 'crime movie'], ['sequel'], [], [], []),
('The Highwaymen', '2019', 'John Lee Hancock', ['Kevin Costner', 'Woody Harrelson', 'Kathy Bates', 'John Carroll Lynch'], 'Netflix', ['crime movie', 'drama', 'historical movie'], ['true story'], [], [], []),
('On the Basis of Sex', '2018', 'Mimi Leder', ['Felicity Jones', 'Armie Hammer', 'Justin Theroux', 'Sam Waterston', 'Kathy Bates'], '', ['drama', 'biopic'], ['true story'], [], [], []),
('Tammy', '2014', 'Ben Falcone', ['Melissa McCarthy', 'Susan Sarandon', 'Allison Janney', 'Mark Duplass', 'Kathy Bates', 'Dan Aykroyd'], 'Warner Bros.', ['comedy'], [], [], [], []),
("Are You There God? It's Me, Margaret.", '2023', 'Kelly Fremon Craig', ['Abby Ryder Fortson', 'Rachel McAdams', 'Kathy Bates', 'Benny Safdie'], 'Lionsgate', ['comedy', 'drama'], ['novel or book'], [], [], []),
("Mr. Holland's Opus", '1995', 'Stephen Herek', ['Richard Dreyfuss', 'Glenne Headly', 'Olympia Dukakis', 'William H. Macy', 'Terrence Howard'], '', ['drama'], [], [N], ["Mr Holland's Opus"], []),
('Down and Out in Beverly Hills', '1986', 'Paul Mazursky', ['Nick Nolte', 'Richard Dreyfuss', 'Bette Midler', 'Little Richard'], '', ['comedy'], ['play or stage musical', 'remake'], [], [], []),
('Tin Men', '1987', 'Barry Levinson', ['Richard Dreyfuss', 'Danny DeVito', 'Barbara Hershey'], '', ['comedy', 'drama'], [], [], [], []),
('Another Stakeout', '1993', 'John Badham', ['Richard Dreyfuss', 'Emilio Estevez', "Rosie O'Donnell", 'Dennis Farina'], '', ['comedy', 'crime movie', 'action movie'], ['sequel'], [], [], []),
('Nuts', '1987', 'Martin Ritt', ['Barbra Streisand', 'Richard Dreyfuss', 'Karl Malden', 'Maureen Stapleton', 'Eli Wallach', 'Leslie Nielsen'], 'Warner Bros.', ['drama'], ['play or stage musical'], [], [], []),
('A Lot Like Love', '2005', 'Nigel Cole', ['Ashton Kutcher', 'Amanda Peet', 'Kathryn Hahn'], '', ['romance', 'comedy'], [], [], [], []),
('Saving Silverman', '2001', 'Dennis Dugan', ['Jason Biggs', 'Steve Zahn', 'Jack Black', 'Amanda Peet', 'Amanda Detmer'], 'Columbia Pictures', ['comedy'], [], [], [], []),
('The Crying Game', '1992', 'Neil Jordan', ['Stephen Rea', 'Miranda Richardson', 'Forest Whitaker', 'Jaye Davidson', 'Jim Broadbent'], '', ['thriller', 'crime movie', 'drama'], [], [W, N], [], []),
('Breakfast on Pluto', '2005', 'Neil Jordan', ['Cillian Murphy', 'Stephen Rea', 'Brendan Gleeson', 'Liam Neeson'], '', ['comedy', 'drama'], ['novel or book'], [], [], []),
('Greta', '2018', 'Neil Jordan', ['Isabelle Huppert', 'Chloë Grace Moretz', 'Maika Monroe', 'Stephen Rea'], '', ['thriller'], [], [], [], []),
('Nighthawks', '1981', 'Bruce Malmuth', ['Sylvester Stallone', 'Billy Dee Williams', 'Rutger Hauer', 'Lindsay Wagner'], 'Universal', ['action movie', 'crime movie', 'thriller'], [], [], [], []),
('Blind Fury', '1989', 'Phillip Noyce', ['Rutger Hauer'], '', ['action movie', 'martial arts movie'], [], [], [], []),
('Hobo with a Shotgun', '2011', 'Jason Eisener', ['Rutger Hauer'], '', ['action movie', 'thriller'], [], [], [], []),
('Valerian and the City of a Thousand Planets', '2017', 'Luc Besson', ['Dane DeHaan', 'Cara Delevingne', 'Clive Owen', 'Rihanna', 'Ethan Hawke', 'Rutger Hauer'], '', ['sci-fi movie', 'action movie'], ['comic book'], [], ['Valerian'], []),
('La Femme Nikita', '1990', 'Luc Besson', ['Anne Parillaud', 'Jean Reno', 'Jeanne Moreau'], '', ['action movie', 'thriller', 'crime movie'], [], [], ['Nikita'], []),
('Arthur and the Invisibles', '2006', 'Luc Besson', ['Freddie Highmore', 'Mia Farrow', 'Madonna', 'Snoop Dogg', 'David Bowie', 'Robert De Niro'], '', ['fantasy movie', 'animated'], ['novel or book'], [], ['Arthur and the Minimoys'], []),
('Subway', '1985', 'Luc Besson', ['Christopher Lambert', 'Isabelle Adjani', 'Jean Reno'], '', ['crime movie', 'thriller'], [], [], [], []),
('Anna', '2019', 'Luc Besson', ['Sasha Luss', 'Helen Mirren', 'Luke Evans', 'Cillian Murphy'], 'Lionsgate', ['action movie', 'thriller', 'spy movie'], [], [], [], []),
('Tucker: The Man and His Dream', '1988', 'Francis Ford Coppola', ['Jeff Bridges', 'Joan Allen', 'Martin Landau', 'Christian Slater'], 'Paramount', ['biopic', 'drama'], ['true story'], [N], ['Tucker'], []),
('EDtv', '1999', 'Ron Howard', ['Matthew McConaughey', 'Jenna Elfman', 'Woody Harrelson', 'Sally Kirkland', 'Martin Landau', 'Ellen DeGeneres', 'Elizabeth Hurley'], 'Universal', ['comedy'], [], [], ['Ed TV'], []),
('Fat City', '1972', 'John Huston', ['Stacy Keach', 'Jeff Bridges', 'Susan Tyrrell'], 'Columbia Pictures', ['sports movie', 'drama'], ['novel or book'], [N], [], []),
('Up in Smoke', '1978', 'Lou Adler', ['Cheech Marin', 'Tommy Chong', 'Stacy Keach'], 'Paramount', ['comedy'], [], [], ['Cheech and Chong Up in Smoke'], []),
('Undercover Brother', '2002', 'Malcolm D. Lee', ['Eddie Griffin', 'Chris Kattan', 'Denise Richards', 'Dave Chappelle', 'Neil Patrick Harris', 'Billy Dee Williams'], 'Universal', ['comedy', 'spy movie', 'action movie'], [], [], [], []),
('A Very Harold & Kumar 3D Christmas', '2011', 'Todd Strauss-Schulson', ['John Cho', 'Kal Penn', 'Neil Patrick Harris', 'Danny Trejo'], 'Warner Bros.', ['Christmas movie', 'comedy'], ['sequel'], [], ['A Very Harold and Kumar Christmas'], []),
('Girls Just Want to Have Fun', '1985', 'Alan Metter', ['Sarah Jessica Parker', 'Helen Hunt', 'Shannen Doherty'], '', ['comedy', 'romance'], [], [], [], []),
('Money Talks', '1997', 'Brett Ratner', ['Chris Tucker', 'Charlie Sheen', 'Heather Locklear', 'Paul Sorvino'], 'New Line Cinema', ['comedy', 'action movie', 'crime movie'], [], [], [], []),
('Dead Presidents', '1995', 'Allen Hughes', ['Larenz Tate', 'Keith David', 'Chris Tucker', 'Terrence Howard'], '', ['crime movie', 'drama', 'war movie'], [], [], [], []),
('The Creator', '2023', 'Gareth Edwards', ['John David Washington', 'Gemma Chan', 'Ken Watanabe', 'Allison Janney'], '', ['sci-fi movie', 'action movie'], [], [N], [], []),
('The Old Man & the Gun', '2018', 'David Lowery', ['Robert Redford', 'Casey Affleck', 'Danny Glover', 'Sissy Spacek', 'John David Washington', 'Tom Waits'], '', ['crime movie', 'comedy', 'drama'], ['true story'], [], ['The Old Man and the Gun'], []),
('The Piano Lesson', '2024', 'Malcolm Washington', ['Samuel L. Jackson', 'John David Washington', 'Danielle Deadwyler'], 'Netflix', ['drama'], ['play or stage musical'], [], [], []),
('War Machine', '2017', 'David Michôd', ['Brad Pitt', 'Anthony Michael Hall', 'Topher Grace', 'Will Poulter', 'Ben Kingsley'], 'Netflix', ['war movie', 'comedy'], ['novel or book'], [], [], []),
('Marcel the Shell with Shoes On', '2021', 'Dean Fleischer Camp', ['Jenny Slate', 'Isabella Rossellini'], 'A24', ['animated', 'comedy', 'drama'], [], [N], ['Marcel the Shell'], []),
('Obvious Child', '2014', 'Gillian Robespierre', ['Jenny Slate', 'Jake Lacy', 'Gaby Hoffmann', 'David Cross'], 'A24', ['romance', 'comedy'], [], [], [], []),
("The Bob's Burgers Movie", '2022', 'Loren Bouchard', ['H. Jon Benjamin', 'Kristen Schaal', 'Zach Galifianakis', 'Kevin Kline'], '', ['animated', 'comedy', 'musical'], [], [], ['Bobs Burgers'], []),
('Cuckoo', '2024', 'Tilman Singer', ['Hunter Schafer', 'Dan Stevens', 'Jessica Henwick'], '', ['horror movie'], [], [], [], []),
('M. Butterfly', '1993', 'David Cronenberg', ['Jeremy Irons', 'John Lone', 'Ian Richardson'], 'Warner Bros.', ['drama', 'romance'], ['play or stage musical'], [], [], []),
('Chicken Run', '2000', 'Nick Park', ['Mel Gibson', 'Julia Sawalha', 'Imelda Staunton', 'Miranda Richardson'], 'DreamWorks Animation', ['animated', 'comedy'], [], [], [], []),
('Paddington 2', '2018', 'Paul King', ['Ben Whishaw', 'Hugh Bonneville', 'Sally Hawkins', 'Hugh Grant', 'Brendan Gleeson', 'Julie Walters', 'Jim Broadbent', 'Peter Capaldi', 'Imelda Staunton'], 'Warner Bros.', ['comedy'], ['novel or book', 'sequel'], [], [], []),
('Pride', '2014', 'Matthew Warchus', ['Bill Nighy', 'Imelda Staunton', 'Dominic West', 'Paddy Considine', 'George MacKay', 'Andrew Scott'], '', ['comedy', 'drama', 'historical movie'], ['true story'], [], [], []),
('Another Year', '2010', 'Mike Leigh', ['Jim Broadbent', 'Lesley Manville', 'Ruth Sheen', 'Imelda Staunton'], '', ['drama', 'comedy'], [], [N], [], []),
('Downton Abbey: The Grand Finale', '2025', 'Simon Curtis', ['Hugh Bonneville', 'Michelle Dockery', 'Imelda Staunton', 'Paul Giamatti', 'Elizabeth McGovern'], '', ['drama', 'historical movie'], ['sequel'], [], [], []),
('Caught Stealing', '2025', 'Darren Aronofsky', ['Austin Butler', 'Zoë Kravitz', 'Regina King', 'Matt Smith', 'Liev Schreiber', "Vincent D'Onofrio", 'Bad Bunny'], 'Columbia Pictures', ['crime movie', 'thriller', 'comedy'], ['novel or book'], [], [], []),
('Death Proof', '2007', 'Quentin Tarantino', ['Kurt Russell', 'Rosario Dawson', 'Zoë Bell', 'Mary Elizabeth Winstead', 'Rose McGowan'], '', ['thriller', 'action movie'], [], [], [], []),
('Femme Fatale', '2002', 'Brian De Palma', ['Rebecca Romijn', 'Antonio Banderas'], '', ['thriller', 'crime movie'], [], [], [], []),
('Raising Cain', '1992', 'Brian De Palma', ['John Lithgow', 'Lolita Davidovich', 'Steven Bauer'], 'Universal', ['thriller', 'horror movie'], [], [], [], []),
('Phantom of the Paradise', '1974', 'Brian De Palma', ['Paul Williams', 'William Finley', 'Jessica Harper'], '20th Century Fox', ['musical', 'horror movie', 'comedy'], [], [N], [], []),
('The Fury', '1978', 'Brian De Palma', ['Kirk Douglas', 'John Cassavetes', 'Amy Irving'], '20th Century Fox', ['horror movie', 'thriller'], ['novel or book'], [], [], []),
("Pee-wee's Big Adventure", '1985', 'Tim Burton', ['Paul Reubens', 'Elizabeth Daily'], 'Warner Bros.', ['comedy'], [], [], ['Pee Wees Big Adventure'], []),
('Repo! The Genetic Opera', '2008', 'Darren Lynn Bousman', ['Alexa Vega', 'Paul Sorvino', 'Anthony Head', 'Paris Hilton'], 'Lionsgate', ['horror movie', 'musical'], ['play or stage musical'], [], ['Repo'], []),
('Elle', '2016', 'Paul Verhoeven', ['Isabelle Huppert'], '', ['thriller', 'drama'], ['novel or book'], [N], [], []),
('Benedetta', '2021', 'Paul Verhoeven', ['Virginie Efira', 'Charlotte Rampling'], '', ['drama', 'historical movie'], ['true story', 'novel or book'], [], [], []),
('Priscilla', '2023', 'Sofia Coppola', ['Cailee Spaeny', 'Jacob Elordi'], 'A24', ['biopic', 'drama', 'romance'], ['true story', 'novel or book'], [], [], []),
('The Sure Thing', '1985', 'Rob Reiner', ['John Cusack', 'Daphne Zuniga', 'Anthony Edwards', 'Tim Robbins'], '', ['romance', 'comedy'], [], [], [], []),
('Ghosts of Mississippi', '1996', 'Rob Reiner', ['Alec Baldwin', 'Whoopi Goldberg', 'James Woods', 'Craig T. Nelson'], 'Columbia Pictures', ['drama'], ['true story'], [N], [], []),
('North', '1994', 'Rob Reiner', ['Elijah Wood', 'Bruce Willis', 'Jason Alexander', 'Julia Louis-Dreyfus', 'Dan Aykroyd', 'Kathy Bates', 'Scarlett Johansson'], 'Columbia Pictures', ['comedy'], ['novel or book'], [], [], []),
('The Story of Us', '1999', 'Rob Reiner', ['Bruce Willis', 'Michelle Pfeiffer', 'Rita Wilson', 'Rob Reiner'], 'Universal', ['romance', 'comedy', 'drama'], [], [], [], []),
('Spinal Tap II: The End Continues', '2025', 'Rob Reiner', ['Christopher Guest', 'Michael McKean', 'Harry Shearer', 'Rob Reiner', 'Paul McCartney', 'Elton John'], '', ['comedy'], ['sequel'], [], ['Spinal Tap 2'], []),
('Cherry', '2021', 'Anthony Russo', ['Tom Holland', 'Ciara Bravo'], '', ['crime movie', 'drama', 'war movie'], ['novel or book'], [], [], ['was directed by Joe Russo']),
('The Electric State', '2025', 'Anthony Russo', ['Millie Bobby Brown', 'Chris Pratt', 'Ke Huy Quan', 'Stanley Tucci', 'Giancarlo Esposito', 'Jenny Slate', 'Woody Harrelson', 'Anthony Mackie'], 'Netflix', ['sci-fi movie', 'action movie'], ['novel or book'], [], [], ['was directed by Joe Russo']),
('Welcome to Collinwood', '2002', 'Anthony Russo', ['William H. Macy', 'Sam Rockwell', 'Luis Guzmán', 'George Clooney', 'Jennifer Esposito'], 'Warner Bros.', ['comedy', 'crime movie'], ['remake'], [], [], ['was directed by Joe Russo']),
('Snow White', '2025', 'Marc Webb', ['Rachel Zegler', 'Gal Gadot', 'Andrew Burnap'], '', ['musical', 'fantasy movie'], ['remake'], [], [], []),
('The 400 Blows', '1959', 'François Truffaut', ['Jean-Pierre Léaud'], '', ['drama'], [], [N], [], []),
('House on Haunted Hill', '1959', 'William Castle', ['Vincent Price'], '', ['horror movie'], [], [], [], []),
("Darby O'Gill and the Little People", '1959', 'Robert Stevenson', ['Sean Connery', 'Albert Sharpe', 'Janet Munro'], '', ['fantasy movie'], ['novel or book'], [], [], []),
('The Shaggy Dog', '1959', 'Charles Barton', ['Fred MacMurray', 'Tommy Kirk', 'Annette Funicello'], '', ['comedy', 'fantasy movie'], ['novel or book'], [], [], []),
('Das Boot', '1981', 'Wolfgang Petersen', ['Jürgen Prochnow'], '', ['war movie', 'drama', 'historical movie'], ['novel or book'], [N], [], []),
('Stripes', '1981', 'Ivan Reitman', ['Bill Murray', 'Harold Ramis', 'Warren Oates', 'P. J. Soles', 'Sean Young', 'John Candy', 'John Larroquette', 'Judge Reinhold'], 'Columbia Pictures', ['comedy'], [], [], [], []),
('Thief', '1981', 'Michael Mann', ['James Caan', 'Tuesday Weld', 'Willie Nelson', 'Jim Belushi', 'Dennis Farina'], '', ['crime movie', 'thriller'], ['novel or book'], [], [], []),
('Gallipoli', '1981', 'Peter Weir', ['Mel Gibson', 'Mark Lee'], '', ['war movie', 'drama', 'historical movie'], [], [], [], []),
('Scanners', '1981', 'David Cronenberg', ['Michael Ironside', 'Patrick McGoohan', "Jennifer O'Neill"], '', ['sci-fi movie', 'horror movie'], [], [], [], []),
('Mommie Dearest', '1981', 'Frank Perry', ['Faye Dunaway', 'Diana Scarwid'], 'Paramount', ['biopic', 'drama'], ['true story', 'novel or book'], [], [], []),
('Taps', '1981', 'Harold Becker', ['George C. Scott', 'Timothy Hutton', 'Tom Cruise', 'Sean Penn', 'Ronny Cox', 'Giancarlo Esposito'], '20th Century Fox', ['drama'], ['novel or book'], [], [], []),
('The Great Muppet Caper', '1981', 'Jim Henson', ['Charles Grodin', 'Diana Rigg', 'Jim Henson', 'Frank Oz'], '', ['comedy', 'musical'], ['sequel'], [N], [], []),
('My Bloody Valentine', '1981', 'George Mihalka', [], 'Paramount', ['horror movie'], [], [], [], []),
('Black Bag', '2025', 'Steven Soderbergh', ['Cate Blanchett', 'Michael Fassbender', 'Marisa Abela', 'Tom Burke', 'Naomie Harris', 'Regé-Jean Page', 'Pierce Brosnan'], '', ['spy movie', 'thriller'], [], [], [], []),
('Black Dynamite', '2009', 'Scott Sanders', ['Michael Jai White', 'Arsenio Hall', 'Tommy Davidson'], '', ['comedy', 'action movie', 'martial arts movie'], [], [], [], []),
('Black Narcissus', '1947', 'Michael Powell', ['Deborah Kerr', 'Jean Simmons', 'David Farrar'], '', ['drama'], ['novel or book'], [W], [], []),
('Black Sheep', '1996', 'Penelope Spheeris', ['Chris Farley', 'David Spade', 'Tim Matheson', 'Christine Ebersole', 'Gary Busey'], 'Paramount', ['comedy', 'political movie'], [], [], [], []),
('The Black Stallion', '1979', 'Carroll Ballard', ['Kelly Reno', 'Mickey Rooney', 'Teri Garr'], '', ['drama', 'sports movie'], ['novel or book'], [N], [], []),
('Rock Star', '2001', 'Stephen Herek', ['Mark Wahlberg', 'Jennifer Aniston', 'Dominic West'], 'Warner Bros.', ['comedy', 'drama'], [], [], [], []),
('Lone Star', '1996', 'John Sayles', ['Chris Cooper', 'Kris Kristofferson', 'Matthew McConaughey', 'Elizabeth Peña', 'Frances McDormand'], '', ['mystery', 'western', 'drama'], [], [N], [], []),
('The Last Unicorn', '1982', 'Jules Bass', ['Mia Farrow', 'Alan Arkin', 'Jeff Bridges', 'Angela Lansbury', 'Christopher Lee'], '', ['animated', 'fantasy movie'], ['novel or book'], [], [], []),
('The Last Airbender', '2010', 'M. Night Shyamalan', ['Noah Ringer', 'Dev Patel', 'Nicola Peltz', 'Jackson Rathbone'], 'Paramount', ['fantasy movie', 'action movie', 'martial arts movie'], [], [], ['Avatar The Last Airbender'], []),
('The Last Waltz', '1978', 'Martin Scorsese', ['Bob Dylan', 'Neil Young', 'Joni Mitchell', 'Eric Clapton'], '', ['documentary'], [], [], [], []),
('The Last Starfighter', '1984', 'Nick Castle', ['Lance Guest', 'Robert Preston', "Dan O'Herlihy"], 'Universal', ['sci-fi movie', 'action movie'], [], [], [], []),
('The Last Black Man in San Francisco', '2019', 'Joe Talbot', ['Jimmie Fails', 'Jonathan Majors', 'Danny Glover', 'Tichina Arnold'], 'A24', ['drama'], [], [], [], []),
('Last Night in Soho', '2021', 'Edgar Wright', ['Thomasin McKenzie', 'Anya Taylor-Joy', 'Matt Smith', 'Diana Rigg', 'Terence Stamp'], '', ['horror movie', 'thriller', 'mystery'], [], [], [], []),
('The Last Voyage of the Demeter', '2023', 'André Øvredal', ['Corey Hawkins', 'Aisling Franciosi', 'Liam Cunningham', 'David Dastmalchian'], 'Universal', ['horror movie'], ['novel or book'], [], [], []),
('The Kid Who Would Be King', '2019', 'Joe Cornish', ['Louis Ashbourne Serkis', 'Rebecca Ferguson', 'Patrick Stewart', 'Angus Imrie'], '20th Century Fox', ['fantasy movie'], [], [], [], []),
('American Fiction', '2023', 'Cord Jefferson', ['Jeffrey Wright', 'Tracee Ellis Ross', 'Issa Rae', 'Sterling K. Brown', 'John Ortiz'], '', ['comedy', 'drama'], ['novel or book'], [W, N], [], []),
('American Animals', '2018', 'Bart Layton', ['Evan Peters', 'Barry Keoghan', 'Blake Jenner', 'Ann Dowd'], '', ['crime movie', 'drama'], ['true story'], [], [], []),
('American Splendor', '2003', 'Shari Springer Berman', ['Paul Giamatti', 'Hope Davis', 'Judah Friedlander'], '', ['biopic', 'comedy', 'drama'], ['comic book', 'true story'], [N], [], []),
('American Underdog', '2021', 'Andrew Erwin', ['Zachary Levi', 'Anna Paquin', 'Dennis Quaid'], 'Lionsgate', ['sports movie', 'biopic', 'drama'], ['true story'], [], [], []),
('Wet Hot American Summer', '2001', 'David Wain', ['Janeane Garofalo', 'David Hyde Pierce', 'Paul Rudd', 'Bradley Cooper', 'Amy Poehler', 'Elizabeth Banks', 'Molly Shannon', 'Michael Showalter'], '', ['comedy'], [], [], [], []),
('A Trip to the Moon', '1902', 'Georges Méliès', ['Georges Méliès'], '', ['sci-fi movie', 'fantasy movie'], [], [], [], []),
('Blue Moon', '2025', 'Richard Linklater', ['Ethan Hawke', 'Margaret Qualley', 'Bobby Cannavale', 'Andrew Scott'], '', ['drama', 'comedy', 'biopic'], ['true story'], [], [], []),
]
d = json.load(open(f'{repo}/data/movies.json')); C = d['cats']
lab = {l: i for i, (t, l) in enumerate(C)}
ix = {}
for i, p in enumerate(d['players']): ix.setdefault((nz(p[0]), str(p[1])), i)
def add(p, l):
    i = lab.get(l)
    if i is not None and i not in p[4]: p[4].append(i); p[4].sort()
n = 0
for t, y, dr, cast, co, gen, bas, osc, al, ser in F:
    if (nz(t), y) in ix: continue
    p = [t, y, 'Dir. ' + dr, 1, []]
    if al: p.append(' / '.join(al))
    add(p, 'was directed by ' + dr)
    for c in cast: add(p, 'stars ' + c)
    if co: add(p, 'was made or released by ' + co)
    for g in gen: add(p, g if g.startswith('is ') else ('is ' + g if g == 'animated' else ('is an ' if g[0] in 'aeiou' else 'is a ') + g))
    for b in bas: add(p, 'is a remake' if b == 'remake' else 'is a sequel' if b == 'sequel' else 'is based on a ' + b)
    if W in osc: add(p, 'won at least one Oscar')
    if N in osc or W in osc: add(p, 'was nominated for at least one Oscar')
    if BP in osc: add(p, 'won Best Picture at the Oscars')
    for s in ser: add(p, s)
    add(p, 'came out in the %ds' % (int(y) // 10 * 10)); add(p, 'came out in ' + y)
    tt = re.sub(r'^(The|A|An) ', '', t); add(p, 'has a title starting with %s (ignoring The, A or An)' % tt[0].upper())
    if t.startswith('The '): add(p, 'has a title starting with "The"')
    if len(t.split()) == 1: add(p, 'has a one-word title')
    for l in lab:
        m = re.match(r'has "(\w+)" in the title', l)
        if m and m.group(1).lower() in nz(t).split(): add(p, l)
    d['players'].append(p); n += 1
    print(t, '|', '; '.join(C[i][1] for i in p[4]))
open(f'{repo}/data/movies.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); print('added', n)
