#!/usr/bin/env python3
"""One entry per artist in Music (Connor 2026-12-25: "make sure artists only show up once ... however tom petty is different than
tom petty and the heartbreakers", and no questions about being featured on a song).

- SAME: spellings and old names of one act become one entry; the other spelling still finds it (players[i][5]).
- SPLIT_UP: billings of separate artists ("Bad Bunny & Mora") go away. Everyone in them keeps the credit, and anyone who had no entry gets one.
- RENAME: cut-off billings ("Jennifer Rush (Duet") get their real name. ADD: acts the chart data had split in two (Sonny & Cher).
- DROP: leftovers of a name cut at a comma ("Jr.", "Ltd.").
- A singer and their own band stay two entries (Tom Petty / Tom Petty And The Heartbreakers), and so do real duos (Simon & Garfunkel).
- The two 'feat' categories go away; "has been on a Hot 100 song with X" categories are merged the same way.
Run once after a rebuild, after 2026-12-22-music-credits.py. Then update the SP size in index.html and rebuild scripts/seven for music.

Usage: python3 2026-12-25-music-artists.py hot-100-current.csv [data/music.json] [--write] [-v]
Source: https://raw.githubusercontent.com/utdata/rwd-billboard-data/main/data-out/hot-100-current.csv
"""
import collections, csv, importlib.util, json, os, re, sys

spec = importlib.util.spec_from_file_location('credits', os.path.join(os.path.dirname(os.path.abspath(__file__)), '2026-12-22-music-credits.py'))
argv, sys.argv = sys.argv, ['x', 'x']
credits = importlib.util.module_from_spec(spec); spec.loader.exec_module(credits)
sys.argv = argv
key, JR = credits.key, credits.JR
args = [a for a in sys.argv[1:] if not a.startswith('-')]
SRC, DATA = args[0], args[1] if len(args) > 1 else 'data/music.json'
CUT = re.compile(r"\s*(?:/|\+|,|;|:|\[|\]|\(|\))\s*|\s+(?:co-starring|starring|introducing|presents|featuring|feauring|feat\.?|ft\.?|with|w/|a duet with|duet with|and|&|x|vs\.?|or)\s+", re.I)
WHOLE = re.compile(r'\s+\(?\[?(?:co-starring|starring|introducing|featuring|feauring|feat\.?|a duet with|duet with|with)\s+', re.I)


def table(text):  # "kept name < other | other"
    out = {}
    for l in text.strip().splitlines():
        a, b = l.split(' < ')
        out[a.strip()] = [x.strip() for x in b.split(' | ')]
    return out


