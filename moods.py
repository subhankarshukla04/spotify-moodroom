"""Mood inventory.

CONFIRMED       — validated hits (your liked songs, mined into the right lane).
SAFE_SIDE       — curated unverified picks in the same lane.
DISCOVERY_POOL  — fresh picks NOT in pools yet; one per batch, auto-promotes on full play.
MOODS           — v1 fixed lists for moods that haven't been calibrated yet.

Sampler: 5 from CONFIRMED + 4 from SAFE_SIDE + 1 from DISCOVERY per click,
shuffled. Skip in <30s auto-demotes (CONFIRMED→SAFE) or removes via state.json.
"""

CONFIRMED: dict[str, list[tuple[str, str]]] = {
    "late_night": [
        # === Validated discoveries (we picked → you loved) ===
        ("Wasted", "Don Toliver"),
        ("Last Breath", "Future"),
        ("From Time", "Drake"),
        ("Drama", "Roy Woods"),
        ("Right My Wrongs", "Bryson Tiller"),
        ("Right Now", "PARTYNEXTDOOR"),
        ("Loyal", "PARTYNEXTDOOR"),
        ("Connect", "Drake"),
        ("Crossfaded", "Don Toliver"),
        ("Signs", "Drake"),
        ("Trust", "Brent Faiyaz"),
        ("Surf", "Mac Miller"),
        ("What You Want", "Belly"),
        ("Glow", "Drake"),
        ("Comin Out Strong", "Future"),
        ("Forever", "Majid Jordan"),
        ("Klink", "Smino"),
        ("Tip Toe", "Roddy Ricch"),
        ("Hurt Feelings", "Mac Miller"),
        ("U With Me?", "Drake"),

        # === In-lane tracks from your liked songs ===
        # Drake atmospheric melodic
        ("Furthest Thing", "Drake"),
        ("Marvins Room", "Drake"),
        ("Pound Cake / Paris Morton Music 2", "Drake"),
        ("Crew Love", "The Weeknd"),
        ("Hold On, We're Going Home", "Drake"),
        ("Stars Align", "Majid Jordan"),
        ("Pain 1993", "Drake"),
        ("Trophies", "Drake"),
        ("The Motion", "Drake"),
        ("WAIT FOR U", "Future"),
        ("Fair Trade", "Drake"),
        ("Live For", "The Weeknd"),
        ("9", "Drake"),
        # Travis Scott atmospheric
        ("FRANCHISE", "Travis Scott"),
        ("HIGHEST IN THE ROOM", "Travis Scott"),
        ("MY EYES", "Travis Scott"),
        ("SKELETONS", "Travis Scott"),
        ("YOSEMITE", "Travis Scott"),
        ("coordinate", "Travis Scott"),
        ("CIRCUS MAXIMUS", "Travis Scott"),
        # Don Toliver / Cactus Jack
        ("CHAMPAIN & VACAY", "Travis Scott"),
        ("You", "Travis Scott"),
        ("ATM", "Don Toliver"),
        ("Cardigan", "Don Toliver"),
        ("Mystery Lady", "Masego"),
        # Future melodic
        ("Solo", "Future"),
        ("Double Fantasy", "Future"),
        ("Low Life", "Future"),
        # Weeknd atmospheric
        ("Wicked Games", "The Weeknd"),
        ("The Hills", "The Weeknd"),
        ("The Morning", "The Weeknd"),
        # Kanye atmospheric
        ("Violent Crimes", "Kanye West"),
        ("I Wonder", "Kanye West"),
        # Rocky atmospheric
        ("Sundress", "A$AP Rocky"),
        ("Fashion Killa", "A$AP Rocky"),
        ("Praise The Lord", "A$AP Rocky"),
        # Yeat
        ("My wrist", "Yeat"),
        # Uzi
        ("20 Min", "Lil Uzi Vert"),
        ("The Way Life Goes", "Lil Uzi Vert"),
        # Other
        ("Been Away", "Brent Faiyaz"),
        ("Moonlight", "Chase Atlantic"),
        ("EARFQUAKE", "Tyler, The Creator"),
        ("On Your Own", "Lil Tecca"),
        ("Lollipop", "Lil Wayne"),
    ],

    "throwback_pop": [
        # === In-lane tracks from your liked songs (2010-era radio pop) ===
        ("I Need Your Love", "Calvin Harris"),
        ("Burn", "Ellie Goulding"),
        ("Hate Me", "Ellie Goulding"),
        ("Superheroes", "The Script"),
        ("She Doesn't Mind", "Sean Paul"),
        ("Unwritten", "Natasha Bedingfield"),
        ("Dusk Till Dawn", "ZAYN"),
        ("Applause", "Lady Gaga"),
        ("Colors", "Halsey"),
    ],

    "house_music": [
        # === In-lane tracks from your liked songs (afro-house / Keinemusik / melodic) ===
        ("Anchor Point", "Ahmed Spins"),
        ("Gorah", "Nitefreak"),
        ("Fire Fire", "Shimza"),
        ("Say What", "Rampa"),
        ("Yamore", "MoBlack"),
        ("Innerbloom - Radio Edit", "RÜFÜS DU SOL"),
        ("Ma Tnsani (Yalla Habibi)", "Vanco"),
    ],

    "rage": [
        # === In-lane tracks from your liked songs (high-energy modern trap / rage) ===
        # Travis hard cuts
        ("SICKO MODE", "Travis Scott"),
        ("FE!N", "Travis Scott"),
        ("GOD'S COUNTRY", "Travis Scott"),
        ("I KNOW ?", "Travis Scott"),
        ("TOPIA TWINS", "Travis Scott"),
        ("ESCAPE PLAN", "Travis Scott"),
        ("goosebumps", "Travis Scott"),
        ("MELTDOWN", "Travis Scott"),
        ("NO BYSTANDERS", "Travis Scott"),
        ("THANK GOD", "Travis Scott"),
        ("Antidote", "Travis Scott"),
        ("3500", "Travis Scott"),
        ("DUMBO", "Travis Scott"),
        # Carti
        ("EVIL J0RDAN", "Playboi Carti"),
        ("HBA", "Playboi Carti"),
        ("BACKR00MS", "Playboi Carti"),
        ("ALL RED", "Playboi Carti"),
        ("Shoota", "Playboi Carti"),
        ("Location", "Playboi Carti"),
        # Ken Carson
        ("Yale", "Ken Carson"),
        ("Fighting My Demons", "Ken Carson"),
        ("ss", "Ken Carson"),
        ("overseas", "Ken Carson"),
        # Yeat
        ("OH I DID", "Yeat"),
        ("COMË N GO", "Yeat"),
        ("Monëy so big", "Yeat"),
        ("Flawlëss", "Yeat"),
        ("Nun id change", "Yeat"),
        # Uzi
        ("Just Wanna Rock", "Lil Uzi Vert"),
        ("What You Saying", "Lil Uzi Vert"),
        ("Watch This - ARIZONATEARS Pluggnb Remix", "Lil Uzi Vert"),
        # Future / Drake / Vultures rage
        ("PUFFIN ON ZOOTIEZ", "Future"),
        ("Like That", "Future"),
        ("Push Ups", "Drake"),
        ("FUK SUMN", "¥$"),
        # Other rage canon from library
        ("red sky", "21 Savage"),
        ("NOW OR NEVER", "Tkandz"),
        ("All The Way Live (Spider-Man: Across the Spider-Verse)", "Metro Boomin"),
        ("Stuff", "Lil Baby"),
        ("Plain Jane", "A$AP Ferg"),
        ("Lord Pretty Flacko Jodye 2 (LPFJ2)", "A$AP Rocky"),
        ("LVL", "A$AP Rocky"),
    ],

    "throwback_rap": [
        # === In-lane tracks from your liked songs (2010s rap canon / anthems) ===
        # Drake anthems
        ("Practice", "Drake"),
        ("Fancy", "Drake"),
        ("Energy", "Drake"),
        ("Know Yourself", "Drake"),
        ("Over", "Drake"),
        ("Too Good", "Drake"),
        ("No Friends In The Industry", "Drake"),
        ("NOKIA", "Drake"),
        # J. Cole
        ("Power Trip", "J. Cole"),
        ("Work Out", "J. Cole"),
        ("No Role Modelz", "J. Cole"),
        # Kendrick
        ("m.A.A.d city", "Kendrick Lamar"),
        ("PRIDE.", "Kendrick Lamar"),
        # Kanye
        ("POWER", "Kanye West"),
        ("Mercy", "Kanye West"),
        ("Follow God", "Kanye West"),
        # Vultures
        ("BACK TO ME", "¥$"),
        ("BURN", "¥$"),
        ("SLIDE", "¥$"),
        # JAY-Z
        ("Why I Love You", "JAŸ-Z"),
        # T.I.
        ("Live Your Life", "T.I."),
        ("Go Get It", "T.I."),
        # Wayne
        ("She Will", "Lil Wayne"),
        ("Let It All Work Out", "Lil Wayne"),
        # ScHoolboy Q
        ("Man Of The Year", "ScHoolboy Q"),
        # Logic
        ("Gang Related", "Logic"),
        ("Homicide", "Logic"),
        # Big Sean
        ("Blessings - Extended Version", "Big Sean"),
        # Rae Sremmurd
        ("This Could Be Us", "Rae Sremmurd"),
        ("Black Beatles", "Rae Sremmurd"),
        ("Swang", "Rae Sremmurd"),
        # Post Malone
        ("Congratulations", "Post Malone"),
        # Kid Cudi
        ("Day 'N' Nite (Nightmare)", "Kid Cudi"),
        # Other anthems
        ("Tapout", "Rich Gang"),
        ("Trophies", "Young Money"),
        ("I'm On One", "DJ Khaled"),
        ("No Hands", "Waka Flocka Flame"),
        ("Trap Queen", "Fetty Wap"),
        ("Stay Schemin", "Rick Ross"),
        ("Both", "Gucci Mane"),
        ("F**kin' Problems", "A$AP Rocky"),
        ("Unforgettable", "French Montana"),
        ("Never Recover", "Lil Baby"),
        ("No Complaints", "Metro Boomin"),
        ("Upper Echelon", "Travis Scott"),
        ("Mamacita", "Travis Scott"),
        ("MIA", "Bad Bunny"),
        ("Ice Cream Man", "Tyga"),
        ("Ambition For Cash", "Key Glock"),
        ("Let's Go", "Key Glock"),
        ("The London", "Young Thug"),
        ("Digits", "Young Thug"),
    ],

    "after_hours": [
        # === In-lane tracks from your liked songs (cinematic electronic / atmospheric) ===
        ("Walking On A Dream", "Empire Of The Sun"),
        ("The Thrill", "Wiz Khalifa"),
        ("Lost in the Fire", "Gesaffelstein"),
        ("Dark Beach", "Pastel Ghost"),
        ("Black Out Days", "Phantogram"),
        ("Victory Lap", "Fred again.."),
        ("UCLA", "RL Grime"),
        ("Hollah!", "Disfigure"),
        ("TRIPPIN", "BUNT."),
        ("Formula (From \"Euphoria: Season 1\" Soundtrack)", "Labrinth"),
        ("Headlock - Immi's Radio Mix", "Imogen Heap"),
        ("Come a Little Closer", "Cage The Elephant"),
        ("Doubt", "Twenty One Pilots"),
        ("Out of My League", "Fitz and The Tantrums"),
        ("Crossfire", "Stephen"),
        ("Scared to Be Lonely", "Martin Garrix"),
        ("Wish - Trippie Mix", "Diplo"),
        ("Nevada", "Vicetone"),
        ("Five Hours", "Deorro"),
        ("Faster n Harder", "6arelyhuman"),
        ("Disparate Youth", "Santigold"),
        ("where's my head at _", "Basement Jaxx"),
        ("The Chase", "Emmit Fenn"),
        ("Bad Liar", "Imagine Dragons"),
        ("I Smoked Away My Brain (I'm God x Demons Mashup)", "A$AP Rocky"),
        ("Dies Irae - Just Raw", "Aloboi"),
        ("tell you straight", "jigitz"),
        ("Food for the Soul", "it's murph"),
        ("Hate.", "ThxSoMch"),
        ("Hotel", "Montell Fish"),
        ("Star Shopping", "Lil Peep"),
    ],
}  # end CONFIRMED


