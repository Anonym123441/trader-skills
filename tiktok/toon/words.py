"""Which picture belongs to which spoken word (pictures: icons.json, Microsoft Fluent Emoji, MIT licence), and numbers."""
from __future__ import annotations

import re

# beginning of a word (small letters) -> picture; the longest match wins. "=word" must fit completely.
PICTURES = {k: v for v, keys in {
    "honey-pot": "honig", "honeybee": "biene imker", "microbe": "bakterie keim bärtierchen mikrob", "octopus": "oktopus krake",
    "anatomical-heart": "herz pumpen pumpt", "drop-of-blood": "blut", "pyramid": "pyramide", "crown": "kleopatra könig kaiser königin",
    "full-moon": "mond=", "astronaut": "mondlandung astronaut raumfahrer", "banana": "banane", "strawberry": "erdbeer", "blueberries": "beere",
    "seedling": "samen wuchs wachsen wächst bambus dünger", "ringed-planet": "venus saturn merkur uranus neptun planet ringe", "sun": "sonne sommer heiß hitze",
    "shark": "hai= haie", "deciduous-tree": "baum bäum wald wälder", "water-wave": "meer ozean welle", "graduation-cap": "universität oxford studier unterricht",
    "pile-of-poo": "kot= kot", "game-die": "würfel", "flamingo": "flamingo", "shrimp": "krebse", "crab": "krebs schere", "feather": "feder",
    "video-game": "nintendo konsole videospiel spiel", "playing-cards": "spielkarte", "crossed-swords": "krieg schlacht", "high-voltage": "blitz strom elektri energie",
    "otter": "otter seeotter", "sleeping-face": "schlaf schläf schlief nickerchen", "brick": "mauer= mauer", "globe-showing-europe-africa": "erde= erdball welt= weltweit erdkern",
    "eye": "auge auge= sehen", "brain": "gehirn", "chess-pawn": "schach", "atom-symbol": "atom", "tomato": "ketchup tomate", "pill": "medizin aspirin medikament tablette",
    "glowing-star": "stern neutronenstern", "spoon": "teelöffel löffel", "bird": "vogel vögel mauersegler kolibri küstenseeschwalbe", "australia": "australien",
    "unicorn": "einhorn", "robot": "roboter", "cup-with-straw": "fanta limo cola", "teddy-bear": "gummibär", "bug": "bug=", "butterfly": "schmetterling", "moth": "motte",
    "dolphin": "delfin", "speaking-head": "ruf sprech sprich wort= heißt", "elephant": "elefant rüssel", "crocodile": "krokodil", "tongue": "zunge", "tooth": "zahn zähne",
    "statue-of-liberty": "freiheitsstatue", "egg": "eier ei= legt", "bread": "brot bäcker", "church": "kölner kirche münster dom=", "baby": "baby geburt", "bone": "knochen skelett",
    "giraffe": "giraffe", "tropical-fish": "goldfisch clownfisch nemo fische fisch=", "peanuts": "erdnuss erdnüsse", "red-apple": "apple apfel schwerkraft", "movie-camera": "youtube video film kino",
    "tangerine": "orange", "deer": "rentier", "whale": "wal= wale blauwal pottwal", "jeans": "jeans hose", "penguin": "pinguin", "eiffel": "eiffelturm", "koala": "koala",
    "snow-capped-mountain": "everest berg", "ant": "ameise", "pot-of-food": "kocht kochen", "ice": "eis= gefrier frier eiskalt antarktis arktis gletscher", "foot": "füße füßen fuß=",
    "mobile-phone": "handy smartphone telefon", "sloth": "faultier", "polar-bear": "eisbär", "blossom": "blume blüte nektar", "jellyfish": "qualle", "star": "seestern", "owl": "eule",
    "blackbird": "krähe", "cat-face": "katze hauskatze", "candy": "süß süßes zucker bonbon", "dog-face": "hund", "nose": "nase rieche geruch", "leopard": "gepard", "lion": "löwe raubtier", "tiger-face": "tiger",
    "lizard": "chamäleon axolotl", "water-pistol": "schießen", "bubbles": "blase", "collision": "knallt platzt explodier bricht explosion krach schlägt zuschlagen", "snail": "schnecke", "oyster": "muschel",
    "rocket": "weltall rakete raumschiff vakuum", "lotion-bottle": "sonnencreme", "hippopotamus": "nilpferd", "mouse": "maus= mäuse nacktmull", "computer-mouse": "computermaus", "cow-face": "kuh kühe",
    "rat": "ratte", "ear": "ohr hören hört", "microscope": "forscher wissenschaft entdeck", "hedgehog": "igel", "bat": "fledermaus fledertier", "chipmunk": "flughörnchen", "hand-with-fingers-splayed": "hand hände finger",
    "spider": "spinne", "spider-web": "netz=", "cyclone": "sturm wirbel umdreh", "footprints": "fußabdruck fußabdrücke spuren schritt", "sunrise-over-mountains": "sonnenaufgang sonnenaufgänge", "satellite": "raumstation satellit iss= sonde voyager",
    "face-screaming-in-fear": "schrei angst gefahr", "sunset": "sonnenuntergang", "volcano": "vulkan yellowstone lava ausbruch", "hot-face": "heißeste", "wind-face": "wind luft= luft atme atmet", "lungs": "lunge lungen",
    "busts-in-silhouette": "mensch leute zwilling", "fork-and-knife-with-plate": "essen= fressen frisst futter nahrung hunger beute", "droplet": "wasser= wasser flüssig tränen", "cold-face": "gänsehaut kalt kälte", "horse": "pferd", "ship": "schiff titanic magellan segel wikinger",
    "straight-ruler": "zentimeter meter= größer klein= groß= länge", "trophy": "weltrekord rekord gewann", "sponge": "waschen wusch sauber putzen", "toilet": "urin klo= toilette", "framed-picture": "mona gemälde maler bild=", "mammoth": "mammut",
    "sports-medal": "olympia medaille goldmedaille silber", "fire": "feuer feuerzeug streichholz brennt verbrenn", "canned-food": "dose", "classical-building": "römisch römer cäsar tempel rom=", "tulip": "tulpe", "house": "haus= häuser", "automobile": "auto autos autofahrt benz",
    "musical-note": "mp3 musik lied", "castle": "schloss burg disney", "cityscape": "stadt städte berlin hamburg bremen", "bridge-at-night": "brücke", "traffic": "ampel", "police-officer": "polizist", "envelope": "sms= nachricht brief mail mails", "hot-beverage": "kaffee",
    "laptop": "computer internet webcam programm", "wood": "holz", "qr": "qr-code", "gear": "maschine motor fabrik erfind erfand", "desert": "wüste sahara", "mushroom": "pilz", "cloud": "wolke", "map": "land= länder nachbarn grenz", "twelve-thirty": "uhr= zeitzone stunde minute",
    "hourglass-done": "jahr jahre= jahren zeit=", "gem-stone": "diamant", "pencil": "bleistift schreib", "jack-o-lantern": "kürbis", "hibiscus": "vanille orchidee", "chocolate-bar": "kakao schokolade", "rainbow": "regenbogen regenbögen", "money-bag": "geld bezahl kosten teuer milliarden gold=",
    "mushroom-red": "mario", "alien-monster": "creeper minecraft", "t-rex": "dinosaurier", "hole": "loch", "beer-mug": "alkohol", "face-with-spiral-eyes": "verrückt dinge", "wing": "flügel fliegen fliegt", "two-moons": "monde", "mosquito": "mücke mücken", "red-circle": "mars=",
    "light-bulb": "licht= lichtgeschwindigkeit leucht idee", "recycling-symbol": "plastik", "flexed-biceps": "muskel stark kraft", "ticket": "fahrkarte", "salt": "salz", "calendar": "tag= tage tagen woche wochen monat", "crescent-moon": "nacht nachts dunkel", "comet": "asteroid komet meteorit", "cloud-with-rain": "regen=", "cloud-with-snow": "schnee winter",
    "artist-palette": "farbe farben bunt", "alien": "alien außerirdisch", "toothbrush": "zahnbürste", "books": "buch= bücher buchdruck", "leafy-green": "blätter blatt pflanze algen", "glass-of-milk": "milch", "worried-face": "stress", "smiling-face-with-smiling-eyes": "freu freundin stimmung laune", "rolling-on-the-floor-laughing": "lach kitzel",
    "fuel-pump": "benzin", "bank": "bank= banken kassen", "delivery-truck": "lieferung", "dna": "erbgut dna=", "footprint": "", "skull": "sterben stirbt tod= tot= gift", "bed": "bett", "airplane": "flugzeug", "shopping-cart": "supermarkt", "diving-mask": "tauch", "man": "papa männchen vater", "woman": "mama weibchen mutter",
    "building-construction": "gebaut gebaute bauen bauwerk", "flag-de": "deutschland deutsch bonn", "sauropod": "urzeit", "person-bouncing-ball": "spring springen", "family": "gruppe",
}.items() for k in keys.split()}
SWAP = {"pyramid": "red-triangle", "australia": "kangaroo", "moth": "bug", "eiffel": "tokyo-tower", "traffic": "vertical-traffic-light", "qr": "black-large-square",
        "map": "world-map", "mushroom-red": "mushroom", "two-moons": "full-moon", "playing-cards": "joker", "woman": "girl", "man": "boy", "person-bouncing-ball": "flexed-biceps",
        "family": "busts-in-silhouette", "flag-de": "pretzel"}