SAME = table('''
Jack Harlow < & Jack Harlow
Mystikal < & Mystikal
Al Hirt < Al (He's the King) Hirt
Al Jarreau < Jarreau
The Art Of Noise < Art Of Noise
The Bar-Kays < Bar-Kays
Dave "Baby" Cortez < Baby Cortez
Beyonce < Beyonce Knowles
The Black Eyed Peas < Black Eyed Peas
Bow Wow < Lil Bow Wow
Birdman < Baby
The Brooklyn Bridge < Brooklyn Bridge
The Brotherhood Of Man < Brotherhood Of Man
CeeLo Green < Cee-Lo
Captain & Tennille < The Captain & Tennille
Billy Ray Cyrus < Featuring Billy Ray Cyrus
Diddy < P. Diddy | Puff Daddy | Puff Daddy (Featuring Mase)
Puff Daddy & The Family < Puff Daddy & The Family (Feat. The Notorious B.I.G. & Mase)
Dion < Dion Di Muci | Dion (Di Muci)
Diplo < Diplo Presents Thomas Wesley
Donny Osmond < Donny Osmond of The Osmonds
Esther Phillips < Esther Phillips "Little Esther"
Evelyn "Champagne" King < Evelyn King
The Fireballs < Fireballs
Foxy Brown < Foxxy Brown
Frank Sinatra < Frank Sinatra "and a bunch of kids"
Frankie Valli < the "Sound of Frankie Valli"
Freddy Cannon < Freddie Cannon
Freddie Scott < Freddy Scott
The Game < Game
Art Garfunkel < Garfunkel
Garth Brooks < Garth Brooks as Chris Gaines
Grand Funk Railroad < Grand Funk
Immature < IMx | Immature (Featuring Smooth) | Smooth And Ed From Good Burger
New Kids On The Block < NKOTB
38 Special < Thirty Eight Special
Average White Band < AWB
matchbox twenty < matchbox 20
Janet Jackson < Janet
Jermaine Dupri < JD
Jeezy < Young Jeezy
Jim Photoglo < Photoglo
Joe Simon < Joe Simon featuring The Mainstreeters
John Mellencamp < John Cougar | John Cougar Mellencamp
John Lennon < John Ono Lennon
Plastic Ono Band < The Plastic Ono Nuclear Band
Johnny Maestro < Johnny Maestro The Voice Of The Crests
K-Ci < K-Ci Hailey
KC < K.C.
Kesha < Ke$ha
Kenny G < Kenny G. (Vocal By Lenny Williams)
L.T.D. < LTD
Patti LaBelle And The Blue Belles < The Blue-Belles
Lil Nas X < Lil Nas
Lisa Lisa And Cult Jam < Lisa Lisa And Clult Jam
Lady A < Lady Antebellum
Mama Cass < Mama Cass Elliot
Machine Gun Kelly < mgk
Miley Cyrus < Miley
Missy Elliott < Missy "Misdemeanor" Elliott
Mitchell Ayres And His Orchestra < Mitchell Ayers And His Orchestra
The Moments < Moments
Musiq Soulchild < Musiq
N.O.R.E. < Noreaga
The New Birth < New Birth
The New Colony Six < New Colony Six
The Nitty Gritty Dirt Band < Nitty Gritty Dirt Band | The Dirt Band
The Outlaws < Outlaws
Patti Austin < Patti Austin A
The People's Choice < People's Choice
Pharrell Williams < Pharrell
Gladys Knight And The Pips < Pips
Prince And The New Power Generation < Prince And The N.P.G.
Ray Parker Jr. < Ray Parker
Ray Charles < The Ray Charles Orchestra | Ray Charles and his Orchestra
Reba McEntire < Reba
Rick Nelson < Ricky Nelson
Todd Rundgren < Runt
Sammy Davis Jr. < Sammy Davis
The Shadows Of Knight < Shadows Of Knight
Snoop Dogg < Snoop Doggy Dogg
Stars On 45 < Stars On
Stevie Wonder < Little Stevie Wonder
Styles P. < Styles
The Sweet < Sweet
Miss Toni Fisher < Toni Fisher
Too $hort < Too Short
Travis Scott < Travi$ Scott
2Pac < Tupac
Gary U.S. Bonds < U.S. Bonds
The Vanilla Fudge < Vanilla Fudge
Waylon Jennings < Waylon
Kanye West < Ye
The Five Stairsteps < The 5 Stairsteps | Five Stairsteps & Cubie
The B-52s < The B.C. 52's
The De Franco Family < The DeFranco Family featuring Tony DeFranco
Young-Holt Unlimited < The Young Holt Trio
Paul Revere & The Raiders < The Raiders
Dennis Yost And The Classics IV < Classics IV
Martha & The Vandellas < Martha Reeves & The Vandellas
D.J. Jazzy Jeff & The Fresh Prince < Jazzy Jeff & The Fresh Prince
Billy Vera & The Beaters < Billy & The Beaters
Barry DeVorzon and Perry Botkin < Barry DeVorzon And Perry Botikin Jr.
Herb Alpert & The Tijuana Brass < Herb Alpert And Tijuana Brass | Herb Alpert's Tijuana Brass
Duane Eddy And The Rebels < Duane Eddy His Twangy Guitar And The Rebels
Gary Puckett And The Union Gap < The Union Gap
Dr. Hook < Dr. Hook And The Medicine Show
Hayley Mills < Hayley Mills and Hayley Mills
Timbaland & Magoo < Magoo And Timbaland
Charles Wright And The Watts 103rd Street Rhythm Band < The Watts 103rd Street Rhythm Band
The Crests < The Crests featuring Johnny Mastro
The Duprees < The Duprees featuring Joey Vann
The New Seekers < The New Seekers featuring Eve Graham
The Poppy Family < The Poppy Family (Featuring Susan Jacks)
The Miracles < The Miracles (featuring Bill "Smokey" Robinson)
The Lox < The Lox [Featuring DMX & Lil' Kim]
Mike Post < Mike Post featuring Larry Carlton
BLACKstreet < BLACKstreet (Featuring Dr. Dre)
Babyface < Babyface (Featuring Toni Braxton)
Chubby Checker < Chubby Checker (with Dee Dee Sharp)
Linda Ronstadt < Linda Ronstadt (Featuring Aaron Neville)
Paul Simon < Paul Simon (with The Dixie Hummingbirds)
SWV < SWV (Featuring Puff Daddy)
Seals & Crofts < Seals & Crofts (Featuring Carolyn Willis)
Shabba Ranks < Shabba Ranks (Featuring Johnny Gill) | Shabba Ranks (Featuring Maxi Priest)
Soul II Soul < Soul II Soul (Featuring Caron Wheeler)
Stacy Earl < Stacy Earl (Featuring The Wild Pair)
Sweet Sensation < Sweet Sensation (With Romeo J.D.)
Andy Williams < Andy Williams with the St. Charles Borromeo Choir
Aretha Franklin < Aretha Franklin with The Dixie Flyers
Hank Williams Jr. < Jr. with The Mike Curb Congregation
John Williams < John Williams/"Jaws" Soundtrack
James Brown < James Brown And His Orchestra
Henry Mancini < Henry Mancini And His Orchestra
Lloyd Price < Lloyd Price and His Orchestra
Jerry Lee Lewis < Jerry Lee Lewis And His Pumping Piano
Eric Clapton < Eric Clapton And His Band
Boots Randolph < Boots Randolph and his Combo
Dan Hill < Dan Hill (Duet
Gerald Levert < Gerald Levert (Duet
Lita Ford < Lita Ford (Duet
Paula Abdul < Paula Abdul (Duet
Pras Michel < Pras (With Ky-mani)
The Chipmunks < Alvin And The Chipmunks | David Seville And The Chipmunks
Delaney & Bonnie < Delaney & Bonnie & Friends
Ike & Tina Turner < Ike & Tina Turner & The Ikettes
Jimmy Smith < Jimmy Smith And The Big Band
The Jubilee Four And Carole Lombard Quartet < Jubilee Four & Carol Lombard Trio
''')
# separate artists billed together
SPLIT_UP = table('''
& Cardi B Or Nas < Cardi B | Nas
21 Savage & Baby Tate < 21 Savage | Baby Tate
2Pac & Johnny P < 2Pac | Johnny P
A Great Big World & Christina Aguilera < A Great Big World | Christina Aguilera
A R Rahman & The Pussycat Dolls < A R Rahman | The Pussycat Dolls
Adam Clayton & Larry Mullen < Adam Clayton | Larry Mullen
Afrojack & Nayer < Afrojack | Nayer
Alex Band Or Chad Kroeger < Alex Band | Chad Kroeger
Ali & Murphy Lee < Ali | Murphy Lee
Alison Krauss & Billy Dean < Alison Krauss | Billy Dean
Allan Kingdom & Paul McCartney < Allan Kingdom | Paul McCartney
Amil (Of Major Coinz) & Ja < Amil | Ja Rule
Andrew Seeley & Vanessa Anne Hudgens < Andrew Seeley | Vanessa Hudgens
Ann Wilson & Robin Zander < Ann Wilson | Robin Zander
Ariana Grande & Social House < Ariana Grande | Social House
Audrey Nuna & REI AMI < Audrey Nuna | REI AMI
BBD And Ralph Tresvant < Bell Biv DeVoe | Ralph Tresvant
Baby Keem, & Sam Dew < Baby Keem | Sam Dew
Bad Bunny & Bomba Estereo < Bad Bunny | Bomba Estereo
Bad Bunny & Bryant Myers < Bad Bunny | Bryant Myers
Bad Bunny & Chencho Corleone < Bad Bunny | Chencho Corleone
Bad Bunny & Chuwi < Bad Bunny | Chuwi
Bad Bunny & Jhay Cortez < Bad Bunny | Jhay Cortez
Bad Bunny & Luar La L < Bad Bunny | Luar La L
Bad Bunny & Mora < Bad Bunny | Mora
Bad Bunny & RaiNao < Bad Bunny | RaiNao
Bad Bunny & Tony Dize < Bad Bunny | Tony Dize
Bad Bunny & Young Miko < Bad Bunny | Young Miko
Barbra Streisand & Barry Gibb < Barbra Streisand | Barry Gibb
Barbra Streisand/Donna Summer < Barbra Streisand | Donna Summer
Bas & Central Cee < Bas | Central Cee
Bebe Rexha & Digital Farm Animals < Bebe Rexha | Digital Farm Animals
Big Sean & BabyTron < Big Sean | BabyTron
Billy Preston & Syreeta < Billy Preston | Syreeta
Billy Vera & Judy Clay < Billy Vera | Judy Clay
Bing Crosby & The Andrews Sisters < Bing Crosby | The Andrews Sisters
Bizarrap & Peso Pluma < Bizarrap | Peso Pluma
Bizarrap & Shakira < Bizarrap | Shakira
Black Rob & Mark Curry < Black Rob | Mark Curry
Blxst & Amanda Reifer < Blxst | Amanda Reifer
Bobby Rydell/Chubby Checker < Bobby Rydell | Chubby Checker
Bobby Valentino & Kidd Kidd < Bobby Valentino | Kidd Kidd
Booboo Stewart & Sofia Carson < Booboo Stewart | Sofia Carson
Breland & HARDY < Breland | HARDY
Brian & Brandon Casey < Brian Casey | Brandon Casey
Bryan Adams/Rod Stewart/Sting < Bryan Adams | Rod Stewart | Sting
Bryan Adams/Tina Turner < Bryan Adams | Tina Turner
C+C Music Factory/F. Williams < C+C Music Factory | Freedom Williams
Calvin Harris & Disciples < Calvin Harris | Disciples
Cam'ron & Consequence < Cam'Ron | Consequence
Carl Anderson & Gloria Loring < Carl Anderson | Gloria Loring
Cataracs & Dev < The Cataracs | Dev
The Cataracs & Dev < The Cataracs | Dev
Celine Dion And Clive Griffin < Celine Dion | Clive Griffin
Central Cee & Lil Baby < Central Cee | Lil Baby
Charli Baltimore & Vita < Charli "Chuck" Baltimore | Vita
Chris Brown & Johnta Austin < Chris Brown | Johnta Austin
Chris Young + Kane Brown < Chris Young | Kane Brown
Ciara & Fat Man Scoop < Ciara | Fat Man Scoop
Clarence Clemons & Jackson Browne < Clarence Clemons | Jackson Browne
Colby O'Donis & Kardinal Offishall < Colby O'Donis | Kardinal Offishall
Cole Swindell / Lainey Wilson < Cole Swindell | Lainey Wilson
D-Mob Introducing Cathy Dennis < D-Mob | Cathy Dennis
DJ Snake & AlunaGeorge < DJ Snake | AlunaGeorge
DJ Sammy & Yanou < DJ Sammy | Yanou
Dan Fogelberg/Tim Weisberg < Dan Fogelberg | Tim Weisberg
David A. Stewart Introducing Candy Dulfer < David A. Stewart | Candy Dulfer
David Bowie/Pat Metheny Group < David Bowie | Pat Metheny Group
David Guetta & Chris Willis < David Guetta | Chris Willis
Deliverance/Eric Weissberg & Steve Mandell < Eric Weissberg | Steve Mandell
Descemer Bueno & Gente de Zona < Descemer Bueno | Gente de Zona
Diana Ross And The Supremes & The Temptations < The Supremes | The Temptations
Supremes & Temptations < The Supremes | The Temptations
Diane Guerrero & Stephanie Beatriz < Diane Guerrero | Stephanie Beatriz
Dionne Warwicke & Spinners < Dionne Warwick | The Spinners
Disco Lines & Tinashe < Disco Lines | Tinashe
Don Gardner And Dee Dee Ford < Don Gardner | Dee Dee Ford
Don Toliver & Yebba < Don Toliver | Yebba
Donovan/Jeff Beck Group < Donovan | Jeff Beck Group
Dottie West with Kenny Rogers < Dottie West | Kenny Rogers
Drake & Cash Cobain < Drake | Cash Cobain
Drake & Central Cee < Drake | Central Cee
Drake & Qendresa < Drake | Qendresa
Drake & Yebba < Drake | Yebba
Drake Feauring Future & Molly Santana < Drake | Future | Molly Santana
Drake, 2 Chainz & Kendrick Lamar < Drake | 2 Chainz | Kendrick Lamar
Dru Hill & Kool Mo Dee < Dru Hill | Kool Moe Dee
E-40 & Sean Paul Of The YoungBloodZ < E-40 | Sean Paul Of The YoungBloodZ
EJAE & Andrew Choi < EJAE | Andrew Choi
EVE & Nokio < Eve | Nokio
EVE & Q-Tip < Eve | Q-Tip
Edward Byrnes & Connie Stevens < Edward Byrnes | Connie Stevens
Edward Maya & Vika Jigulina < Edward Maya | Vika Jigulina
El Cata or Dizzee Rascal < El Cata | Dizzee Rascal
Eminem & Sly Pyper < Eminem | Sly Pyper
Eminem & White Gold < Eminem | White Gold
Eminem, 50 Cent < Eminem | 50 Cent
Fivio Foreign & Sosa Geek < Fivio Foreign | Sosa Geek
Florida Georgia Line & Watt < Florida Georgia Line | Watt
Fontella Bass & Bobby McClure < Fontella Bass | Bobby McClure
Foxx & Webbie < Foxx | Webbie
Fred Knoblock & Susan Anton < Fred Knoblock | Susan Anton
Freekey Zekey & Toya < Freekey Zekey | Toya
French Montana & Infared < French Montana | Infared
Fu-Schnickens W/ Shaquille O'Neal < Fu-Schnickens | Shaquille O'Neal
Future & B < Future
Future & James Blake < Future | James Blake
Future & Molly Santana < Future | Molly Santana
Gabito Ballesteros & Junior H < Gabito Ballesteros | Junior H
Gem Star & Big Mato < Gem Star | Big Mato
Gene Autry & The Pinafores < Gene Autry | The Pinafores
George Michael/Elton John < George Michael | Elton John
Gladys Knight & Chaka Khan < Gladys Knight | Chaka Khan
Graham Nash & David Crosby < Graham Nash | David Crosby
Gucci Mane & Sean Garrett < Gucci Mane | Sean Garrett
Gunna & London On Da Track < Gunna | London On Da Track
HUNTR/X: EJAE < HUNTR/X | EJAE
Hailee Steinfeld & Alesso < Hailee Steinfeld | Alesso
Hailee Steinfeld & Grey < Hailee Steinfeld | Grey
ILLIT & KATSEYE < ILLIT | KATSEYE
INOJ/LATHUN < Inoj | Lathun
Iggy Azalea Or Pitbull < Iggy Azalea | Pitbull
J Balvin & Willy William < J Balvin | Willy William
J. Cole & PJ < J. Cole | PJ
J. Cole, 21 Savage & Morray < J. Cole | 21 Savage | Morray
J. Davi$ & Spooks < J. Davi$ | Spooks
JAY-Z & James Fauntleroy < JAY-Z | James Fauntleroy
JNR CHOI & Sam Tompkins < JNR CHOI | Sam Tompkins
JT Money & Kandi < JT Money | Kandi
James Blake & 21 Savage < James Blake | 21 Savage
James Taylor & J.D. Souther < James Taylor | J.D. Souther
Jay Sean, & Lil Wayne < Jay Sean | Lil Wayne
Jay-Z & T.I. < JAY-Z | T.I.
Jay-Z + Alicia Keys < JAY-Z | Alicia Keys
Jay-Z + Mr. Hudson < JAY-Z | Mr. Hudson
Jay-Z + Swizz Beatz < JAY-Z | Swizz Beatz
Jay-Z/Linkin Park < JAY-Z | Linkin Park
Jay Z Kanye West < JAY-Z | Kanye West
Kanye West Jay Z < JAY-Z | Kanye West
Jeff Lorber & Karyn White < Jeff Lorber | Karyn White
Jerry Butler & Brenda Lee Eager < Jerry Butler | Brenda Lee Eager
Jerry Butler and The Impressions < Jerry Butler | The Impressions
Jim Jones & Ron Browz < Jim Jones | Ron Browz
Jody Watley & Jeffrey Daniels < Jody Watley | Jeffrey Daniels
Joe Budden & Pied Piper < Joe Budden | Pied Piper
John & Yoko/The Plastic Ono Band < John Lennon | Yoko Ono | Plastic Ono Band
John Lennon/Plastic Ono Band Yoko Ono/Plastic Ono Band < John Lennon | Yoko Ono | Plastic Ono Band
John Lennon Plastic Ono Band < John Lennon | Plastic Ono Band
John Travolta & Olivia Newton-John & Cast < John Travolta | Olivia Newton-John
Johnny Cash & June Carter < Johnny Cash | June Carter
Johnny Mathis/Deniece Williams < Johnny Mathis | Deniece Williams
Joyce Kennedy & Jeffrey Osborne < Joyce Kennedy | Jeffrey Osborne
Judeline & rusowsky < Judeline | rusowsky
Juice WRLD & SUGA < Juice WRLD | SUGA
Julio Iglesias & Diana Ross < Julio Iglesias | Diana Ross
Julio Iglesias And Willie Nelson < Julio Iglesias | Willie Nelson
Jung Tru & King Jacob < Jung Tru | King Jacob
Justin Bieber & MO < Justin Bieber | MØ
Justin Bieber + BloodPop < Justin Bieber | BloodPop
Justin Moore & Priscilla Block < Justin Moore | Priscilla Block
Justin Timberlake & Matt Morris < Justin Timberlake | Matt Morris
Justin Timberlake & T .I. < Justin Timberlake | T.I.
Kendrick Lamar & Momo Boyd < Kendrick Lamar | Momo Boyd
Kendrick Lamar & Tanna Leone < Kendrick Lamar | Tanna Leone
Kendrick Lamar & Taylour Paige < Kendrick Lamar | Taylour Paige
Kenny Loggins with Steve Perry < Kenny Loggins | Steve Perry
Kevin Woo & samUIL Lee < Kevin Woo | samUIL Lee
Koe Wetzel & Ella Langley < Koe Wetzel | Ella Langley
Koe Wetzel & Jessie Murph < Koe Wetzel | Jessie Murph
Kool Moe Dee & Grandmaster Caz < Kool Moe Dee | Grandmaster Caz
Kungs vs Cookin' On 3 Burners < Kungs | Cookin' On 3 Burners
L. Williams & K. Anderson < Lenny Williams
Lady Gaga & Bradley Cooper < Lady Gaga | Bradley Cooper
Lana Del Rey & Cedric Gervais < Lana Del Rey | Cedric Gervais
Lauren Alaina & Devin Dawson < Lauren Alaina | Devin Dawson
Lauren Alaina Or MacKenzie Porter < Lauren Alaina | MacKenzie Porter
Lauren Bennett & GoonRock < Lauren Bennett | GoonRock
Lil Durk & Bump J < Lil Durk | Bump J
Lil Jon & Big Boi < Lil Jon | Big Boi
Lil Peanut & Charlay < Lil Peanut | Charlay
Lil Peep & XXXTENTACION < Lil Peep | XXXTENTACION
Lil Wayne & French Montana Or Too $hort Or Tyga < Lil Wayne | French Montana | Too $hort | Tyga
Lil Wayne & Niia < Lil Wayne | Niia
Lil' Mo & Sacario < Lil' Mo | Sacario
Lil' Mo & Vita < Lil' Mo | Vita
Lil' Phat & Lil' Boosie < Lil' Phat | Lil Boosie
Lillywood & Robin Schulz < Lilly Wood | Robin Schulz
Linda Martell & Shaboozey < Linda Martell | Shaboozey
Lloyd Banks & Ca$his < Lloyd Banks | Ca$his
Louis Prima And Keely Smith < Louis Prima | Keely Smith
Lucas Grabeel & Ashley Tisdale < Lucas Grabeel | Ashley Tisdale
Ludacris & DJ Frank E < Ludacris | DJ Frank E
Ludacris Co-Starring Chris Brown & Sean Garrett < Ludacris | Chris Brown | Sean Garrett
Ludacris Co-Starring T-Pain < Ludacris | T-Pain
M. Shadows And Synyster Gates < M. Shadows | Synyster Gates
Mack 10 & Ms. Toi < Mack 10 | Ms. Toi
Mack 10 & Tha Dogg Pound < Mack 10 | Tha Dogg Pound
Maren Morris & Grey < Maren Morris | Grey
Mario Winans & Tammy Ruggeri < Mario Winans | Tammy Ruggeri
Marshmello & Anne-Marie < Marshmello | Anne-Marie
Mase & Blinky Blink < Mase | Blinky Blink
Megan Thee Stallion & RM < Megan Thee Stallion | RM
Melanie with The Edwin Hawkins Singers < Melanie | The Edwin Hawkins' Singers
Melissa Etheridge & Joss Stone < Melissa Etheridge | Joss Stone
Metro Boomin, 21 Savage & Young Nudy < Metro Boomin | 21 Savage | Young Nudy
Mike Jones & Mr. ColliPark < Mike Jones | Mr. ColliPark
Mike Reno And Ann Wilson < Mike Reno | Ann Wilson
Mike Shorey & Lil' Mo < Mike Shorey | Lil' Mo
Missy "Misdemeanor" Elliott & Mocha < Missy Elliott | Mocha
Missy Elliott & Angie Mar < Missy Elliott | Angie Martinez
Missy Elliott & Lil Kim < Missy Elliott | Lil' Kim
Mystikal & Infamous 2.0 < Mystikal | Infamous 2.0
N*E*R*D & Rihanna < N*E*R*D | Rihanna
Nancy Sinatra & Lee Hazlewood < Nancy Sinatra | Lee Hazlewood
Nas & Bravehearts < Nas | Bravehearts
Nate Dogg & I-20 < Nate Dogg | I-20
Neil Sedaka & Dara Sedaka < Neil Sedaka | Dara Sedaka
Nicki Minaj & M.I.A. < Nicki Minaj | M.I.A.
Nicki Minaj & MadeinTYO < Nicki Minaj | MadeinTYO
Nicki Minaj & Murda Beatz < Nicki Minaj | Murda Beatz
Nicky Youre & dazy < Nicky Youre | dazy
Ol' Dirty Bastard & Introducing Mya < Ol' Dirty Bastard | Mya
Olga Merediz & Encanto Cast < Olga Merediz
Stephanie Beatriz & Encanto Cast < Stephanie Beatriz
Olivia Newton-John And The Electric Light Orchestra < Olivia Newton-John | Electric Light Orchestra
Olivia Rodrigo & Robert Smith < Olivia Rodrigo | Robert Smith
Omar Courtz & Dei V < Omar Courtz | Dei V
Oscar Maydon & Fuerza Regida < Oscar Maydon | Fuerza Regida
P. Diddy & Murphy Lee < Diddy | Murphy Lee
Paul Anka with Odia Coates < Paul Anka | Odia Coates
Paul Anka/Odia Coates < Paul Anka | Odia Coates
Paul Anka-Geo. Hamilton IV-Johnny Nash < Paul Anka | George Hamilton IV | Johnny Nash
Paul Anthony & Bow Legged Lou < Paul Anthony | Bow Legged Lou
Paul Simon/Phoebe Snow < Paul Simon | Phoebe Snow
Peabo Bryson/Roberta Flack < Peabo Bryson | Roberta Flack
Perry Como And The Fontane Sisters < Perry Como | The Fontane Sisters
Pharrell & Uncle Charlie Wilson < Pharrell Williams | Charlie Wilson
Phil Collins and Marilyn Martin < Phil Collins | Marilyn Martin
Playboi Carti & Skepta < Playboi Carti | Skepta
Plies Or OJ Da Juiceman < Plies | OJ Da Juiceman
Pooh Shiesty Or DaBaby < Pooh Shiesty | DaBaby
Post Malone & Clever < Post Malone | Clever
Pusha T, 2 Chainz < Pusha T | 2 Chainz
R. Kelly & Jay-Z < R. Kelly | JAY-Z
R. Kelly Or Bow Wow (Featuring T.I. & T-Pain) < R. Kelly | Bow Wow | T.I. | T-Pain
Redman/Method Man < Redman | Method Man
Rema & Selena Gomez < Rema | Selena Gomez
Remy Ma & Jay Z < Remy Ma | JAY-Z
Rex Smith/Rachel Sweet < Rex Smith | Rachel Sweet
Rob49 & 21 Savage < Rob49 | 21 Savage
Rod Wave & Wet < Rod Wave | Wet
Roddy Ricch & Hit-Boy < Roddy Ricch | Hit-Boy
Rufus/Chaka Khan < Rufus | Chaka Khan
SZA & King Gizzard & The Lizard Wizard < SZA | King Gizzard & The Lizard Wizard
Sage The Gemini & Lookas < Sage The Gemini | Lookas
Saja Boys: Andrew Choi < Saja Boys | Andrew Choi
Sam Smith & Kim Petras < Sam Smith | Kim Petras
ScHoolboy Q & Hollis < ScHoolboy Q | Hollis
ScHoolboy Q & Santigold < ScHoolboy Q | Santigold
Scotty McCreery & Hootie & The Blowfish < Scotty McCreery | Hootie & The Blowfish
Sean Paul & Anne-Marie < Sean Paul | Anne-Marie
Sheryl Crow Or Allison Moorer < Sheryl Crow | Allison Moorer
Siete7x & Roddy Ricch < Siete7x | Roddy Ricch
Sons Of Funk And Mo B. Dick < Sons Of Funk | Mo B. Dick
Stan Getz/Astrud Gilberto < Stan Getz | Astrud Gilberto
Stan Getz/Charlie Byrd < Stan Getz | Charlie Byrd
Stanley Clarke/George Duke < Stanley Clarke | George Duke
Styles & Jadakiss < Styles P. | Jadakiss
Sugarloaf/Jerry Corbetta < Sugarloaf | Jerry Corbetta
Summer Walker & JT < Summer Walker | JT
Suzi Quatro & Chris Norman < Suzi Quatro | Chris Norman
Swedish House Mafia & The Weeknd < Swedish House Mafia | The Weeknd
T-Pain & Johnta Austin < T-Pain | Johnta Austin
T-Pain & Kandi Girl < T-Pain | Kandi Girl
T-Pain & Tay Dizm < T-Pain | Tay Dizm
T.I. + Pharrell < T.I. | Pharrell Williams
Tame Impala & FKA Twigs < Tame Impala | FKA Twigs
Tame Impala & JENNIE < Tame Impala | JENNIE
Tamia Or Ashanti < Tamia | Ashanti
The Edge & Rihanna < The Edge | Rihanna
The Jordanaires and The Imperials Quartet < The Jordanaires | The Imperials Quartet
The Notorious B.I.G. & Busta Rh < The Notorious B.I.G. | Busta Rhymes
Tiara Thomas Or Rihanna < Tiara Thomas | Rihanna
Tiera Kennedy & Reyna Roberts < Tiera Kennedy | Reyna Roberts
Trick Daddy & Lil' Boosie < Trick Daddy | Lil Boosie
Tyga & Kevin McCall < Tyga | Kevin K-MAC McCall
Tyson James & Chandler Crump < Tyson James | Chandler Crump
Vanessa Williams/Brian McKnight < Vanessa Williams | Brian McKnight
Waylon & Willie < Waylon Jennings | Willie Nelson
Whitney Houston & CeCe Winans < Whitney Houston | CeCe Winans
WizKid & Kyla < Wizkid | Kyla
YNW Melly & 9lokknine < YNW Melly | 9lokknine
Ye & Andre Troutman < Kanye West | Andre Troutman
Ying Yang Twins & Mr. ColliPark < Ying Yang Twins | Mr. ColliPark
Yolanda Be Cool & Dcup < Yolanda Be Cool | Dcup
Young Buck & Eightball & MJG < Young Buck | Eightball & MJG
Young Dro & Gucci Mane < Young Dro | Gucci Mane
Young Thug & M.I.A. < Young Thug | M.I.A.
YoungThreat & Peysoh < YoungThreat | Peysoh
Zac Efron & Vanessa Anne Hudgens < Zac Efron | Vanessa Hudgens
Zara Larsson & MNEK < Zara Larsson | MNEK
Zay Hilfigerrr & Zayion McCall < Zay Hilfigerrr | Zayion McCall
Zayn / Taylor Swift < Zayn | Taylor Swift
will.i.am Or Juicy J < will.i.am | Juicy J
¥$: Kanye West & Ty Dolla $ign < Kanye West | Ty Dolla $ign
¥$: Ye & Ty Dolla $ign < Kanye West | Ty Dolla $ign
Tone & Kobe Bryant < Kobe Bryant
Joe Cocker with Leon Russell & The Shelter People < Joe Cocker | Leon Russell
Cliff Richard and The Drifters < Cliff Richard
Irv Gotti Presents The Inc. < Ja Rule | Ashanti
Otis & Carla < Otis Redding | Carla Thomas
Paul & Linda McCartney < Paul McCartney | Linda McCartney
Pimp C And The Shocker < Pimp C | Silkk The Shocker
Young D & Superpower < Young D | Superpower
Wacko & Skip < Wacko | Skip
Ken Darby Singers & John Scott Trotter & His Orchestra < The Ken Darby Singers
''')
# new name < name in the file | other names that should find it. Facts are worked out again from the chart
RENAME = table('''
Jennifer Rush < Jennifer Rush (Duet
Subway < Subway (Featuring 702)
Patrick Swayze < Patrick Swayze (Featuring Wendy Fraser)
Ol Skool < Ol Skool [Featuring Keith Sweat & Xscape]
Santa Esmeralda < Santa Esmeralda Starring Leroy Gomez
The Partridge Family < The Partridge Family Starring Shirley Jones
The Velvets < The Velvets featuring Virgil Johnson
The Brass Ring < The Brass Ring featuring Phil Bodner
Celebration < Celebration featuring Mike Love
Apollo 100 < Apollo featuring Tom Parker
Vik Venus < Vik Venus Alias: Your Main Moon Man
Big Dee Irwin < Big Dee Irwin (with Little Eva)
Little Jimmy Osmond < Little Jimmy Osmond with The Mike Curb Congregation
Pratt & McClain < Pratt & McClain with Brother Love
Marvin Hamlisch < Marvin Hamlisch/"The Sting"
Russell Thompkins Jr. < Russell Thompkins,Jr.
THE ANXIETY < THE ANXIETY: WILLOW & Tyler Cole
The Barbusters < The Barbusters (Joan Jett And The Blackhearts)
Mitch Miller < Mitch Miller and his "Sing Along
Eddie Levert < Eddie Levert)
The Wild Pair < The Wild Pair)
Vonda Shepard < Vonda Shepard)
Do Or Die < Do Or Die (Featuring Twista)
Lipps, Inc. < Lipps
Mia X < Mia
MØ < M0
Faith, Hope And Charity < Hope And Charity
Isley, Jasper, Isley < Isley
McGuinn, Clark & Hillman < McGuinn
Ray, Goodman & Brown < Goodman & Brown
Hamilton, Joe Frank & Reynolds < Joe Frank & Reynolds
The Souther, Hillman, Furay Band < The Souther
The Checkmates, Ltd. < Sonny Charles And The Checkmates
Ecstasy, Passion & Pain < Passion & Pain
Inez & Charlie Foxx < Inez Foxx with Charlie Foxx
Sylvia Robinson < Sylvia (r&b)
Ashton, Gardner & Dyke < Gardner & Dyke
Artists Of Then, Now & Forever < Now & Forever
Dancer, Prancer And Nervous < Prancer And Nervous
Marilyn McCoo & Billy Davis Jr. < Marilyn McCoo & Billy Davis
''')
ADD = ['Sonny & Cher', 'Tony Orlando & Dawn', 'Dion & The Belmonts', 'Bob Marley And The Wailers']
DROP = ['Jr.', 'Ltd.', 'Inc.', 'Ray', 'Hamilton', 'Do', 'Hillman', 'Clark & Hillman', 'Furay Band', 'Faith', 'Ecstasy', 'Mo', 'Mitch" Chorus',
        'His Orchestra And Chorus', 'Dawn', 'Inez Foxx', 'Ashton', 'Artists Of Then']
