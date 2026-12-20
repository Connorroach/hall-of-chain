# Hand-checked animal facts for the Animals subject (Hall of Chain).
# One line per animal:  Name | other names (search only) | class | tags
# class: M mammal, B bird, R reptile, A amphibian, F fish, I insect, S arachnid, C crustacean, L mollusk, O other sea invertebrate
# Tag codes are defined in animals.py (TAGS). Continents = native wild range only (none for worldwide domestic animals).
# Rule: a generic movie/team/zodiac animal ("Bears", "Owl", "Monkey") is tagged on every animal of that kind in the list.
ROWS = """
African elephant|elephant savanna elephant|M|her AF sav herd tusk calf thr trunk
Asian elephant|elephant indian elephant|M|her AS rf herd tusk calf thr jb trunk nat
Lion|lioness|M|car AF AS sav cat mane cub thr nfl lk pack mdg nat
Tiger|bengal tiger siberian tiger|M|car AS cat str cub thr nfl mlb jb kfp pooh zod nat
Leopard|black panther panther|M|car AF AS sav cat spot cub thr noc jb nfl
Snow leopard||M|car AS mtn cat spot cub thr
Jaguar|black jaguar|M|car SA NA rf cat spot cub nfl
Cheetah||M|car AF sav cat spot cub thr AS str
Cougar|mountain lion puma panther florida panther|M|car NA SA mtn cat cub nfl nhl
Lynx|canada lynx eurasian lynx|M|car NA EU AS cat spot
Bobcat||M|car NA cat spot str
Ocelot||M|car SA NA rf cat spot noc str
Serval||M|car AF sav cat spot str
Caracal||M|car AF AS des cat
House cat|cat kitten kitty|M|car cat pet str
Gray wolf|wolf grey wolf timberwolf arctic wolf|M|car NA EU AS dog pack nba jb
Arctic fox||M|car arc dog chg
Red fox|fox|M|car NA EU AS AF dog
Fennec fox||M|car AF des dog noc
Coyote||M|car NA dog pack
Dog|puppy domestic dog|M|car omn dog pet zod
African wild dog|painted wolf painted dog|M|car AF sav dog pack spot thr
Dingo||M|car AU dog pack
Spotted hyena|hyena|M|car AF sav spot pack cub noc lk
Brown bear|grizzly bear grizzly kodiak bear|M|omn NA EU AS mtn bear hib cub hump nfl mlb nhl nba pooh nat
American black bear|black bear|M|omn NA bear hib cub nfl mlb nhl pooh
Polar bear||M|car arc bear cub thr nfl mlb nhl
Giant panda|panda panda bear|M|her AS mtn bear bw cub thr nfl mlb nhl kfp nat
Sloth bear||M|omn AS bear cub thr nfl mlb nhl jb
Sun bear||M|omn AS rf bear cub thr nfl mlb nhl
Spectacled bear|andean bear|M|omn SA mtn bear cub thr nfl mlb nhl
Red panda||M|her omn AS mtn cub thr kfp str
Raccoon||M|omn NA noc str
Skunk||M|omn NA noc bw str bambi
Opossum|possum virginia opossum|M|omn NA mar joey noc SA bambi
Kangaroo|red kangaroo|M|her AU mar joey pooh nat
Wallaby||M|her AU mar joey
Koala|koala bear|M|her AU mar joey noc thr
Wombat||M|her AU mar joey noc
Tasmanian devil||M|car AU mar joey noc thr
Sugar glider||M|omn AU mar joey noc pet
Platypus|duck-billed platypus|M|car AU fw eggm ven noc
Echidna|spiny anteater|M|car AU eggm quill ins
Numbat||M|car AU mar joey ins str thr
Gorilla||M|her AF rf pri ape thr
Chimpanzee|chimp|M|omn AF rf pri ape thr mdg
Bonobo||M|omn AF rf pri ape thr
Orangutan||M|her omn AS rf pri ape thr jb
Gibbon||M|her omn AS rf pri ape thr
Baboon||M|omn AF sav pri mon lk zod jb
Mandrill||M|omn AF rf pri mon thr lk zod jb
Capuchin monkey|capuchin|M|omn SA NA rf pri mon zod jb
Howler monkey||M|her SA NA rf pri mon zod jb
Spider monkey||M|her SA NA rf pri mon thr zod xn jb
Squirrel monkey||M|omn SA rf pri mon zod xn jb
Japanese macaque|snow monkey macaque|M|omn AS mtn pri mon zod jb
Proboscis monkey||M|her AS rf pri mon thr zod jb
Golden langur||M|her AS pri mon thr kfp zod jb
Ring-tailed lemur|lemur|M|her omn AF mad pri str thr mdg
Aye-aye||M|omn AF mad rf pri noc thr mdg
Sloth|three-toed sloth two-toed sloth|M|her omn SA NA rf
Giant anteater|anteater|M|car SA ins thr xn
Armadillo||M|car omn NA SA shell ins noc
Aardvark||M|car AF sav ins noc
Pangolin||M|car AF AS ins noc thr
Hedgehog||M|car omn EU AF AS quill noc hib pet
Porcupine||M|her NA SA AF AS EU rod quill noc
Beaver||M|her NA EU fw rod nat
Squirrel|gray squirrel red squirrel|M|omn NA EU AS rod AF SA bambi
Chipmunk||M|omn NA AS rod hib str
Groundhog|woodchuck|M|her NA rod hib
Prairie dog||M|her NA rod xn
Capybara||M|her SA fw rod
Guinea pig|cavy|M|her rod pet xn
Hamster||M|omn rod pet noc
Gerbil||M|omn rod pet
Mouse|house mouse mice|M|omn rod pet bambi
Rat|brown rat|M|omn rod pet zod
Naked mole-rat|mole rat|M|her AF rod xn
Chinchilla||M|her SA mtn rod pet thr
Rabbit|bunny european rabbit|M|her EU pet farm zod pooh bambi
Hare|jackrabbit|M|her NA EU AF AS
Vampire bat|bat|M|car SA NA fly noc bat
Fruit bat|flying fox bat|M|her AF AS AU fly noc bat
Mole||M|car EU NA AS
Meerkat||M|car AF des lk ins
Mongoose||M|car AF AS
Honey badger|ratel|M|car AF AS wea bw
Badger||M|omn EU AS NA wea noc str car bw
River otter|otter|M|car NA EU AS SA fw wea AF
Sea otter||M|car NA AS oc wea thr nemo
Giant otter||M|car SA fw rf wea thr
Wolverine||M|car NA EU AS arc mtn wea
Ferret||M|car wea pet
Weasel||M|car NA EU AS wea
Mink||M|car NA EU fw wea
Wild boar|boar|M|omn EU AS AF tusk ung
Warthog||M|omn AF sav tusk ung lk
Pig|hog piglet swine|M|omn farm ung zod pooh
Cow|cattle bull ox cows steer|M|her farm herd horn calf ung zod nba bw
American bison|bison buffalo|M|her NA herd horn hump calf ung
Water buffalo||M|her AS fw farm herd horn calf ung
Cape buffalo|african buffalo|M|her AF sav herd horn calf ung
Yak||M|her AS mtn farm herd horn calf ung
Musk ox|muskox|M|her NA arc herd horn calf ung
Sheep|lamb ram ewe|M|her farm herd ung nfl zod horn
Bighorn sheep|ram bighorn|M|her NA mtn herd horn ung nfl
Goat|billy goat nanny goat|M|her farm horn ung zod
Mountain goat||M|her NA mtn horn ung
Ibex||M|her EU AS AF mtn horn ung
Llama||M|her SA mtn farm herd ung
Alpaca||M|her SA mtn farm herd ung
Vicuña|vicuna|M|her SA mtn herd ung
Bactrian camel|camel two-humped camel|M|her AS des hump herd calf ung
Dromedary|camel arabian camel one-humped camel|M|her AF AS des hump herd calf ung
Horse|pony stallion mare bronco mustang colt|M|her farm herd mane foal ung pet nfl zod
Donkey|burro mule|M|her farm mane foal ung pooh
Zebra||M|her AF sav herd str bw mane foal ung mig mdg nat
Giraffe||M|her AF sav herd spot mane calf ung thr horn mdg
Okapi||M|her AF rf str calf ung thr horn
Hippopotamus|hippo|M|her AF fw tusk calf ung thr mdg
White rhinoceros|white rhino rhino rhinoceros|M|her AF sav horn calf ung
Black rhinoceros|black rhino rhino rhinoceros|M|her AF sav horn calf ung thr
Indian rhinoceros|indian rhino greater one-horned rhino rhino rhinoceros|M|her AS horn calf ung thr
Tapir||M|her SA AS rf calf ung thr trunk bw
Moose|eurasian elk|M|her NA EU AS fw deer ant calf ung
Elk|wapiti|M|her NA AS deer ant calf herd ung
Reindeer|caribou|M|her NA EU AS arc deer ant calf herd mig ung
White-tailed deer|deer whitetail fawn|M|her NA SA deer ant ung nba bambi
Gazelle|thomsons gazelle|M|her AF sav herd horn ung antel
Impala||M|her AF sav herd horn ung antel
Springbok||M|her AF herd horn ung antel nat
Wildebeest|gnu|M|her AF sav herd horn mane calf mig ung antel
Oryx|gemsbok arabian oryx|M|her AF AS des herd horn ung antel nat
Kudu|greater kudu|M|her AF horn str ung antel
Pronghorn|pronghorn antelope|M|her NA herd horn ung
Harbor seal|seal common seal|M|car oc pin spot
Leopard seal||M|car AN oc pin spot xn
Elephant seal||M|car oc pin xn
Sea lion|california sea lion|M|car oc pin nemo xn
Walrus||M|car arc oc pin tusk calf thr
Manatee|sea cow|M|her fw oc NA SA AF calf thr
Dugong||M|her oc calf thr
Blue whale|whale|M|car oc ceta calf mig thr nemo
Humpback whale|whale|M|car oc ceta calf mig
Sperm whale|whale|M|car oc ceta calf thr
Orca|killer whale|M|car oc ceta bw calf pack
Beluga|beluga whale white whale|M|car oc arc ceta calf nemo pack
Narwhal||M|car oc arc ceta tusk calf
Bottlenose dolphin|dolphin|M|car oc ceta calf nfl pack
Bald eagle|eagle american eagle|B|car NA rap fly nfl nat
Golden eagle|eagle|B|car NA EU AS AF mtn rap fly nfl nat
Harpy eagle|eagle|B|car SA NA rf rap fly thr nfl
Peregrine falcon|falcon|B|car NA SA EU AS AF AU rap fly nfl nat
Red-tailed hawk|hawk|B|car NA rap fly nba
Osprey|seahawk fish hawk|B|car NA SA EU AS AF AU fw rap fly mig nfl
Great horned owl|owl|B|car NA SA rap fly noc pooh bambi
Barn owl|owl|B|car NA SA EU AF AS AU rap fly noc pooh bambi
Snowy owl|owl|B|car NA EU AS arc rap fly pooh bambi
Andean condor|condor|B|car SA mtn rap fly thr nat
Vulture|turkey vulture buzzard|B|car NA SA rap fly jb AF EU AS
Raven|common raven|B|omn NA EU AS AF fly nfl
Crow|american crow|B|omn NA fly
Blue jay||B|omn NA fly mlb
Northern cardinal|cardinal redbird|B|omn NA fly nfl mlb stb
Baltimore oriole|oriole|B|omn NA fly mig mlb stb
American robin|robin|B|omn NA fly mig stb
Northern mockingbird|mockingbird|B|omn NA fly stb
Western meadowlark|meadowlark|B|omn NA fly stb
Eastern bluebird|bluebird|B|omn NA fly stb
Black-capped chickadee|chickadee|B|omn NA fly stb
American goldfinch|goldfinch|B|her NA fly stb
Common loon|loon|B|car NA fw fly mig stb nemo
Roadrunner|greater roadrunner|B|car NA des fly stb
Brown pelican|pelican|B|car NA SA oc fly stb nba nemo
Seagull|gull california gull|B|omn oc fly stb nemo
Turkey|wild turkey|B|omn NA fly farm
Chicken|rooster hen chick|B|omn farm pet zod stb nat
Mallard|duck|B|omn NA EU AS fw fly mig duck farm nhl
Goose|canada goose|B|her NA EU AS fw fly mig duck farm
Swan|mute swan trumpeter swan|B|her NA EU AS fw fly duck
Flamingo||B|omn AF SA EU AS NA fw fly
Atlantic puffin|puffin|B|car NA EU oc arc fly bw thr
Albatross||B|car oc fly
Arctic tern|tern|B|car arc oc fly mig
Hummingbird||B|omn NA SA fly mig
Woodpecker||B|omn NA EU AS fly AF SA
Toucan||B|omn SA NA rf fly
Scarlet macaw|macaw parrot|B|her SA NA rf fly par pet
Cockatoo|parrot|B|her AU fly par pet
Budgerigar|budgie parakeet parrot|B|her AU fly par pet
African grey parrot|parrot african gray|B|her AF rf fly par pet thr
Kakapo|parrot|B|her NZ par nofly noc thr
Kiwi||B|omn NZ nofly noc nat
Ostrich||B|omn AF sav des nofly
Emu||B|omn AU nofly nat
Cassowary||B|omn AU rf nofly
Emperor penguin|penguin|B|car AN oc nofly peng bw nhl mdg
Adélie penguin|adelie penguin penguin|B|car AN oc nofly peng bw nhl mdg
King penguin|penguin|B|car oc nofly peng bw nhl mdg
African penguin|penguin jackass penguin|B|car AF oc nofly peng bw thr nhl mdg
Peacock|peafowl peahen|B|omn AS fly nat
Crane|red-crowned crane sandhill crane whooping crane|B|omn NA AS fw fly mig kfp AF EU AU
Great blue heron|heron|B|car NA fw fly
Stork|white stork|B|car AF EU fly mig
Hornbill|red-billed hornbill|B|omn AF AS sav fly lk
Kingfisher||B|car fw fly
Pigeon|rock dove dove|B|her fly
Sparrow|house sparrow|B|omn fly
Blue-footed booby|booby|B|car SA NA oc fly
Resplendent quetzal|quetzal|B|her NA rf fly nat
Komodo dragon||R|car AS liz ven thr nat
Green iguana|iguana|R|her SA NA rf liz pet
Marine iguana||R|her SA oc liz
Chameleon|panther chameleon veiled chameleon|R|car AF mad liz chg pet
Leopard gecko|gecko|R|car AS des liz pet noc xn
Bearded dragon||R|omn AU des liz pet
Gila monster||R|car NA des liz ven str
Frilled lizard|frill-necked lizard|R|car AU liz
King cobra|cobra|R|car AS rf snk ven zod
Black mamba|mamba|R|car AF sav snk ven zod
Rattlesnake|diamondback|R|car NA SA des snk ven mlb zod str
Python|ball python burmese python rock python|R|car AF AS snk pet jb zod AU
Boa constrictor|boa|R|car SA NA rf snk pet zod
Anaconda|green anaconda|R|car SA rf fw snk zod
Garter snake||R|car NA snk str pet zod
Viper|pit viper green tree viper|R|car snk ven kfp zod
Sea turtle|green sea turtle loggerhead turtle|R|omn oc tur shell mig thr nemo
Galápagos tortoise|galapagos tortoise giant tortoise tortoise|R|her SA tur shell thr kfp
Box turtle|turtle|R|omn NA tur shell pet
Snapping turtle|turtle|R|omn NA fw tur shell
Nile crocodile|crocodile croc|R|car AF fw croc
Saltwater crocodile|crocodile croc|R|car AU AS fw oc croc
American alligator|alligator gator|R|car NA fw croc
Caiman||R|car SA fw croc NA
Gharial||R|car AS fw croc thr
Tuatara||R|car NZ noc
Poison dart frog|poison frog|A|car SA rf frog ven NA spot
American bullfrog|bullfrog frog|A|car NA fw frog xn
Red-eyed tree frog|tree frog frog|A|car SA NA rf frog noc
Cane toad|toad|A|car SA NA fw frog ven
Axolotl||A|car NA fw pet thr
Salamander|tiger salamander fire salamander|A|car NA EU fw spot AS
Great white shark|great white shark|F|car oc shk thr nhl nemo
Hammerhead shark|hammerhead|F|car oc shk thr nhl nemo
Whale shark|shark|F|car oc shk spot thr nhl nemo xn
Tiger shark|shark|F|car oc shk str nhl xn
Mako shark|shortfin mako shark|F|car oc shk thr nhl nemo
Stingray|ray|F|car oc shk ven mlb nemo
Manta ray|ray|F|car oc shk thr mlb
Clownfish|anemonefish nemo|F|omn oc str pet nemo
Blue tang|regal tang dory|F|her oc pet nemo
Pufferfish|blowfish puffer|F|car oc ven quill nemo
Seahorse||F|car oc chg nemo xn
Moorish idol||F|omn oc str nemo
Anglerfish||F|car oc nemo
Goldfish||F|omn fw pet
Koi|koi carp|F|omn AS fw pet
Betta|siamese fighting fish betta fish|F|car AS fw pet
Salmon||F|car fw oc mig
Bluefin tuna|tuna|F|car oc mig
Swordfish||F|car oc
Sailfish||F|car oc
Blue marlin|marlin|F|car oc mlb
Barracuda||F|car oc
Piranha||F|car SA fw
Catfish||F|omn fw xn
Lionfish||F|car oc str ven quill xn
Electric eel|eel|F|car SA fw
Moray eel|eel|F|car oc
Octopus||L|car oc chg ven noc nemo
Squid|giant squid|L|car oc chg
Snail|garden snail|L|her shell
Jellyfish||O|car oc ven nemo
Starfish|sea star|O|car oc nemo
Sea urchin||O|omn oc quill
Crab||C|omn oc shell nemo
Lobster||C|omn oc shell
Shrimp|cleaner shrimp|C|omn oc shell nemo
Hermit crab|crab|C|omn oc shell pet
Tarantula|spider|S|car ven noc leg8 pet
Black widow|spider black widow spider|S|car NA ven leg8
Scorpion||S|car des ven noc leg8
Honeybee|bee honey bee|I|her fly bee ven
Bumblebee|bee bumble bee|I|her fly bee ven str
Wasp|yellowjacket|I|car fly bee ven str omn
Hornet||I|car fly bee ven str nba
Ant||I|omn bee
Monarch butterfly|monarch butterfly|I|her NA fly mig bfly ven
Moth||I|her fly noc bfly
Ladybug|ladybird|I|car fly spot beet
Firefly|lightning bug|I|car fly noc beet
Dung beetle|beetle|I|fly beet
Praying mantis|mantis|I|car fly kfp
Grasshopper||I|her fly
Cricket||I|omn noc
Dragonfly||I|car fly fw
Cockroach|roach|I|omn noc
Mosquito||I|fly
Housefly|fly|I|omn fly
Cicada||I|her fly
Stick insect|walking stick|I|her pet
"""