MAIN = {"tiere": "paw-prints", "weltall": "ringed-planet", "geschichte": "scroll", "deutschland": "pretzel", "technik": "gear", "körper": "flexed-biceps",
        "natur": "herb", "wissen": "light-bulb", "gaming": "video-game"}


# Words that only look like one of the above
NOT = ("hundert", "sondern", "wirbels", "wirbelt", "blitzschnell", "milchstr", "tageslicht", "lieblingskuh", "krebs.", "beuteltier", "siehst du", "zeitlich")


def picture(word: str) -> str:
    """Name of the picture for one written word, or ""."""
    if word.lower().startswith(NOT):
        return ""
    w = re.sub(r"[^a-zäöüß0-9-]", "", word.lower())
    if w + "=" in PICTURES:
        hit = PICTURES[w + "="]
    else:
        keys = [k for k in PICTURES if k[-1] != "=" and w.startswith(k)]
        if not keys:
            return ""
        hit = PICTURES[max(keys, key=len)]
    return SWAP.get(hit, hit)


_ONES = {"null": 0, "ein": 1, "eins": 1, "eine": 1, "zwei": 2, "drei": 3, "vier": 4, "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10,
         "elf": 11, "zwölf": 12, "dreizehn": 13, "vierzehn": 14, "fünfzehn": 15, "sechzehn": 16, "siebzehn": 17, "achtzehn": 18, "neunzehn": 19}
