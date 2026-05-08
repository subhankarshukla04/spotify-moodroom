"""Mood inventory.

CONFIRMED   — validated hits. Sampled with higher weight.
SAFE_SIDE   — curated unverified picks in the same lane. Sampled at lower weight.
MOODS       — v1 fixed lists for moods that haven't been calibrated yet.

Coding uses Monte Carlo sampling: 6 from CONFIRMED + 4 from SAFE_SIDE per click,
shuffled. New 10 each click. Gym/house_music still use the v1 fixed lists.
"""

CONFIRMED: dict[str, list[tuple[str, str]]] = {
    "late_night": [
        # === Validated discoveries (we picked → you loved) ===
        # Round 1
        ("Wasted", "Don Toliver"),
        ("Last Breath", "Future"),
        ("From Time", "Drake"),
        ("Drama", "Roy Woods"),
        ("Right My Wrongs", "Bryson Tiller"),
        # Round 2
        ("Right Now", "PARTYNEXTDOOR"),
        # Round 3
        ("Loyal", "PARTYNEXTDOOR"),
        ("Connect", "Drake"),
        ("Crossfaded", "Don Toliver"),
        ("Signs", "Drake"),
        # Round 4
        ("Trust", "Brent Faiyaz"),
        ("Surf", "Mac Miller"),
        ("What You Want", "Belly"),
        ("Glow", "Drake"),
        ("Comin Out Strong", "Future"),
        # Round 5
        ("Forever", "Majid Jordan"),
        ("Klink", "Smino"),
        ("Tip Toe", "Roddy Ricch"),
        ("Hurt Feelings", "Mac Miller"),
        ("U With Me?", "Drake"),

        # === In-lane tracks from your liked songs (already in your library) ===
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
        ("Knife Talk", "Drake"),
        ("Fair Trade", "Drake"),
        ("IDGAF", "Drake"),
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
        # Don Toliver / Cactus Jack collabs
        ("CHAMPAIN & VACAY", "Travis Scott"),
        ("You", "Travis Scott"),
        ("ATM", "Don Toliver"),
        ("Cardigan", "Don Toliver"),
        ("Mystery Lady", "Masego"),
        # Future melodic side
        ("Solo", "Future"),
        ("Double Fantasy", "Future"),
        ("Low Life", "Future"),
        # The Weeknd atmospheric
        ("Wicked Games", "The Weeknd"),
        ("The Hills", "The Weeknd"),
        ("The Morning", "The Weeknd"),
        # Kanye atmospheric
        ("Violent Crimes", "Kanye West"),
        ("I Wonder", "Kanye West"),
        # A$AP Rocky atmospheric
        ("Sundress", "A$AP Rocky"),
        ("Fashion Killa", "A$AP Rocky"),
        ("Praise The Lord", "A$AP Rocky"),
        # Yeat atmospheric (your reference)
        ("My wrist", "Yeat"),
        # Uzi atmospheric
        ("20 Min", "Lil Uzi Vert"),
        ("The Way Life Goes", "Lil Uzi Vert"),
        # Other atmospheric melodic in your library
        ("Been Away", "Brent Faiyaz"),
        ("Moonlight", "Chase Atlantic"),
        ("EARFQUAKE", "Tyler, The Creator"),
        ("On Your Own", "Lil Tecca"),
        ("Lollipop", "Lil Wayne"),
    ],
    "throwback_pop": [],
    "house_music": [],
}  # end CONFIRMED