# billings a player may type, for groups that stay under their usual name
ALSO = {'The Supremes': 'Diana Ross & The Supremes', 'The Miracles': 'Smokey Robinson & The Miracles', 'Wings': 'Paul McCartney & Wings',
        'Raydio': 'Ray Parker Jr. & Raydio', 'The First Edition': 'Kenny Rogers & The First Edition', 'MØ': 'MO', 'Sylvia Robinson': 'Sylvia',
        'Mitch Miller': 'Mitch Miller and his Orchestra and Chorus', 'Lilly Wood': 'Lilly Wood & The Prick', 'Tony Orlando & Dawn': 'Dawn',
        'The Checkmates, Ltd.': 'Sonny Charles And The Checkmates', 'Inez & Charlie Foxx': 'Inez Foxx', 'Kool Moe Dee': 'Kool Mo Dee',
        'Pras Michel': 'Pras', 'Johnny Maestro': 'Johnny Mastro', 'Daryl Hall John Oates': 'Hall & Oates'}
# tidier than what the merge or the old file gives
ALT = {'Blood, Sweat & Tears': '', 'Earth, Wind & Fire': '', 'Emerson, Lake & Palmer': '', 'Peter, Paul & Mary': '', 'Tyler, The Creator': '', 'Elton John': '', 'Ozzy Osbourne': '',
       'Crosby, Stills & Nash': 'Crosby, Stills, Nash & Young / CSNY', 'Andy Williams': '', 'Aretha Franklin': '', 'Hank Williams Jr.': '', 'Hayley Mills': '', 'Immature': 'IMx', 'Patti Austin': '',
       'Lisa Lisa And Cult Jam': '', 'Barry DeVorzon and Perry Botkin': '', 'Captain & Tennille': '', 'Beyonce': '', 'The Five Stairsteps': 'The 5 Stairsteps', 'Herb Alpert & The Tijuana Brass': "Herb Alpert's Tijuana Brass",
       'Duane Eddy And The Rebels': '', 'The Chipmunks': 'Alvin And The Chipmunks / David Seville And The Chipmunks'}