SAFE_SIDE: dict[str, list[tuple[str, str]]] = {
    "late_night": [
        # Drake atmospheric deep cuts
        ("Faithful", "Drake"),
        ("Madonna", "Drake"),
        ("Lose You", "Drake"),
        ("Free Smoke", "Drake"),
        ("Virginia Beach", "Drake"),
        ("No Face", "Drake"),
        ("GREECE", "DJ Khaled"),
        # PND
        ("Recognize", "PARTYNEXTDOOR"),
        ("Sex on the Beach", "PARTYNEXTDOOR"),
        # Don Toliver
        ("Euphoria", "Don Toliver"),
        ("Company", "Don Toliver"),
        ("Skywalker", "Don Toliver"),
        ("FWU", "Don Toliver"),
        ("Secondhand", "Don Toliver"),
        ("E85", "Don Toliver"),
        ("Private Landing", "Don Toliver"),
        # Roy Woods
        ("Get You Good", "Roy Woods"),
        # Future HNDRXX-era
        ("Sorry", "Future"),
        ("Pray", "Future"),
        # Bryson
        ("Don't", "Bryson Tiller"),
        ("Sorry Not Sorry", "Bryson Tiller"),
        # Mac
        ("Self Care", "Mac Miller"),
        ("Good News", "Mac Miller"),
        # Brent
        ("Wasting Time", "Brent Faiyaz"),
        ("Tossed & Turned", "Brent Faiyaz"),
        # Belly
        ("Mumble Rap", "Belly"),
        # Majid
        ("Body Talk", "Majid Jordan"),
        # Smino
        ("Anita", "Smino"),
        # Atmospheric deep cuts
        ("Coming Down", "The Weeknd"),
        ("L$D", "A$AP Rocky"),
        ("COFFEE BEAN", "Travis Scott"),
        ("Pink Dolphin Sunset", "Tory Lanez"),
        ("Lavender Sunflower", "Tory Lanez"),
        ("Dreams, Fairytales, Fantasies", "A$AP Ferg"),
    ],

    "throwback_pop": [
        # Katy Perry — Teenage Dream era
        ("Last Friday Night (T.G.I.F.)", "Katy Perry"),
        ("California Gurls", "Katy Perry"),
        ("Teenage Dream", "Katy Perry"),
        ("Firework", "Katy Perry"),
        ("E.T.", "Katy Perry"),
        ("Hot N Cold", "Katy Perry"),
        # Kesha
        ("TiK ToK", "Kesha"),
        ("Your Love Is My Drug", "Kesha"),
        ("Take It Off", "Kesha"),
        ("We R Who We R", "Kesha"),
        ("Blow", "Kesha"),
        # Lady Gaga
        ("Bad Romance", "Lady Gaga"),
        ("Poker Face", "Lady Gaga"),
        ("Just Dance", "Lady Gaga"),
        ("Telephone", "Lady Gaga"),
        ("Born This Way", "Lady Gaga"),
        ("Paparazzi", "Lady Gaga"),
        # Rihanna
        ("Only Girl (In The World)", "Rihanna"),
        ("We Found Love", "Rihanna"),
        ("S&M", "Rihanna"),
        ("Rude Boy", "Rihanna"),
        ("Don't Stop The Music", "Rihanna"),
        ("Diamonds", "Rihanna"),
        # Britney
        ("Till The World Ends", "Britney Spears"),
        ("Hold It Against Me", "Britney Spears"),
        # BEP / LMFAO
        ("I Gotta Feeling", "The Black Eyed Peas"),
        ("The Time (Dirty Bit)", "The Black Eyed Peas"),
        ("Party Rock Anthem", "LMFAO"),
        ("Sexy and I Know It", "LMFAO"),
        # Top 40 male radio
        ("Dynamite", "Taio Cruz"),
        ("Like A G6", "Far East Movement"),
        ("Whatcha Say", "Jason Derulo"),
        ("In My Head", "Jason Derulo"),
        ("Down", "Jay Sean"),
        ("OMG", "Usher"),
        ("DJ Got Us Fallin' In Love", "Usher"),
        ("Airplanes", "B.o.B"),
        ("Billionaire", "Travie McCoy"),
        ("Just the Way You Are", "Bruno Mars"),
        ("Grenade", "Bruno Mars"),
        ("Tonight (I'm Lovin' You)", "Enrique Iglesias"),
        ("Give Me Everything", "Pitbull"),
        # EDM-pop / Calvin Harris-era
        ("When Love Takes Over", "David Guetta"),
        ("Memories", "David Guetta"),
        ("Titanium", "David Guetta"),
        ("Summer", "Calvin Harris"),
        ("Sweet Nothing", "Calvin Harris"),
        ("Feel So Close", "Calvin Harris"),
        ("Lights", "Ellie Goulding"),
        ("Anything Could Happen", "Ellie Goulding"),
        ("Wake Me Up", "Avicii"),
        ("Hey Brother", "Avicii"),
        ("Don't You Worry Child", "Swedish House Mafia"),
        ("Stay The Night", "Zedd"),
        # Avril, Selena, Hot Chelle Rae, Train
        ("What The Hell", "Avril Lavigne"),
        ("Naturally", "Selena Gomez & The Scene"),
        ("Tonight Tonight", "Hot Chelle Rae"),
        ("Hey, Soul Sister", "Train"),
        # Other 2010s radio
        ("Cheap Thrills", "Sia"),
        ("Whistle", "Flo Rida"),
        ("Starships", "Nicki Minaj"),
        ("Super Bass", "Nicki Minaj"),
    ],

    "house_music": [
        # Original v1 picks (curated, unverified)
        ("Move", "Adam Port"),
        ("Mona Lisa", "Adam Port"),
        ("Body", "Stryv"),
        ("Pour Vous", "Rampa"),
        ("Sometimes", "Bicep"),
        # Keinemusik core
        ("Voices In My Head", "&ME"),
        ("Strange Hill", "Keinemusik"),
        ("Way Back", "Keinemusik"),
        ("Beat the System", "Rampa"),
        # Afro-house
        ("Beneath The Heavens", "Caiiro"),
        ("The Akan", "Caiiro"),
        ("Soul of the Drum", "Caiiro"),
        ("Iyeza", "Sun-El Musician"),
        ("Akanamali", "Sun-El Musician"),
        ("We Dance Again", "Black Coffee"),
        ("Drive", "Black Coffee"),
        ("Modjadji", "Themba"),
        ("Spaceship", "Da Capo"),
        ("African Fashion", "Manoo"),
        # Melodic / progressive
        ("Glue", "Bicep"),
        ("Apricots", "Bicep"),
        ("Atlas", "Mind Against"),
        ("Astral", "Tale Of Us"),
        ("Return To Oz", "ARTBAT"),
        ("Love Triangle", "Innellea"),
        ("Silence & Secrets", "WhoMadeWho"),
        ("Cola", "Camelphat"),
        ("Solar Detroit", "Maceo Plex"),
        ("Home", "Solomun"),
        ("After Eight", "Solomun"),
    ],

    "rage": [
        # Carti deep cuts
        ("Stop Breathing", "Playboi Carti"),
        ("Sky", "Playboi Carti"),
        ("Magnolia", "Playboi Carti"),
        ("Long Time", "Playboi Carti"),
        ("R.I.P.", "Playboi Carti"),
        # Yeat deep cuts
        ("Out Tha Way", "Yeat"),
        ("Talk", "Yeat"),
        ("Tëlevision", "Yeat"),
        ("Get Busy", "Yeat"),
        # Ken Carson
        ("Like Jada", "Ken Carson"),
        ("Jennifer's Body", "Ken Carson"),
        # Travis hard cuts
        ("STOP TRYING TO BE GOD", "Travis Scott"),
        ("STARGAZING", "Travis Scott"),
        ("Astrothunder", "Travis Scott"),
        ("BUTTERFLY EFFECT", "Travis Scott"),
        ("Beibs in the Trap", "Travis Scott"),
        # Future hard cuts
        ("Mask Off", "Future"),
        ("Crushed Up", "Future"),
        ("Stick Talk", "Future"),
        # Drake / Vultures
        ("Worst Behavior", "Drake"),
        ("Nonstop", "Drake"),
        ("BURN", "¥$"),  # also in throwback_rap, intentional cross-mood
        # Uzi
        ("XO Tour Llif3", "Lil Uzi Vert"),
        ("POP", "Lil Uzi Vert"),
        # Other rage-adjacent
        ("Bank Account", "21 Savage"),
        ("a lot", "21 Savage"),
    ],

    "throwback_rap": [
        # Drake 2010-2015 anthems
        ("Started From the Bottom", "Drake"),
        ("Headlines", "Drake"),
        ("0 to 100 / The Catch Up", "Drake"),
        ("Hotline Bling", "Drake"),
        ("Pop Style", "Drake"),
        ("One Dance", "Drake"),
        ("Worst Behavior", "Drake"),
        ("Take Care", "Drake"),
        ("Lord Knows", "Drake"),
        # Kendrick
        ("Money Trees", "Kendrick Lamar"),
        ("Backseat Freestyle", "Kendrick Lamar"),
        ("DNA.", "Kendrick Lamar"),
        ("HUMBLE.", "Kendrick Lamar"),
        ("Bitch, Don't Kill My Vibe", "Kendrick Lamar"),
        ("King Kunta", "Kendrick Lamar"),
        # J. Cole
        ("She Knows", "J. Cole"),
        ("A Tale of 2 Citiez", "J. Cole"),
        ("Wet Dreamz", "J. Cole"),
        # Kanye
        ("Black Skinhead", "Kanye West"),
        ("Stronger", "Kanye West"),
        ("Bound 2", "Kanye West"),
        ("Heartless", "Kanye West"),
        ("Niggas in Paris", "JAŸ-Z"),
        # Big Sean
        ("I Don't Fuck With You", "Big Sean"),
        ("Bounce Back", "Big Sean"),
        # Wiz / Post / Wayne
        ("Black and Yellow", "Wiz Khalifa"),
        ("See You Again", "Wiz Khalifa"),
        ("White Iverson", "Post Malone"),
        ("Rockstar", "Post Malone"),
        ("6 Foot 7 Foot", "Lil Wayne"),
        # 2 Chainz / Migos / Future
        ("I'm Different", "2 Chainz"),
        ("Birthday Song", "2 Chainz"),
        ("Versace", "Migos"),
        ("Bad and Boujee", "Migos"),
        ("Move That Dope", "Future"),
        # Tyga / French / Big Sean
        ("Rack City", "Tyga"),
        ("Pop That", "French Montana"),
        # Rocky anthems
        ("Goldie", "A$AP Rocky"),
        ("Wild for the Night", "A$AP Rocky"),
        ("Multiply", "A$AP Rocky"),
    ],

    "after_hours": [
        # Tame Impala
        ("The Less I Know The Better", "Tame Impala"),
        ("Borderline", "Tame Impala"),
        ("Eventually", "Tame Impala"),
        ("Let It Happen", "Tame Impala"),
        # M83
        ("Midnight City", "M83"),
        ("Outro", "M83"),
        ("Wait", "M83"),
        # ODESZA
        ("Say My Name", "ODESZA"),
        ("A Moment Apart", "ODESZA"),
        ("Late Night", "ODESZA"),
        # Bonobo
        ("Cirrus", "Bonobo"),
        ("Kerala", "Bonobo"),
        ("Linked", "Bonobo"),
        # Glass Animals
        ("Heat Waves", "Glass Animals"),
        ("Gooey", "Glass Animals"),
        # The xx
        ("Intro", "The xx"),
        ("Crystallised", "The xx"),
        ("Angels", "The xx"),
        # alt-J / Foals / 2DCC
        ("Breezeblocks", "alt-J"),
        ("My Number", "Foals"),
        ("What You Know", "Two Door Cinema Club"),
        # MGMT / Daft / Justice
        ("Electric Feel", "MGMT"),
        ("Time to Pretend", "MGMT"),
        ("Doin' It Right", "Daft Punk"),
        ("Get Lucky", "Daft Punk"),
        ("D.A.N.C.E.", "Justice"),
        # Misc
        ("Innerbloom", "RÜFÜS DU SOL"),  # full version, complement to library radio edit
        ("Treat You Better", "RÜFÜS DU SOL"),
        ("On My Knees", "RÜFÜS DU SOL"),
    ],
}  # end SAFE_SIDE