# 30 safe-side picks in the OVO atmospheric / hook-driven / vibe-music lane.
# All verified against your library (no overlap), all popularity-aligned.
SAFE_SIDE: dict[str, list[tuple[str, str]]] = {
    "late_night": [
        # Drake atmospheric deep cuts
        ("Faithful", "Drake"),
        ("Madonna", "Drake"),
        ("Lose You", "Drake"),
        ("Free Smoke", "Drake"),
        ("Get It Together", "Drake"),
        # PARTYNEXTDOOR
        ("Recognize", "PARTYNEXTDOOR"),
        ("Sex on the Beach", "PARTYNEXTDOOR"),
        # Don Toliver Heaven or Hell era
        ("Euphoria", "Don Toliver"),
        ("Company", "Don Toliver"),
        ("Skywalker", "Don Toliver"),
        # Roy Woods
        ("Get You Good", "Roy Woods"),
        # Future HNDRXX
        ("Sorry", "Future"),
        ("Pray", "Future"),
        # Bryson Tiller
        ("Don't", "Bryson Tiller"),
        ("Sorry Not Sorry", "Bryson Tiller"),
        # Mac Miller
        ("Self Care", "Mac Miller"),
        ("Good News", "Mac Miller"),
        # Brent Faiyaz
        ("Wasting Time", "Brent Faiyaz"),
        ("Tossed & Turned", "Brent Faiyaz"),
        # Belly
        ("Mumble Rap", "Belly"),
        # Majid Jordan
        ("Body Talk", "Majid Jordan"),
        # Smino
        ("Anita", "Smino"),
        # The Weeknd / A$AP / Kanye / Travis — atmospheric deep cuts not in library
        ("Coming Down", "The Weeknd"),
        ("L$D", "A$AP Rocky"),
        ("COFFEE BEAN", "Travis Scott"),
    ],
    "throwback_pop": [
        # Canadian radio 2009–2012. "Last Friday Night" / "California Gurls" lane:
        # dance-pop, party-pop, female-fronted divas + Top 40 radio bangers.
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
        # Britney
        ("Till The World Ends", "Britney Spears"),
        ("Hold It Against Me", "Britney Spears"),
        # Black Eyed Peas / LMFAO party-pop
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
        # David Guetta era
        ("When Love Takes Over", "David Guetta"),
        ("Memories", "David Guetta"),
        # Avril, Selena, Hot Chelle Rae, Train
        ("What The Hell", "Avril Lavigne"),
        ("Naturally", "Selena Gomez & The Scene"),
        ("Tonight Tonight", "Hot Chelle Rae"),
        ("Hey, Soul Sister", "Train"),
    ],
    "house_music": [],
}

# v1 fixed lists for moods that haven't been calibrated through feedback yet.
MOODS: dict[str, list[tuple[str, str]]] = {
    "house_music": [
        # All NEW (not in liked songs). Pure afro/house lane, vibe-matched to
        # "Say What", "Anchor Point", "Yamore", "Gorah", "Fire Fire", "Innerbloom".
        ("Move", "Adam Port"),                  # Keinemusik 2024, vocal afro-melodic
        ("Voices In My Head", "&ME"),           # Keinemusik signature, afro groove + chant
        ("Beneath The Heavens", "Caiiro"),      # deep afro spiritual house, atmospheric
        ("Iyeza", "Sun-El Musician"),           # Zulu-vocal afro, Yamore / Gorah lane
        ("Pour Vous", "Rampa"),                 # Keinemusik-adjacent deep afro
    ],
}

MOOD_LABELS = {
    "late_night": "Late Night · OVO atmosphere",
    "throwback_pop": "Throwback · 2010 radio pop",
    "house_music": "House · afro & Keinemusik",
}

# Discovery pool — fresh in-lane picks NOT in CONFIRMED/SAFE_SIDE.
# Sampler reserves 1 slot per batch for a discovery. If you don't skip it,
# it auto-promotes to SAFE_SIDE (via state.json overlay).
DISCOVERY_POOL: dict[str, list[tuple[str, str]]] = {
    "late_night": [
        ("Sneakin'", "Drake"),
        ("Days in the East", "Drake"),
        ("0 to 100 / The Catch Up", "Drake"),
        ("Star67", "Drake"),
        ("Houstatlantavegas", "Drake"),
        ("Charged Up", "Drake"),
        ("BUTTERFLY EFFECT", "Travis Scott"),
        ("MAFIA", "Travis Scott"),
        ("OUT WEST", "JACKBOYS"),
        ("Holy Calamavote", "Don Toliver"),
        ("What You Need", "Don Toliver"),
        ("Way Bigger", "Don Toliver"),
        ("Outta Time", "Bryson Tiller"),
        ("Run Me Dry", "Bryson Tiller"),
        ("Self Control", "Frank Ocean"),
        ("Pink + White", "Frank Ocean"),
        ("Nights", "Frank Ocean"),
        ("Often", "The Weeknd"),
        ("House Of Balloons / Glass Table Girls", "The Weeknd"),
        ("Break From Toronto", "PARTYNEXTDOOR"),
        ("Magic", "Roy Woods"),
        ("Show U Off", "Brent Faiyaz"),
        ("Long Run", "Smino"),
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
    ],
    "house_music": [
        ("Voices In My Head", "&ME"),
        ("Strange Hill", "Keinemusik"),
        ("Beat the System", "Rampa"),
        ("Glue", "Bicep"),
        ("Dust", "Mind Against"),
        ("All Eyes", "Adam Port"),
        ("Akanamali", "Sun-El Musician"),
        ("We Dance Again", "Black Coffee"),
        ("Iyeza", "Sun-El Musician"),
        ("Beneath The Heavens", "Caiiro"),
    ],
}