# chart billings to read as this act (regular expressions on the whole billing) where cutting it into pieces isn't enough or goes wrong
READ = {'Artists Of Then, Now & Forever': r'^Artists Of Then',
        'Paul Revere & The Raiders': r'^(The|Paul Revere & The) Raiders', 'Marilyn McCoo & Billy Davis Jr.': r'^Marilyn McCoo & B', 'Ashton, Gardner & Dyke': r'^Ashton, G', 'Dancer, Prancer And Nervous': r'Prancer And', 'The Ken Darby Singers': r'Ken Darby',
        'Linda McCartney': r'Linda McCartney', 'The Chipmunks': r'Chipmunks', 'MØ': r'\bM[O0]$', 'Sylvia Robinson': r'^Sylvia (\(r&b\)|And)', 'Lipps, Inc.': r'^Lipps', 'Isley, Jasper, Isley': r'^Isley,', 'McGuinn, Clark & Hillman': r'^McGuinn,',
        'Ray, Goodman & Brown': r'^Ray, Good', 'Hamilton, Joe Frank & Reynolds': r'^Hamilton, Joe', 'The Souther, Hillman, Furay Band': r'^The Souther,',
        'Faith, Hope And Charity': r'^Faith, Hope', 'Ecstasy, Passion & Pain': r'^Ecstasy, P', 'The Checkmates, Ltd.': r'Checkmates, Ltd', 'Do Or Die': r'^Do Or Die',
        'Mitch Miller': r'^Mitch Miller', 'Apollo 100': r'^Apollo (100|feat)', 'THE ANXIETY': r'^THE ANXIETY', 'Tony Orlando & Dawn': r'^(Dawn( Feat.*)?|Tony Orlando & Dawn)$',
        'Yoko Ono': r'\bYoko\b', 'Mia X': r'\bMia X\b', 'Freedom Williams': r'F\. Williams|Freedom Williams', 'Vanessa Hudgens': r'Vanessa (Anne )?Hudgens', 'Lilly Wood': r'Lilly ?wood',
        'Vita': r'\bVita\b', 'Kobe Bryant': r'Kobe Bryant', 'Inez & Charlie Foxx': r'^Inez Foxx', 'Kool Moe Dee': r'Kool Moe? Dee', 'A Great Big World': r'^A Great Big World',
        'Amil': r'^Amil\b|\bAmil \(', 'The Cataracs': r'Cataracs', 'Pras Michel': r'\bPras\b', 'JT': r'Summer Walker & JT|City Girls', 'Clever': r'& Clever$',
        'Russell Thompkins Jr.': r'Russell Thompkins', 'HUNTR/X': r'^HUNTR/X', 'Jeff Beck Group': r'Jeff Beck Group', 'Eightball & MJG': r'Eightball & MJG',
        'King Gizzard & The Lizard Wizard': r'King Gizzard', 'Lenny Williams': r'Lenny Williams|^L\. Williams', 'Pratt & McClain': r'^Pratt & McClain',
        'Ol Skool': r'^Ol Skool', 'Sonny & Cher': r'^Sonny & Cher', 'Dion & The Belmonts': r'^Dion & The Bel', 'Bob Marley And The Wailers': r'^Bob Marley',
        'The Pinafores': r'Pinafores', 'The Andrews Sisters': r'Andrews Sisters', 'The Imperials Quartet': r'Imperials Quartet', 'Marvin Hamlisch': r'^Marvin Hamlisch',
        'Mitchell Ayres And His Orchestra': r'Mitchell Ay', 'The Edwin Hawkins\' Singers': r'Edwin Hawkins', 'David A. Stewart': r'^David A\. Stewart', 'PJ': r'& PJ$', 'Wet': r'& Wet$',
        'Disciples': r'Calvin Harris & Disc', 'Grey': r'& Grey\b|, Grey', 'Hollis': r'\bHollis$', 'Ali': r'Ali & Murphy', 'Brian Casey': r'Brandon Casey', 'Brandon Casey': r'Brandon Casey', 'Paul Anthony': r'Bow Legged Lou', 'Bow Legged Lou': r'Bow Legged Lou', 'Mora': r'& Mora$', 'Kyla': r'& Kyla$', 'Spooks': r'Spooks',
        'Robert Smith': r'& Robert Smith$', 'Dev': r'& Dev$|^Dev\b'}
