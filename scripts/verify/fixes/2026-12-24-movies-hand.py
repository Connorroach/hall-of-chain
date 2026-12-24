"""Famous movies the data lacked (daily check 2026-12-24/25: Tom Hanks, John Landis, Soderbergh, McConaughey, 1978, 1981, 1982, "Day"/"World" titles...).
Adds each film with year, director, cast, studio, genre, source and Oscar facts, using only categories that already exist (no new questions).
A film already in the data (same title, year within one) only gains the director, cast and franchise listed here. Idempotent.
Usage: python3 2026-12-24-movies-hand.py <repo>"""
import json, re, sys, unicodedata
repo = sys.argv[1]
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
W, N, BP = 'won', 'nom', 'bp'
U, PA, WB, CO, FX, NL, MG, LG, NF, A24 = 'Universal', 'Paramount', 'Warner Bros.', 'Columbia Pictures', '20th Century Fox', 'New Line Cinema', 'Metro-Goldwyn-Mayer', 'Lionsgate', 'Netflix', 'A24'
c, d, r, t, h, a, s = 'comedy', 'drama', 'romance', 'thriller', 'horror movie', 'action movie', 'sci-fi movie'
cr, m, f, w, bio, his, fam, my, adv, sp, wst, an, sup, doc = 'crime movie', 'musical', 'fantasy movie', 'war movie', 'biopic', 'historical movie', 'family movie', 'mystery', 'adventure movie', 'sports movie', 'western', 'animated', 'superhero movie', 'documentary'
NB, TS, PL, CB = 'novel or book', 'true story', 'play or stage musical', 'comic book'
# title, year, director, cast, studio, genres, based-on, oscars, aliases, franchise
F = [
('Animal House', '1978', 'John Landis', ['John Belushi', 'Tim Matheson', 'Karen Allen', 'Kevin Bacon', 'Donald Sutherland', 'Tom Hulce', 'Peter Riegert'], U, [c], [], [], ["National Lampoon's Animal House"], []),
('Spies Like Us', '1985', 'John Landis', ['Chevy Chase', 'Dan Aykroyd', 'Donna Dixon'], WB, [c, 'spy movie'], [], [], [], []),
('Into the Night', '1985', 'John Landis', ['Jeff Goldblum', 'Michelle Pfeiffer', 'Dan Aykroyd'], U, [c, t], [], [], [], []),
('Innocent Blood', '1992', 'John Landis', ['Anne Parillaud', 'Anthony LaPaglia', 'Robert Loggia', 'Don Rickles'], WB, [h, c, cr], [], [], [], []),
('Blues Brothers 2000', '1998', 'John Landis', ['Dan Aykroyd', 'John Goodman', 'Joe Morton', 'Aretha Franklin'], U, [c, m], ['sequel'], [], [], []),
('The Kentucky Fried Movie', '1977', 'John Landis', ['Donald Sutherland', 'Bill Bixby', 'George Lazenby'], '', [c], [], [], ['Kentucky Fried Movie'], []),
('Dragnet', '1987', 'Tom Mankiewicz', ['Dan Aykroyd', 'Tom Hanks', 'Christopher Plummer', 'Harry Morgan', 'Alexandra Paul'], U, [c, cr], [], [], [], []),
('Punchline', '1988', 'David Seltzer', ['Tom Hanks', 'Sally Field', 'John Goodman'], CO, [c, d], [], [], [], []),
('Volunteers', '1985', 'Nicholas Meyer', ['Tom Hanks', 'John Candy', 'Rita Wilson'], '', [c], [], [], [], []),
('Nothing in Common', '1986', 'Garry Marshall', ['Tom Hanks', 'Jackie Gleason', 'Eva Marie Saint', 'Sela Ward'], '', [c, d], [], [], [], []),
('The Man with One Red Shoe', '1985', 'Stan Dragoti', ['Tom Hanks', 'Dabney Coleman', 'Lori Singer', 'Carrie Fisher', 'Jim Belushi'], FX, [c, 'spy movie'], ['remake'], [], [], []),
('Colossal', '2016', 'Nacho Vigalondo', ['Anne Hathaway', 'Jason Sudeikis', 'Dan Stevens', 'Tim Blake Nelson'], '', [c, s], [], [], [], []),
('Armageddon Time', '2022', 'James Gray', ['Anne Hathaway', 'Jeremy Strong', 'Anthony Hopkins'], '', [d], [], [], [], []),
('Eileen', '2023', 'William Oldroyd', ['Thomasin McKenzie', 'Anne Hathaway', 'Shea Whigham'], '', [t, d], [NB], [], [], []),
('Passengers', '2008', 'Rodrigo García', ['Anne Hathaway', 'Patrick Wilson', 'David Morse', 'Dianne Wiest'], '', [t, my], [], [], [], []),
('Stop Making Sense', '1984', 'Jonathan Demme', [], '', [doc], [], [], [], []),
('Beloved', '1998', 'Jonathan Demme', ['Oprah Winfrey', 'Danny Glover', 'Thandiwe Newton', 'Kimberly Elise'], '', [d], [NB], [N], [], []),
('Melvin and Howard', '1980', 'Jonathan Demme', ['Paul Le Mat', 'Jason Robards', 'Mary Steenburgen'], U, [c, d], [], [W, N], [], []),
('Ricki and the Flash', '2015', 'Jonathan Demme', ['Meryl Streep', 'Kevin Kline', 'Mamie Gummer', 'Sebastian Stan'], '', [c, d], [], [], [], []),
('Machine Gun Preacher', '2011', 'Marc Forster', ['Gerard Butler', 'Michelle Monaghan', 'Michael Shannon'], '', [a, d, bio], [TS], [], [], []),
('Stay', '2005', 'Marc Forster', ['Ewan McGregor', 'Naomi Watts', 'Ryan Gosling'], FX, [t, my], [], [], [], []),
('Waterworld', '1995', 'Kevin Reynolds', ['Kevin Costner', 'Dennis Hopper', 'Jeanne Tripplehorn'], U, [s, a, adv], [], [N], [], []),
("The World's End", '2013', 'Edgar Wright', ['Simon Pegg', 'Nick Frost', 'Martin Freeman', 'Paddy Considine', 'Eddie Marsan', 'Rosamund Pike'], U, [c, s], [], [], [], []),
('Seeking a Friend for the End of the World', '2012', 'Lorene Scafaria', ['Steve Carell', 'Keira Knightley'], '', [c, d, r], [], [], [], []),
('Cool World', '1992', 'Ralph Bakshi', ['Kim Basinger', 'Gabriel Byrne', 'Brad Pitt'], PA, [f, c], [], [], [], []),
('The Worst Person in the World', '2021', 'Joachim Trier', ['Renate Reinsve'], '', [c, d, r], [], [N], [], []),
('The World According to Garp', '1982', 'George Roy Hill', ['Robin Williams', 'Glenn Close', 'John Lithgow', 'Mary Beth Hurt'], WB, [c, d], [NB], [N], [], []),
("The World's Fastest Indian", '2005', 'Roger Donaldson', ['Anthony Hopkins'], '', [sp, bio, d], [TS], [], [], []),
('The Scorpion King', '2002', 'Chuck Russell', ['Dwayne Johnson', 'Michael Clarke Duncan', 'Kelly Hu'], U, [a, adv, f], [], [], [], ['is part of The Mummy franchise']),
('King Arthur: Legend of the Sword', '2017', 'Guy Ritchie', ['Charlie Hunnam', 'Jude Law', 'Djimon Hounsou', 'Eric Bana', 'Annabelle Wallis'], WB, [a, f, adv], [], [], [], []),
('Tag', '2018', 'Jeff Tomsic', ['Ed Helms', 'Jon Hamm', 'Jeremy Renner', 'Jake Johnson', 'Hannibal Buress', 'Annabelle Wallis', 'Isla Fisher'], NL, [c], [TS], [], [], []),
('Horrible Bosses', '2011', 'Seth Gordon', ['Jason Bateman', 'Charlie Day', 'Jason Sudeikis', 'Jennifer Aniston', 'Colin Farrell', 'Kevin Spacey', 'Jamie Foxx'], NL, [c, cr], [], [], [], []),
('Horrible Bosses 2', '2014', 'Sean Anders', ['Jason Bateman', 'Charlie Day', 'Jason Sudeikis', 'Jennifer Aniston', 'Jamie Foxx', 'Chris Pine', 'Christoph Waltz', 'Kevin Spacey'], NL, [c, cr], ['sequel'], [], [], []),
('Outbreak', '1995', 'Wolfgang Petersen', ['Dustin Hoffman', 'Rene Russo', 'Morgan Freeman', 'Cuba Gooding Jr.', 'Kevin Spacey', 'Patrick Dempsey', 'Donald Sutherland'], WB, [t, 'disaster movie'], [], [], [], []),
('Beyond the Sea', '2004', 'Kevin Spacey', ['Kevin Spacey', 'Kate Bosworth', 'John Goodman', 'Bob Hoskins'], LG, [m, bio, d], [TS], [], [], []),
('Swimming with Sharks', '1994', 'George Huang', ['Kevin Spacey', 'Frank Whaley', 'Benicio del Toro'], '', [c], [], [], [], []),
('The Ref', '1994', 'Ted Demme', ['Denis Leary', 'Judy Davis', 'Kevin Spacey'], '', [c, cr], [], [], [], []),
('Breezy', '1973', 'Clint Eastwood', ['William Holden', 'Kay Lenz'], U, [r, d], [], [], [], []),
('The Punisher', '2004', 'Jonathan Hensleigh', ['Thomas Jane', 'John Travolta', 'Rebecca Romijn', 'Laura Harring'], LG, [sup, a, cr], [CB], [], [], []),
('Punisher: War Zone', '2008', 'Lexi Alexander', ['Ray Stevenson', 'Dominic West'], LG, [sup, a, cr], [CB], [], [], []),
('The Spirit', '2008', 'Frank Miller', ['Gabriel Macht', 'Samuel L. Jackson', 'Scarlett Johansson', 'Eva Mendes', 'Sarah Paulson'], LG, [sup, a, cr], [CB], [], [], []),
('My Super Ex-Girlfriend', '2006', 'Ivan Reitman', ['Uma Thurman', 'Luke Wilson', 'Anna Faris', 'Rainn Wilson'], FX, [sup, c, r], [], [], [], []),
('Zoom', '2006', 'Peter Hewitt', ['Tim Allen', 'Courteney Cox', 'Chevy Chase', 'Spencer Breslin', 'Kate Mara'], CO, [sup, c, fam], [], [], ['Zoom: Academy for Superheroes'], []),
('Super', '2010', 'James Gunn', ['Rainn Wilson', 'Elliot Page', 'Liv Tyler', 'Kevin Bacon', 'Nathan Fillion'], '', [sup, c], [], [], [], []),
('Steel', '1997', 'Kenneth Johnson', ["Shaquille O'Neal", 'Judd Nelson', 'Annabeth Gish'], WB, [sup, a], [CB], [], [], []),
('The Meteor Man', '1993', 'Robert Townsend', ['Robert Townsend', 'James Earl Jones', 'Bill Cosby'], MG, [sup, c], [], [], ['Meteor Man'], []),
('Swamp Thing', '1982', 'Wes Craven', ['Louis Jourdan', 'Adrienne Barbeau', 'Ray Wise'], '', [sup, h, s], [CB], [], [], []),
('Thunder Force', '2021', 'Ben Falcone', ['Melissa McCarthy', 'Octavia Spencer', 'Jason Bateman', 'Bobby Cannavale'], NF, [sup, c, a], [], [], [], []),
('We Can Be Heroes', '2020', 'Robert Rodriguez', ['Priyanka Chopra', 'Pedro Pascal', 'Christian Slater', 'YaYa Gosselin'], NF, [sup, fam, a], ['sequel'], [], [], []),
('Samaritan', '2022', 'Julius Avery', ['Sylvester Stallone', 'Javon Walton'], MG, [sup, a], [], [], [], []),
('Remember the Titans', '2000', 'Boaz Yakin', ['Denzel Washington', 'Will Patton', 'Ryan Gosling', 'Hayden Panettiere', 'Kate Bosworth', 'Donald Faison', 'Wood Harris'], '', [sp, d, bio], [TS], [], [], []),
('Half Nelson', '2006', 'Ryan Fleck', ['Ryan Gosling', 'Anthony Mackie', 'Shareeka Epps'], '', [d], [], [N], [], []),
('All Good Things', '2010', 'Andrew Jarecki', ['Ryan Gosling', 'Kirsten Dunst', 'Frank Langella', 'Kristen Wiig'], '', [cr, d, my], [TS], [], [], []),
('The Brothers McMullen', '1995', 'Edward Burns', ['Edward Burns', 'Connie Britton', 'Mike McGlone'], '', [c, d, r], [], [], [], []),
('Confidence', '2003', 'James Foley', ['Edward Burns', 'Rachel Weisz', 'Andy Garcia', 'Dustin Hoffman', 'Paul Giamatti'], LG, [cr, t], [], [], [], []),
('One Missed Call', '2008', 'Eric Valette', ['Shannyn Sossamon', 'Edward Burns'], WB, [h], ['remake'], [], [], []),
('A Sound of Thunder', '2005', 'Peter Hyams', ['Edward Burns', 'Catherine McCormack', 'Ben Kingsley'], WB, [s, t], [], [], [], []),
('Alex Cross', '2012', 'Rob Cohen', ['Tyler Perry', 'Edward Burns', 'Matthew Fox', 'Jean Reno'], LG, [cr, t, a], [NB], [], [], []),
('Man on a Ledge', '2012', 'Asger Leth', ['Sam Worthington', 'Elizabeth Banks', 'Jamie Bell', 'Anthony Mackie', 'Edward Burns', 'Ed Harris'], '', [t, cr], [], [], [], []),
('Every Which Way but Loose', '1978', 'James Fargo', ['Clint Eastwood', 'Sondra Locke', 'Ruth Gordon'], WB, [c, a], [], [], [], []),
('Watership Down', '1978', 'Martin Rosen', ['John Hurt'], '', [an, adv, d], [NB], [], [], []),
('Foul Play', '1978', 'Colin Higgins', ['Goldie Hawn', 'Chevy Chase', 'Burgess Meredith', 'Dudley Moore'], PA, [c, t, my, r], [], [N], [], []),
('Death on the Nile', '1978', 'John Guillermin', ['Peter Ustinov', 'Bette Davis', 'Mia Farrow', 'Maggie Smith', 'Angela Lansbury', 'Jane Birkin', 'David Niven'], PA, [my, cr], [NB], [W, N], [], []),
('California Suite', '1978', 'Herbert Ross', ['Jane Fonda', 'Alan Alda', 'Maggie Smith', 'Michael Caine', 'Walter Matthau', 'Richard Pryor', 'Bill Cosby'], CO, [c], [PL], [W, N], [], []),
('The Buddy Holly Story', '1978', 'Steve Rash', ['Gary Busey'], CO, [bio, d], [TS], [W, N], [], []),
('Damien: Omen II', '1978', 'Don Taylor', ['William Holden', 'Lee Grant'], FX, [h], ['sequel'], [], ['Damien', 'Omen II'], []),
('Hooper', '1978', 'Hal Needham', ['Burt Reynolds', 'Sally Field', 'Jan-Michael Vincent'], WB, [a, c], [], [N], [], []),
('Eyes of Laura Mars', '1978', 'Irvin Kershner', ['Faye Dunaway', 'Tommy Lee Jones', 'Brad Dourif'], CO, [t, h, my], [], [], [], []),
('Revenge of the Pink Panther', '1978', 'Blake Edwards', ['Peter Sellers', 'Herbert Lom', 'Dyan Cannon'], '', [c, cr], ['sequel'], [], [], []),
('Attack of the Killer Tomatoes', '1978', 'John DeBello', [], '', [c, h, s], [], [], ['Attack of the Killer Tomatoes!'], []),
('Return from Witch Mountain', '1978', 'John Hough', ['Bette Davis', 'Christopher Lee'], '', [fam, s, adv], ['sequel'], [], [], []),
('The 36th Chamber of Shaolin', '1978', 'Lau Kar-leung', ['Gordon Liu'], '', ['martial arts movie', a], [], [], ['Master Killer'], []),
('I Spit on Your Grave', '1978', 'Meir Zarchi', ['Camille Keaton'], '', [h, t], [], [], ['Day of the Woman'], []),
('Pink Floyd – The Wall', '1982', 'Alan Parker', ['Bob Geldof', 'Bob Hoskins'], MG, [m, d], [], [], ['Pink Floyd: The Wall', 'The Wall'], []),
('Bugsy Malone', '1976', 'Alan Parker', ['Jodie Foster', 'Scott Baio'], '', [m, c, cr, fam], [], [N], [], []),
("Angela's Ashes", '1999', 'Alan Parker', ['Emily Watson', 'Robert Carlyle'], PA, [d], [NB, TS], [N], [], []),
('Shoot the Moon', '1982', 'Alan Parker', ['Albert Finney', 'Diane Keaton', 'Karen Allen'], MG, [d], [], [], [], []),
('The Road to Wellville', '1994', 'Alan Parker', ['Anthony Hopkins', 'Bridget Fonda', 'Matthew Broderick', 'John Cusack', 'Dana Carvey'], CO, [c], [NB], [], [], []),
('Desperately Seeking Susan', '1985', 'Susan Seidelman', ['Rosanna Arquette', 'Madonna', 'Aidan Quinn', 'Laurie Metcalf'], '', [c, r], [], [], [], []),
("Who's That Girl", '1987', 'James Foley', ['Madonna', 'Griffin Dunne'], WB, [c, r], [], [], [], []),
('Shanghai Surprise', '1986', 'Jim Goddard', ['Sean Penn', 'Madonna'], MG, [adv, c, r], [NB], [], [], []),
('Body of Evidence', '1993', 'Uli Edel', ['Madonna', 'Willem Dafoe', 'Joe Mantegna', 'Julianne Moore', 'Anne Archer'], MG, [t, 'courtroom or legal movie'], [], [], [], []),
('Swept Away', '2002', 'Guy Ritchie', ['Madonna', 'Adriano Giannini', 'Bruce Greenwood', 'Elizabeth Banks'], '', [r, c], ['remake'], [], [], []),
('Pacific Rim Uprising', '2018', 'Steven S. DeKnight', ['John Boyega', 'Scott Eastwood', 'Cailee Spaeny', 'Charlie Day', 'Burn Gorman', 'Rinko Kikuchi'], 'Legendary', [s, a], ['sequel'], [], ['Pacific Rim: Uprising'], []),
('High Life', '2018', 'Claire Denis', ['Robert Pattinson', 'Juliette Binoche', 'Mia Goth', 'André Benjamin'], A24, [s, d], [], [], [], []),
('The Rover', '2014', 'David Michôd', ['Guy Pearce', 'Robert Pattinson'], A24, [cr, d, t], [], [], [], []),
('Maps to the Stars', '2014', 'David Cronenberg', ['Julianne Moore', 'Mia Wasikowska', 'John Cusack', 'Robert Pattinson', 'Carrie Fisher'], '', [d, 'satire'], [], [], [], []),
('Bel Ami', '2012', 'Declan Donnellan', ['Robert Pattinson', 'Uma Thurman', 'Kristin Scott Thomas', 'Christina Ricci'], '', [d, r], [NB], [], [], []),
('Damsel', '2018', 'David Zellner', ['Robert Pattinson', 'Mia Wasikowska'], '', [c, wst], [], [], [], []),
('One Life', '2023', 'James Hawes', ['Anthony Hopkins', 'Johnny Flynn', 'Helena Bonham Carter', 'Jonathan Pryce'], '', [bio, d, his], [TS], [], [], []),
('Titus', '1999', 'Julie Taymor', ['Anthony Hopkins', 'Jessica Lange', 'Alan Cumming', 'Jonathan Rhys Meyers'], '', [d, his], [PL], [N], [], []),
('Instinct', '1999', 'Jon Turteltaub', ['Anthony Hopkins', 'Cuba Gooding Jr.', 'Donald Sutherland', 'Maura Tierney'], '', [t, d], [], [], [], []),
('Bad Company', '2002', 'Joel Schumacher', ['Anthony Hopkins', 'Chris Rock'], '', [a, c, 'spy movie'], [], [], [], []),
('The Day of the Jackal', '1973', 'Fred Zinnemann', ['Edward Fox', 'Michael Lonsdale'], U, [t, 'political movie'], [NB], [N], [], []),
('Alexander and the Terrible, Horrible, No Good, Very Bad Day', '2014', 'Miguel Arteta', ['Steve Carell', 'Jennifer Garner', 'Ed Oxenbould'], '', [c, fam], [NB], [], [], []),
('Yes Day', '2021', 'Miguel Arteta', ['Jennifer Garner', 'Édgar Ramírez', 'Jenna Ortega'], NF, [c, fam], [NB], [], [], []),
('Day Shift', '2022', 'J. J. Perry', ['Jamie Foxx', 'Dave Franco', 'Snoop Dogg'], NF, [a, c, h], [], [], [], []),
('Day for Night', '1973', 'François Truffaut', ['Jacqueline Bisset', 'Jean-Pierre Léaud'], '', [c, d], [], [W, N], [], []),
('Play Dirty', '2025', 'Shane Black', ['Mark Wahlberg', 'LaKeith Stanfield', 'Rosa Salazar', 'Tony Shalhoub'], '', [a, cr, t], [NB], [], [], []),
('In Time', '2011', 'Andrew Niccol', ['Justin Timberlake', 'Amanda Seyfried', 'Cillian Murphy', 'Olivia Wilde', 'Alex Pettyfer', 'Matt Bomer'], FX, [s, a, t], [], [], [], []),
('The Boys in the Band', '2020', 'Joe Mantello', ['Jim Parsons', 'Zachary Quinto', 'Matt Bomer', 'Andrew Rannells'], NF, [d], [PL, 'remake'], [], [], []),
('Dogman', '2023', 'Luc Besson', ['Caleb Landry Jones'], '', [d, t], [], [], ['DogMan'], []),
('Dracula', '2025', 'Luc Besson', ['Caleb Landry Jones', 'Christoph Waltz'], '', [h, r, f], [NB], [], ['Dracula: A Love Tale'], []),
('Mr. & Mrs. Smith', '2005', 'Doug Liman', ['Brad Pitt', 'Angelina Jolie', 'Vince Vaughn', 'Adam Brody', 'Kerry Washington'], FX, [a, c, r], [], [], ['Mr. and Mrs. Smith'], []),
('Swingers', '1996', 'Doug Liman', ['Jon Favreau', 'Vince Vaughn', 'Ron Livingston', 'Heather Graham'], '', [c, d], [], [], [], []),
('Go', '1999', 'Doug Liman', ['Katie Holmes', 'Sarah Polley', 'Timothy Olyphant', 'Taye Diggs', 'Scott Wolf', 'Jay Mohr'], CO, [c, cr], [], [], [], []),
('Road House', '2024', 'Doug Liman', ['Jake Gyllenhaal', 'Conor McGregor', 'Daniela Melchior', 'Billy Magnussen'], MG, [a, t], ['remake'], [], [], []),
('The Instigators', '2024', 'Doug Liman', ['Matt Damon', 'Casey Affleck', 'Hong Chau', 'Paul Walter Hauser', 'Ving Rhames'], '', [c, cr, a], [], [], [], []),
('Ransom', '1996', 'Ron Howard', ['Mel Gibson', 'Rene Russo', 'Gary Sinise', 'Delroy Lindo', 'Donnie Wahlberg', 'Liev Schreiber', 'Lili Taylor'], '', [t, cr], ['remake'], [], [], []),
('Saw IV', '2007', 'Darren Lynn Bousman', ['Tobin Bell', 'Costas Mandylor', 'Scott Patterson', 'Donnie Wahlberg'], LG, [h], ['sequel'], [], ['Saw 4'], ['is part of the Saw franchise']),
('Dreamcatcher', '2003', 'Lawrence Kasdan', ['Morgan Freeman', 'Thomas Jane', 'Jason Lee', 'Damian Lewis', 'Timothy Olyphant', 'Donnie Wahlberg'], WB, [h, s], [NB], [], [], []),
('Righteous Kill', '2008', 'Jon Avnet', ['Robert De Niro', 'Al Pacino', '50 Cent', 'Donnie Wahlberg', 'Carla Gugino', 'John Leguizamo'], '', [cr, t], [], [], [], []),
('Heavy Metal', '1981', 'Gerald Potterton', ['John Candy', 'Harold Ramis', 'Eugene Levy'], CO, [an, s, f], [CB], [], [], []),
('Dragonslayer', '1981', 'Matthew Robbins', ['Peter MacNicol', 'Ralph Richardson'], PA, [f, adv], [], [N], [], []),
('The Four Seasons', '1981', 'Alan Alda', ['Alan Alda', 'Carol Burnett', 'Rita Moreno'], U, [c, d], [], [], [], []),
("Sharky's Machine", '1981', 'Burt Reynolds', ['Burt Reynolds', 'Rachel Ward', 'Brian Keith'], WB, [a, cr, t], [NB], [], [], []),
('Pennies from Heaven', '1981', 'Herbert Ross', ['Steve Martin', 'Bernadette Peters', 'Christopher Walken'], MG, [m, d, r], [], [N], [], []),
("The French Lieutenant's Woman", '1981', 'Karel Reisz', ['Meryl Streep', 'Jeremy Irons'], '', [r, d], [NB], [N], [], []),
('Ragtime', '1981', 'Miloš Forman', ['James Cagney', 'Elizabeth McGovern', 'Howard Rollins', 'Mary Steenburgen'], PA, [d, his], [NB], [N], [], []),
('Prince of the City', '1981', 'Sidney Lumet', ['Treat Williams', 'Jerry Orbach'], WB, [cr, d], [NB, TS], [N], [], []),
('S.O.B.', '1981', 'Blake Edwards', ['Julie Andrews', 'William Holden', 'Richard Mulligan', 'Robert Preston'], PA, [c], [], [], ['SOB'], []),
('Omen III: The Final Conflict', '1981', 'Graham Baker', ['Sam Neill'], FX, [h], ['sequel'], [], ['The Final Conflict'], []),
("Bustin' Loose", '1981', 'Oz Scott', ['Richard Pryor', 'Cicely Tyson'], U, [c], [], [], [], []),
('Porky\'s', '1981', 'Bob Clark', ['Kim Cattrall', 'Dan Monahan'], FX, [c, 'teen movie'], [], [], [], []),
('The Beastmaster', '1982', 'Don Coscarelli', ['Marc Singer', 'Tanya Roberts', 'Rip Torn', 'John Amos'], '', [f, a, adv], [], [], ['Beastmaster'], []),
('Night Shift', '1982', 'Ron Howard', ['Henry Winkler', 'Michael Keaton', 'Shelley Long'], WB, [c], [], [], [], []),
('The Man from Snowy River', '1982', 'George T. Miller', ['Kirk Douglas', 'Tom Burlinson', 'Sigrid Thornton'], FX, [wst, d, adv], [], [], [], []),
('My Favorite Year', '1982', 'Richard Benjamin', ["Peter O'Toole", 'Mark Linn-Baker', 'Jessica Harper'], MG, [c], [], [N], [], []),
('The Toy', '1982', 'Richard Donner', ['Richard Pryor', 'Jackie Gleason', 'Ned Beatty', 'Scott Schwartz'], CO, [c, fam], ['remake'], [], [], []),
('Fanny and Alexander', '1982', 'Ingmar Bergman', ['Erland Josephson'], '', [d], [], [W, N], [], []),
('Fitzcarraldo', '1982', 'Werner Herzog', ['Klaus Kinski', 'Claudia Cardinale'], '', [d, adv], [], [], [], []),
('The Best Little Whorehouse in Texas', '1982', 'Colin Higgins', ['Burt Reynolds', 'Dolly Parton', 'Dom DeLuise', 'Charles Durning', 'Jim Nabors'], U, [m, c], [PL], [N], [], []),
('Grease 2', '1982', 'Patricia Birch', ['Michelle Pfeiffer', 'Maxwell Caulfield', 'Christopher McDonald'], PA, [m, r, c, 'teen movie'], ['sequel'], [], [], []),
("Dead Men Don't Wear Plaid", '1982', 'Carl Reiner', ['Steve Martin', 'Rachel Ward', 'Carl Reiner'], U, [c, my], [], [], [], []),
('Cat People', '1982', 'Paul Schrader', ['Nastassja Kinski', 'Malcolm McDowell', 'John Heard'], U, [h, f], ['remake'], [], [], []),
('Evil Under the Sun', '1982', 'Guy Hamilton', ['Peter Ustinov', 'Maggie Smith', 'Diana Rigg', 'James Mason', 'Jane Birkin'], '', [my, cr], [NB], [], [], []),
('The Year of Living Dangerously', '1982', 'Peter Weir', ['Mel Gibson', 'Sigourney Weaver', 'Linda Hunt'], MG, [d, r, w], [NB], [W, N], [], []),
('The Sword and the Sorcerer', '1982', 'Albert Pyun', ['Lee Horsley'], '', [f, a, adv], [], [], [], []),
('Halloween H20: 20 Years Later', '1998', 'Steve Miner', ['Jamie Lee Curtis', 'Josh Hartnett', 'Michelle Williams', 'LL Cool J', 'Janet Leigh', 'Joseph Gordon-Levitt'], '', [h, 'slasher movie'], ['sequel'], [], ['Halloween H20'], ['is part of the Halloween franchise']),
('Angels in the Outfield', '1994', 'William Dear', ['Danny Glover', 'Joseph Gordon-Levitt', 'Christopher Lloyd', 'Tony Danza', 'Brenda Fricker', 'Matthew McConaughey', 'Adrien Brody'], '', [sp, fam, c, f], ['remake'], [], [], []),
('Mysterious Skin', '2004', 'Gregg Araki', ['Joseph Gordon-Levitt', 'Brady Corbet', 'Elisabeth Shue', 'Michelle Trachtenberg'], '', [d], [NB], [], [], []),
('The Lookout', '2007', 'Scott Frank', ['Joseph Gordon-Levitt', 'Jeff Daniels', 'Matthew Goode', 'Isla Fisher'], '', [cr, d, t], [], [], [], []),
('Stop-Loss', '2008', 'Kimberly Peirce', ['Ryan Phillippe', 'Channing Tatum', 'Joseph Gordon-Levitt', 'Abbie Cornish'], PA, [d, w], [], [], [], []),
('Hesher', '2010', 'Spencer Susser', ['Joseph Gordon-Levitt', 'Natalie Portman', 'Rainn Wilson'], '', [d], [], [], [], []),
('Beverly Hills Cop: Axel F', '2024', 'Mark Molloy', ['Eddie Murphy', 'Joseph Gordon-Levitt', 'Kevin Bacon', 'Judge Reinhold', 'Taylour Paige'], NF, [a, c, cr], ['sequel'], [], ['Beverly Hills Cop 4', 'Axel F'], ['is part of the Beverly Hills Cop franchise']),
('Dr. Strangelove', '1964', 'Stanley Kubrick', ['Peter Sellers', 'George C. Scott', 'Sterling Hayden', 'Slim Pickens', 'James Earl Jones'], CO, [c, w, 'satire'], [NB], [N], [], []),
('Coming 2 America', '2021', 'Craig Brewer', ['Eddie Murphy', 'Arsenio Hall', 'James Earl Jones', 'Wesley Snipes', 'Leslie Jones', 'Tracy Morgan', 'Jermaine Fowler'], '', [c], ['sequel'], [N], [], []),
('Sneakers', '1992', 'Phil Alden Robinson', ['Robert Redford', 'Dan Aykroyd', 'Ben Kingsley', 'River Phoenix', 'Sidney Poitier', 'David Strathairn', 'Mary McDonnell', 'James Earl Jones'], U, [t, c, cr], [], [], [], []),
('The Great White Hope', '1970', 'Martin Ritt', ['James Earl Jones', 'Jane Alexander'], FX, [sp, d], [PL], [N], [], []),
('Matewan', '1987', 'John Sayles', ['Chris Cooper', 'James Earl Jones', 'Mary McDonnell', 'David Strathairn'], '', [d, his], [TS], [N], [], []),
('Exorcist II: The Heretic', '1977', 'John Boorman', ['Linda Blair', 'Richard Burton', 'Louise Fletcher', 'Max von Sydow', 'James Earl Jones'], WB, [h], ['sequel'], [], ['Exorcist 2'], []),
('Best of the Best', '1989', 'Robert Radler', ['Eric Roberts', 'James Earl Jones', 'Chris Penn'], '', ['martial arts movie', sp, a], [], [], [], []),
('The Lion King', '2019', 'Jon Favreau', ['Donald Glover', 'Beyoncé', 'Seth Rogen', 'Chiwetel Ejiofor', 'James Earl Jones', 'Billy Eichner'], '', [m, fam, adv], ['remake'], [N], [], ['is part of The Lion King franchise']),
('Star Wars', '1977', 'George Lucas', ['James Earl Jones'], '', [s], [], [], [], []),
('The Empire Strikes Back', '1980', 'Irvin Kershner', ['James Earl Jones'], '', [s], [], [], [], []),
('Return of the Jedi', '1983', 'Richard Marquand', ['James Earl Jones'], '', [s], [], [], [], []),
('Rogue One: A Star Wars Story', '2016', 'Gareth Edwards', ['James Earl Jones'], '', [s], [], [], ['Rogue One'], ['is part of the Star Wars franchise']),
('Away We Go', '2009', 'Sam Mendes', ['John Krasinski', 'Maya Rudolph', 'Allison Janney', 'Maggie Gyllenhaal'], '', [c, d, r], [], [], [], []),
('Empire of Light', '2022', 'Sam Mendes', ['Olivia Colman', 'Micheal Ward', 'Colin Firth', 'Toby Jones'], '', [d, r], [], [N], [], []),
('Terminator 2: Judgment Day', '1991', 'James Cameron', ['Joe Morton'], '', [s], [], [], [], []),
('Justice League', '2017', 'Zack Snyder', ['Joe Morton'], '', [sup], [], [], [], []),
("Zack Snyder's Justice League", '2021', 'Zack Snyder', ['Joe Morton'], '', [sup], [], [], [], []),
('American Gangster', '2007', 'Ridley Scott', ['Denzel Washington', 'Russell Crowe', 'Chiwetel Ejiofor', 'Josh Brolin', 'Ruby Dee', 'Idris Elba', 'Cuba Gooding Jr.', 'Joe Morton'], U, [cr, d, bio], [TS], [N], [], []),
('The Brother from Another Planet', '1984', 'John Sayles', ['Joe Morton'], '', [s, c], [], [], [], []),
('Crossroads', '1986', 'Walter Hill', ['Ralph Macchio', 'Joe Seneca', 'Jami Gertz', 'Joe Morton'], CO, [d], [], [], [], []),
('Tropic Thunder', '2008', 'Ben Stiller', ['Ben Stiller', 'Jack Black', 'Robert Downey Jr.', 'Matthew McConaughey', 'Tom Cruise', 'Jay Baruchel', 'Nick Nolte', 'Steve Coogan', 'Danny McBride', 'Bill Hader'], '', [c, a, w, 'satire'], [], [N], [], []),
('We Are Marshall', '2006', 'McG', ['Matthew McConaughey', 'Matthew Fox', 'Anthony Mackie', 'David Strathairn', 'Ian McShane', 'Kate Mara'], WB, [sp, d], [TS], [], [], []),
('Killer Joe', '2011', 'William Friedkin', ['Matthew McConaughey', 'Emile Hirsch', 'Juno Temple', 'Gina Gershon', 'Thomas Haden Church'], '', [cr, t], [PL], [], [], []),
('Bernie', '2011', 'Richard Linklater', ['Jack Black', 'Shirley MacLaine', 'Matthew McConaughey'], '', [c, cr], [TS], [], [], []),
('Gold', '2016', 'Stephen Gaghan', ['Matthew McConaughey', 'Edgar Ramírez', 'Bryce Dallas Howard', 'Corey Stoll'], '', [d, cr], [], [], [], []),
('White Boy Rick', '2018', 'Yann Demange', ['Matthew McConaughey', 'Richie Merritt', 'Bel Powley', 'Jennifer Jason Leigh', 'Bruce Dern'], CO, [cr, d], [TS], [], [], []),
('The Beach Bum', '2019', 'Harmony Korine', ['Matthew McConaughey', 'Snoop Dogg', 'Isla Fisher', 'Jimmy Buffett', 'Zac Efron', 'Martin Lawrence'], '', [c], [], [], [], []),
('Kubo and the Two Strings', '2016', 'Travis Knight', ['Charlize Theron', 'Matthew McConaughey', 'Ralph Fiennes', 'Rooney Mara', 'George Takei', 'Art Parkinson'], '', [an, f, adv, fam], [], [N], [], []),
('The Newton Boys', '1998', 'Richard Linklater', ['Matthew McConaughey', 'Ethan Hawke', 'Skeet Ulrich', "Vincent D'Onofrio", 'Dwight Yoakam'], FX, [cr, d, wst], [TS], [], [], []),
('Boys on the Side', '1995', 'Herbert Ross', ['Whoopi Goldberg', 'Mary-Louise Parker', 'Drew Barrymore', 'Matthew McConaughey'], WB, [c, d], [], [], [], []),
('C.R.A.Z.Y.', '2005', 'Jean-Marc Vallée', [], '', [d], [], [], [], []),
('Four Weddings and a Funeral', '1994', 'Mike Newell', ['Hugh Grant', 'Andie MacDowell', 'Kristin Scott Thomas', 'Simon Callow', 'Rowan Atkinson', 'John Hannah'], '', [c, r], [], [N], ['4 Weddings and a Funeral'], []),
('Multiplicity', '1996', 'Harold Ramis', ['Michael Keaton', 'Andie MacDowell', 'Eugene Levy'], CO, [c, s], [], [], [], []),
('Michael', '1996', 'Nora Ephron', ['John Travolta', 'Andie MacDowell', 'William Hurt', 'Bob Hoskins'], NL, [c, f], [], [], [], []),
("St. Elmo's Fire", '1985', 'Joel Schumacher', ['Rob Lowe', 'Demi Moore', 'Emilio Estevez', 'Andrew McCarthy', 'Judd Nelson', 'Ally Sheedy', 'Mare Winningham', 'Andie MacDowell'], CO, [d, r], [], [], [], []),
('Greystoke: The Legend of Tarzan, Lord of the Apes', '1984', 'Hugh Hudson', ['Christopher Lambert', 'Andie MacDowell', 'Ralph Richardson', 'Ian Holm'], WB, [adv, d], [NB], [N], ['Greystoke'], []),
('Beauty Shop', '2005', 'Bille Woodruff', ['Queen Latifah', 'Alicia Silverstone', 'Andie MacDowell', 'Kevin Bacon', 'Djimon Hounsou', 'Mena Suvari'], MG, [c], [], [], [], []),
('Magic Mike XXL', '2015', 'Gregory Jacobs', ['Andie MacDowell'], '', [c], [], [], [], []),
('Footloose', '2011', 'Craig Brewer', ['Kenny Wormald', 'Julianne Hough', 'Dennis Quaid', 'Andie MacDowell', 'Miles Teller'], PA, ['dance movie', d, r, 'teen movie'], ['remake'], [], [], []),
('Short Cuts', '1993', 'Robert Altman', ['Andie MacDowell', 'Julianne Moore', 'Jack Lemmon', 'Tim Robbins', 'Robert Downey Jr.', 'Jennifer Jason Leigh', 'Matthew Modine', 'Lily Tomlin', 'Tom Waits', 'Frances McDormand', 'Chris Penn', 'Madeleine Stowe'], '', [c, d], [], [N], [], []),
('Muppets from Space', '1999', 'Tim Hill', ['Jeffrey Tambor', 'F. Murray Abraham', 'David Arquette', 'Ray Liotta', 'Andie MacDowell'], CO, [c, fam, s], [], [], [], []),
('Bad Girls', '1994', 'Jonathan Kaplan', ['Madeleine Stowe', 'Mary Stuart Masterson', 'Andie MacDowell', 'Drew Barrymore'], FX, [wst, a], [], [], [], []),
('The Limey', '1999', 'Steven Soderbergh', ['Terence Stamp', 'Peter Fonda', 'Luis Guzmán', 'Lesley Ann Warren'], '', [cr, t], [], [], [], []),
('The Good German', '2006', 'Steven Soderbergh', ['George Clooney', 'Cate Blanchett', 'Tobey Maguire'], WB, [d, my, w], [NB], [N], [], []),
('Che', '2008', 'Steven Soderbergh', ['Benicio del Toro'], '', [bio, d, w, his], [TS], [], [], []),
('Unsane', '2018', 'Steven Soderbergh', ['Claire Foy', 'Joshua Leonard', 'Jay Pharoah', 'Juno Temple'], '', [t, h], [], [], [], []),
('High Flying Bird', '2019', 'Steven Soderbergh', ['André Holland', 'Zazie Beetz', 'Kyle MacLachlan', 'Zachary Quinto'], NF, [sp, d], [], [], [], []),
('Let Them All Talk', '2020', 'Steven Soderbergh', ['Meryl Streep', 'Candice Bergen', 'Dianne Wiest', 'Lucas Hedges', 'Gemma Chan'], '', [c, d], [], [], [], []),
('No Sudden Move', '2021', 'Steven Soderbergh', ['Don Cheadle', 'Benicio del Toro', 'David Harbour', 'Jon Hamm', 'Amy Seimetz', 'Brendan Fraser', 'Kieran Culkin', 'Ray Liotta', 'Julia Fox'], WB, [cr, t], [], [], [], []),
('Kimi', '2022', 'Steven Soderbergh', ['Zoë Kravitz'], WB, [t], [], [], [], []),
("Magic Mike's Last Dance", '2023', 'Steven Soderbergh', ['Channing Tatum', 'Salma Hayek'], WB, [c, d, 'dance movie'], ['sequel'], [], ['Magic Mike 3'], []),
('King of the Hill', '1993', 'Steven Soderbergh', ['Jesse Bradford', 'Jeroen Krabbé', 'Adrien Brody', 'Katherine Heigl'], U, [d], [NB], [], [], []),
('Back to the Future', '1985', 'Robert Zemeckis', [], '', [s], [], [W, N], [], []),
('Jurassic Park', '1993', 'Steven Spielberg', [], '', [s], [], [W, N], [], []),
('Arrival', '2016', 'Denis Villeneuve', ['Amy Adams', 'Jeremy Renner', 'Forest Whitaker'], PA, [s, d], [NB], [W, N], [], []),
('Mad Max: Fury Road', '2015', 'George Miller', ['Tom Hardy', 'Charlize Theron', 'Nicholas Hoult'], WB, [s, a], [], [W, N], [], ['is part of the Mad Max franchise']),
('The Substance', '2024', 'Coralie Fargeat', ['Demi Moore', 'Margaret Qualley', 'Dennis Quaid'], '', [h, s], [], [W, N], [], []),
('Avatar: Fire and Ash', '2025', 'James Cameron', ['Sam Worthington', 'Zoe Saldaña', 'Sigourney Weaver', 'Stephen Lang', 'Kate Winslet', 'Oona Chaplin'], '', [s, a, adv], ['sequel'], [W, N], [], ['is part of the Avatar franchise']),
('Charly', '1968', 'Ralph Nelson', ['Cliff Robertson', 'Claire Bloom'], '', [d, s], [NB], [W, N], [], []),
('Marooned', '1969', 'John Sturges', ['Gregory Peck', 'Gene Hackman', 'Richard Crenna'], CO, [s, d], [NB], [W, N], [], []),
('When Worlds Collide', '1951', 'Rudolph Maté', ['Richard Derr', 'Barbara Rush'], PA, [s, 'disaster movie'], [NB], [W, N], [], []),
('Destination Moon', '1950', 'Irving Pichel', ['John Archer'], '', [s], [], [W, N], [], []),
('Say Anything...', '1989', 'Cameron Crowe', ['John Cusack', 'Ione Skye', 'John Mahoney', 'Lili Taylor', 'Joan Cusack'], FX, [r, c, 'teen movie'], [], [], ['Say Anything'], []),
("There's Something About Mary", '1998', 'Bobby Farrelly', ['Cameron Diaz', 'Ben Stiller', 'Matt Dillon'], FX, [c, r], [], [], [], []),
('Ever After', '1998', 'Andy Tennant', ['Drew Barrymore', 'Anjelica Huston', 'Dougray Scott'], FX, [r, d], [], [], ['Ever After: A Cinderella Story'], []),
('Down with Love', '2003', 'Peyton Reed', ['Renée Zellweger', 'Ewan McGregor', 'David Hyde Pierce', 'Sarah Paulson'], FX, [c, r], [], [], [], []),
('Walk the Line', '2005', 'James Mangold', ['Joaquin Phoenix', 'Reese Witherspoon', 'Ginnifer Goodwin', 'Robert Patrick'], FX, [bio, r, d], [TS], [W, N], [], []),
]
D = json.load(open(f'{repo}/data/movies.json')); C = D['cats']
lab = {l: i for i, (_, l) in enumerate(C)}
ix = {}
for p in D['players']:
    for name in [p[0]] + (p[5].split(' / ') if len(p) > 5 and p[5] else []): ix.setdefault(nz(name), []).append(p)