_TENS = {"zwanzig": 20, "dreißig": 30, "vierzig": 40, "fünfzig": 50, "sechzig": 60, "siebzig": 70, "achtzig": 80, "neunzig": 90}


def number(word: str) -> int | None:
    """"zweihundertdreiundvierzig" -> 243"""
    w = word.lower()
    if w in _ONES:
        return _ONES[w]
    for name, size in (("tausend", 1000), ("hundert", 100)):
        if name in w:
            a, b = w.split(name, 1)
            x, y = number(a) if a else 1, number(b.removeprefix("und")) if b else 0
            return None if x is None or y is None else x * size + y
    for name, v in _TENS.items():
        if w == name:
            return v
        if w.endswith("und" + name) and 0 < (one := _ONES.get(w[:-len(name) - 3], 0)) < 10:
            return v + one
    return None


_UNITS = ("Jahr", "Million", "Milliard", "Billi", "Prozent", "Grad", "Meter", "Kilometer", "Tag", "Minute", "Sekunde", "Stunde", "Tonne", "Kilo", "Zentimeter", "Monat", "Euro",
          "Liter", "Zähne", "Stacheln", "Muskeln", "Zeitzonen", "Mal", "Millimeter", "Watt", "Brotsorten", "Nachbarn", "Brücken", "Länder")


def figure(word: str, following: str = "") -> str:
    """How a number word is shown: "dreitausend", "Jahre" -> "3.000 Jahre"; years keep no dot; small numbers stay words."""
    n = number(word.strip(".,:!?"))
    if n is None or n < 13 and not (n > 1 and following.startswith(_UNITS)):
        return ""
    if following.startswith(_UNITS):
        return f"{n:,}".replace(",", ".") + " " + following.strip(".,:!?")
    return str(n) if 1000 < n < 2100 else f"{n:,}".replace(",", ".")