OWN = {'Puff Daddy & The Family': ['Diddy'], 'Timbaland & Magoo': ['Timbaland']}  # not a guest on their own group's songs
NAMECATS = ('letter', 'mword', 'oneword')
# "on a song with X" categories to fold into another one, beyond SAME and SPLIT_UP; None = remove
WITH = {'Tyler': 'Tyler, The Creator', 'The Creator': 'Tyler, The Creator', 'Cee-Lo': 'CeeLo Green', 'Jay Z': 'JAY-Z', "Lil' Wayne": 'Lil Wayne', 'Crosby': None, 'Jr.': None, 'Mo': None, 'Mia': None}


def main():
    raw = open(DATA).read(); d = json.loads(raw); C, P = d['cats'], d['players']
    cid = {c[1]: i for i, c in enumerate(C)}; W = 'has been on a Hot 100 song with '
    if not any(c[0] == 'feat' for c in C): sys.exit('already done')
    songs = {}
    for r in csv.DictReader(open(SRC)):
        s = songs.setdefault((r['title'], r['performer']), {'t': r['title'], 'p': r['performer'], 'pk': 999, 'w': 0, 'y': set()})
        s['pk'] = min(s['pk'], int(r['peak_pos'])); s['w'] = max(s['w'], int(r['wks_on_chart'])); s['y'].add(int(r['chart_week'][:4]))
    bykey = collections.defaultdict(list)
    for s in songs.values():
        # the whole billing, the sides of "featuring", then every piece of it
        s['k'] = {key(s['p'])} | {key(x) for x in WHOLE.split(s['p'])} | {key(x) for x in CUT.split(JR.sub(' ', s['p'])) if x}
        s['k'].discard('')
        for k in s['k']: bykey[k].append(s)
    by = collections.defaultdict(list)
    for p in P: by[p[0]].append(p)
    get = lambda n: by[n][0] if len(by[n]) == 1 else sys.exit(f'{n}: {len(by[n])} entries')
    gone, names, log = set(), collections.defaultdict(set), []
    typ = lambda p, *t: {c for c in p[4] if C[c][0] in t}
    year = lambda p: [int(y) for y in re.findall(r'\d{4}', p[1])]

    def namecats(n):
        b = re.sub(r'^the ', '', n.lower()); c = re.search(r'[a-z0-9]', b); out = set(); c = c and c.group(0).upper()
        add = lambda l: out.add(cid[l])
        if c and c.isalpha(): add(f'has a name starting with {c} (ignoring "The")')
        if re.search(r'\b(Band|Orchestra)\b', n, re.I): add('has "Band" or "Orchestra" in their name')
        if re.search(r'\b(Boys|Girls|Brothers|Sisters)\b', n, re.I): add('has "Boys", "Girls", "Brothers" or "Sisters" in their name')
        if re.search(r"\b(Lil|Little)\b", n, re.I): add('has "Lil" or "Little" in their name')
        if re.search(r'\b(MC|DJ)\b', n): add('has "MC" or "DJ" in their name')
        if re.match('the ', n, re.I): add('has a name starting with "The"')
        if re.search(r'\d', n): add('has a number in their name')
        if '&' in n: add('has an "&" in their name')
        if ' ' not in n: add('has a one-word name (like Adele)')
        return out

    def facts(n):
        "songs the act is billed on, and what they prove"
        if n in READ: ss = [s for s in songs.values() if re.search(READ[n], s['p'])]
        elif n in credits.SKIP or n in ('Birdman', 'Art Garfunkel'): ss = []  # names that match other people's billings
        else: ss = list({id(s): s for k in {key(x) for x in names[n] | {n}} for s in bykey[k]}.values())
        ss = [s for s in ss if not any(n == a and re.search(rx, s['p'], re.I) for a, rx in credits.NOT)]
        out, L = set(), lambda ok, l: ok and out.add(cid[l])
        t10, n1 = sum(s['pk'] <= 10 for s in ss), sum(s['pk'] == 1 for s in ss); ys = {y for s in ss for y in s['y']}
        L(n1 >= 1, 'has had a #1 hit on the Billboard Hot 100'); L(t10 >= 1, 'has had a top-10 hit'); L(t10 >= 10, 'has had 10 or more top-10 hits')
        L(t10 >= 20, 'has had 20 or more top-10 hits'); L(n1 >= 3, 'has had 3 or more #1 hits'); L(n1 >= 8, 'has had 8 or more #1 hits')
        L(len(ss) >= 25, 'has had 25 or more songs on the Hot 100'); L(len(ss) >= 75, 'has had 75 or more songs on the Hot 100')
        L(any(s['w'] >= 52 for s in ss), 'had a song stay on the Hot 100 for a year or more'); L(len({y // 10 for y in ys}) >= 4, 'had hits in 4 or more different decades')
        L(t10 == 1 and len({re.sub(r'\W', '', s['t'].lower()) for s in ss}) == 1, 'is a one-hit wonder (one top-10 hit and nothing else charted)')
        for y in ys: L(True, f'had a Hot 100 hit in the {y // 10 * 10}s')
        for i, c in enumerate(C):
            if c[0] == 'tword':
                w = re.search('"(.+)"', c[1]).group(1)
                if any(s['pk'] <= 40 and re.search(rf'\b{w}\b', s['t'], re.I) for s in ss): out.add(i)
        me = {key(x) for x in names[n] | {n}}
        for s in ss:
            for k in s['k'] - me:
                if k in withs and k not in ('mia', 'mo', 'do', 'joe', 'baby', 'jr', 'love', 'case', 'eve', 'total', 'common', 'game', 'logic'): out.add(withs[k])
        return out, ss

    def dates(p, first, last):
        old = typ(p, 'bdec', 'fyr'); p[4] = [c for c in p[4] if c not in old] + [cid[f'first hit the Hot 100 in {first}'], cid[f'first hit the Hot 100 in the {first // 10 * 10}s']]
        p[1] = f'{first}–{last}' if last > first else str(first)

    withs = {key(c[1][len(W):]): i for i, c in enumerate(C) if c[0] == 'collab'}
    one = cid['is a one-hit wonder (one top-10 hit and nothing else charted)']; touched = set()

    for n, vs in SAME.items():
        p = get(n); es = [p] + [get(v) for v in vs]; ys = [y for e in es for y in year(e)]; names[n] |= set(vs)
        for e in es[1:]:
            p[4] = sorted(set(p[4]) | (set(e[4]) - typ(e, 'bdec', 'fyr', 'feat', *NAMECATS) - {one})); p[3] = max(p[3], e[3]); gone.add(id(e))
        dates(p, min(ys), max(ys))
        touched.add(n)
        nn = ' ' + re.sub(r'[^a-z0-9 ]', '', n.lower())
        alt = [v for v in vs if not re.search(r'\(|\[|"|duet|featuring|presents|^&| And His | of the | the voice', v, re.I) and ' ' + re.sub(r'[^a-z0-9 ]', '', v.lower()) not in nn]
        if alt: p[5:] = [' / '.join(([p[5]] if len(p) > 5 else []) + alt)]

    def new(n, known, extra=()):
        "a new entry, with everything the chart proves"
        f, ss = facts(n)
        if not ss: sys.exit(f'no songs for {n}')
        best = min(ss, key=lambda s: (s['pk'], -s['w'])); ys = [y for s in ss for y in s['y']]
        p = [n, '', f"“{best['t']}”", known, sorted(f | set(extra) | namecats(n))]; dates(p, min(ys), max(ys)); P.append(p); by[n] = [p]
        log.append((n, p[1], [f"{s['p']}: {s['t']}" for s in ss][:4], len(ss)))
        return p

    for n, vs in RENAME.items():
        e = get(vs[0]); gone.add(id(e)); keep = typ(e, 'mgenre', 'xmas')
        if by.get(n) and id(by[n][0]) not in gone: sys.exit(f'{n} is there already')
        names[n] |= set(vs); new(n, e[3], keep)
    for n in ADD: new(n, 1)
    xmas = cid['has a Christmas or holiday song on the Hot 100']
    fresh = {}
    for n, who in SPLIT_UP.items():
        e = get(n); gone.add(id(e))
        for w in who:
            if by.get(w): touched.add(w); q = by[w][0]; assert id(q) not in gone, (n, w)
            else: q = fresh.setdefault(w, None) or new(w, 0); fresh[w] = q; q[3] = max(q[3], e[3])
            if xmas in e[4] and xmas not in q[4]: q[4].append(xmas)
    for n in DROP: gone.add(id(get(n)))
    more = {}
    for n in sorted(touched):
        p = by[n][0]; f, ss = facts(n); more[n] = sorted(C[c][1] for c in f - set(p[4]) - {one})
        if one in p[4] and len({re.sub(r'\W', '', s['t'].lower()) for s in ss}) > 1: p[4].remove(one)
        p[4] = list(set(p[4]) | (f - {one}))
    for n, a in ALSO.items():
        if by.get(n): p = by[n][0]; p[5:] = [' / '.join(([p[5]] if len(p) > 5 and p[5] else []) + ([a] if len(p) < 6 or a not in p[5] else []))]
    for n, a in ALT.items(): p = by[n][0]; p[5:] = [a] if a else []
    # "on a song with X" categories follow the same merges
    to = {v: [n] for n, vs in SAME.items() for v in vs}; to.update(SPLIT_UP); to.update({v: [n] for n, vs in RENAME.items() for v in vs}); to.update({k: [v] if v else [] for k, v in WITH.items()})
    move, kill = {}, {i for i, c in enumerate(C) if c[0] == 'feat'}
    for i, c in enumerate(C):
        x = c[1][len(W):] if c[0] == 'collab' else None
        if x not in to: continue
        if len(to[x]) == 1 and W + to[x][0] not in cid: c[1] = W + to[x][0]; cid[c[1]] = i; continue  # just a new name
        kill.add(i); move[i] = [cid[W + t] for t in to[x] if W + t in cid]
    live = [p for p in P if id(p) not in gone]
    for p in live:
        s = set(p[4])
        for c in list(s):
            if c in kill: s.discard(c); s |= set(move.get(c, ()))
        s.discard(cid.get(W + p[0])); s -= {cid[W + x] for x in OWN.get(p[0], ())}; p[4] = s
    # new numbers, players in name order
    n = collections.Counter(c for p in live for c in p[4]); keep = [i for i in range(len(C)) if i not in kill and n[i]]; at = {o: k for k, o in enumerate(keep)}
    for p in live: p[4] = sorted(at[c] for c in p[4])
    live.sort(key=lambda p: p[0])
    lab = {W + x: W + (t[0] if t else '') for x, t in to.items()}; have = {C[i][1] for i in keep}
    op = {t: list(dict.fromkeys(lab.get(l, l) for l in ls)) for t, ls in d['op'].items()}
    out = {**d, 'cats': [C[i] for i in keep], 'players': live, 'c0': len(keep), 'op': {t: [l for l in ls if l in have] for t, ls in op.items()}}
    if '-v' in sys.argv:
        for l in log: print(*l, sep=' | ')
        for n, m in more.items(): m and print('also', n, m)
        print('categories removed:', [C[i][1] for i in sorted(kill)])
    print(f"{len(P) - len(log)} -> {len(live)} artists ({len(gone)} billings gone, {len(log)} new), {len(C)} -> {len(keep)} categories; openers", {t: (len(ls), len(out['op'][t])) for t, ls in d['op'].items()})
    dup = [k for k, v in collections.Counter(key(p[0]) for p in live).items() if v > 1]; print('same name twice:', dup)
    if '--write' in sys.argv: open(DATA, 'w').write(json.dumps(out, separators=(',', ':'), ensure_ascii='\\u' in raw))


if __name__ == '__main__':
    main()