def add(p, l):
    i = lab.get(l)
    if i is not None and i not in p[4]: p[4].append(i); p[4].sort(); return l
def genre(g): return 'is animated' if g == an else ('is an ' if g[0] in 'aeiou' else 'is a ') + g
n = k = 0
for ti, y, dr, cast, co, gen, bas, osc, al, ser in F:
    old = [p for p in ix.get(nz(ti), []) if abs(int(p[1]) - int(y)) <= 1]
    if old:
        got = []
        for x in ['was directed by ' + dr] + ['stars ' + q for q in cast] + ser + (['won at least one Oscar', 'was nominated for at least one Oscar'] if W in osc else []) + ([genre(sup)] if sup in gen else []):
            if x.startswith('was directed') and any(C[i][1].startswith('was directed') for i in old[0][4]): continue
            if add(old[0], x): got.append(x)
        if got: k += 1; print('GAIN', old[0][0], old[0][1], '|', '; '.join(got))
        continue
    p = [ti, y, 'Dir. ' + dr, 1, []]
    if al: p.append(' / '.join(al))
    add(p, 'was directed by ' + dr)
    for q in cast: add(p, 'stars ' + q)
    if co: add(p, 'was made or released by ' + co)
    for g in gen:
        assert genre(g) in lab, g
        add(p, genre(g))
    for b in bas:
        x = 'is a ' + b if b in ('remake', 'sequel') else 'is based on a ' + b
        assert x in lab, x
        add(p, x)
    if W in osc: add(p, 'won at least one Oscar')
    if osc: add(p, 'was nominated for at least one Oscar')
    for x in ser:
        assert x in lab, x
        add(p, x)
    add(p, 'came out in the %ds' % (int(y) // 10 * 10)); add(p, 'came out in ' + y)
    tt = re.sub(r'^(The|A|An) ', '', ti); add(p, 'has a title starting with %s (ignoring The, A or An)' % tt[0].upper())
    if ti.startswith('The '): add(p, 'has a title starting with "The"')
    if len(ti.split()) == 1: add(p, 'has a one-word title')
    for l in lab:
        q = re.match(r'has "(\w+)" in the title', l)
        if q and q.group(1).lower() in nz(ti).split(): add(p, l)
    D['players'].append(p); ix.setdefault(nz(ti), []).append(p); n += 1
    print('NEW ', ti, y, '|', '; '.join(C[i][1] for i in p[4]))
open(f'{repo}/data/movies.json', 'w').write(json.dumps(D, separators=(',', ':'), ensure_ascii=False)); print('added', n, 'films, facts added to', k)