# v1 fixed lists for moods that haven't been calibrated through feedback yet.
# (None right now — all 6 lanes are calibrated. Kept for the fallback path.)
MOODS: dict[str, list[tuple[str, str]]] = {}


MOOD_LABELS = {
    "late_night":    "Late Night · OVO atmosphere",
    "throwback_pop": "Throwback · 2010 radio pop",
    "house_music":   "House · afro & Keinemusik",
    "rage":          "Rage · high-energy trap",
    "throwback_rap": "Throwback Rap · 2010s anthems",
    "after_hours":   "After Hours · cinematic electronic",
}


# Discovery pool — fresh in-lane picks NOT in CONFIRMED/SAFE_SIDE.
# Sampler reserves 1 slot per batch. Survive a full play → auto-promotes to SAFE_SIDE.
DISCOVERY_POOL: dict[str, list[tuple[str, str]]] = {
    "late_night": [
        ("Sneakin'", "Drake"),
        ("Days in the East", "Drake"),
        ("Star67", "Drake"),
        ("Houstatlantavegas", "Drake"),
        ("Charged Up", "Drake"),
        ("Trust Issues", "Drake"),
        ("Buried Alive", "Drake"),
        ("Karaoke", "Drake"),
        ("From Florida With Love", "Drake"),
        ("Self Control", "Frank Ocean"),
        ("Pink + White", "Frank Ocean"),
        ("Nights", "Frank Ocean"),
        ("Often", "The Weeknd"),
        ("House Of Balloons / Glass Table Girls", "The Weeknd"),
        ("Twenty Eight", "The Weeknd"),
        ("High For This", "The Weeknd"),
        ("Outta Time", "Bryson Tiller"),
        ("Run Me Dry", "Bryson Tiller"),
        ("Allure", "Brent Faiyaz"),
        ("Show U Off", "Brent Faiyaz"),
        ("Wonderful", "Travis Scott"),
        ("Astrothunder", "Travis Scott"),
        ("After Party", "Don Toliver"),
        ("Lemonade", "Internet Money"),
        ("Crossing Doors", "Don Toliver"),
        ("Way Bigger", "Don Toliver"),
        ("Holy Calamavote", "Don Toliver"),
        ("What You Need", "Don Toliver"),
        ("2009", "Mac Miller"),
        ("Wings", "Mac Miller"),
        ("Long Run", "Smino"),
        ("L.M.F.", "Smino"),
        ("Magic", "Roy Woods"),
        ("Snow White", "Roy Woods"),
        ("Break From Toronto", "PARTYNEXTDOOR"),
    ],

    "throwback_pop": [
        ("Call Me Maybe", "Carly Rae Jepsen"),
        ("Fireflies", "Owl City"),
        ("Forever", "Drake"),
        ("Replay", "Iyaz"),
        ("Right Round", "Flo Rida"),
        ("Break Your Heart", "Taio Cruz"),
        ("Eenie Meenie", "Sean Kingston"),
        ("Cooler Than Me", "Mike Posner"),
        ("Whataya Want from Me", "Adam Lambert"),
        ("Misery", "Maroon 5"),
        ("Moves Like Jagger", "Maroon 5"),
        ("Stronger (What Doesn't Kill You)", "Kelly Clarkson"),
        ("We Are Young", "fun."),
        ("Some Nights", "fun."),
        ("Marry You", "Bruno Mars"),
        ("The Lazy Song", "Bruno Mars"),
        ("Magic", "B.o.B"),
        ("Good Girls Go Bad", "Cobra Starship"),
        ("Don't Trust Me", "3OH!3"),
        ("Starstrukk", "3OH!3"),
        ("Don't Stop Believin'", "Glee Cast"),
        ("Want U Back", "Cher Lloyd"),
        ("Skyscraper", "Demi Lovato"),
        ("Right Now (Na Na Na)", "Akon"),
        ("Live Like We're Dying", "Kris Allen"),
        ("Year 3000", "Jonas Brothers"),
        ("Pumped Up Kicks", "Foster The People"),
        ("Some Nights (Intro)", "fun."),
        ("Rolling in the Deep", "Adele"),
    ],

    "house_music": [
        ("Bumpy Ride", "Vintage Culture"),
        ("Awake", "Chris Avantgarde"),
        ("How Deep Your Love Goes", "Cassian"),
        ("Ghost", "HVOB"),
        ("Sirocco", "Idriss D"),
        ("Big Wheels", "Pablo Nouvelle"),
        ("Last Bloom", "Floating Points"),
        ("Tribal Lemur", "Massano"),
        ("Light, Sweet, Crude", "Kerala Dust"),
        ("Sonini", "Sun-El Musician"),
        ("Ubomi Abumanga", "Sun-El Musician"),
        ("Sea Glass", "Stryv"),
        ("All Eyes", "Adam Port"),
        ("One Last Dance", "&ME"),
        ("Dust", "Mind Against"),
    ],

    "rage": [
        ("New Tank", "Playboi Carti"),
        ("Whole Lotta Red", "Playboi Carti"),
        ("Slay3r", "Playboi Carti"),
        ("Demon Time", "Ken Carson"),
        ("Hella", "Yeat"),
        ("Stfu", "Yeat"),
        ("WTHELLY", "Yeat"),
        ("Goddamn", "Yeat"),
        ("STARGAZING", "Travis Scott"),
        ("90210", "Travis Scott"),
        ("MAFIA", "Travis Scott"),
        ("Drugs You Should Try It", "Travis Scott"),
        ("Sneakin'", "Drake"),
        ("Nonstop", "Drake"),
        ("I'M ON ONE", "Future"),
        ("Jersey", "Future"),
        ("OUT WEST", "JACKBOYS"),
        ("Yo Pi'erre!", "Pi'erre Bourne"),
    ],

    "throwback_rap": [
        ("Real Friends", "Kanye West"),
        ("Ultralight Beam", "Kanye West"),
        ("Runaway", "Kanye West"),
        ("Flashing Lights", "Kanye West"),
        ("Heartless", "Kanye West"),
        ("Forever Ever", "André 3000"),
        ("Ms. Jackson", "OutKast"),
        ("In Da Club", "50 Cent"),
        ("All of the Lights", "Kanye West"),
        ("Otis", "JAŸ-Z"),
        ("Pursuit of Happiness", "Kid Cudi"),
        ("Summertime Sadness", "Lana Del Rey"),
        ("Forever", "Drake"),
        ("Big Rings", "Drake"),
        ("Jumpman", "Drake"),
        ("Father Stretch My Hands Pt. 1", "Kanye West"),
    ],

    "after_hours": [
        ("Can't Do Without You", "Caribou"),
        ("Awake", "Tycho"),
        ("Two Thousand and Seventeen", "Four Tet"),
        ("Music Has the Right to Children", "Boards of Canada"),
        ("Tellem", "Burial"),
        ("Archangel", "Burial"),
        ("Time", "Hans Zimmer"),
        ("Cornfield Chase", "Hans Zimmer"),
        ("Where's My Love", "SYML"),
        ("Holocene", "Bon Iver"),
        ("Skinny Love", "Bon Iver"),
        ("If I'm Lost", "Sub Urban"),
        ("Cradles", "Sub Urban"),
        ("State of Sound", "ODESZA"),
        ("Behind Closed Doors", "Rhye"),
    ],
}
