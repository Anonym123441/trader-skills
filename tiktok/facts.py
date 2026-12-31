"""'Wusstest du …?' facts for the story account. Only well-documented facts."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Fact:
    title: str   # short, on screen
    text: str    # spoken, after "Wusstest du, dass …"
    tag: str     # hashtag


FACTS = [
    Fact("Honig verdirbt nie", "Honig praktisch nie schlecht wird? In ägyptischen Gräbern haben Forscher Honig gefunden, der rund dreitausend Jahre alt war und immer noch essbar gewesen wäre. Der Grund: Er enthält kaum Wasser und ist leicht sauer, darin können Bakterien nicht überleben.", "natur"),
    Fact("Drei Herzen, blaues Blut", "Oktopusse drei Herzen haben? Zwei pumpen das Blut durch die Kiemen, das dritte durch den restlichen Körper. Und ihr Blut ist blau, weil es Kupfer statt Eisen transportiert.", "tiere"),
    Fact("Kleopatra und die Mondlandung", "Kleopatra zeitlich näher an der Mondlandung gelebt hat als am Bau der großen Pyramide von Gizeh? Die Pyramide wurde etwa zweitausendfünfhundert Jahre vor Kleopatra gebaut. Von Kleopatra bis zur Mondlandung waren es nur rund zweitausend Jahre.", "geschichte"),
    Fact("Bananen sind Beeren", "Bananen botanisch gesehen Beeren sind, Erdbeeren aber nicht? Bei einer echten Beere entstehen die Samen im Inneren der Frucht. Die kleinen Punkte auf der Erdbeere sind dagegen die eigentlichen Früchte.", "wissen"),
    Fact("Ein Tag länger als ein Jahr", "auf der Venus ein Tag länger dauert als ein Jahr? Die Venus dreht sich extrem langsam: Für eine Umdrehung braucht sie zweihundertdreiundvierzig Erdtage. Einmal um die Sonne schafft sie dagegen schon in zweihundertfünfundzwanzig Tagen.", "weltall"),
    Fact("Haie sind älter als Bäume", "es Haie schon länger gibt als Bäume? Die ersten Haie schwammen vor über vierhundert Millionen Jahren durch die Meere. Die ersten echten Bäume wuchsen erst Millionen Jahre später.", "tiere"),
    Fact("Oxford ist älter als die Azteken", "die Universität Oxford älter ist als das Reich der Azteken? In Oxford wurde schon um das Jahr elfhundert unterrichtet. Die Azteken-Hauptstadt Tenochtitlan wurde erst dreizehnhundertfünfundzwanzig gegründet.", "geschichte"),
    Fact("Würfelförmiger Kot", "Wombats würfelförmigen Kot machen? Die australischen Beuteltiere formen im Darm kleine Würfel. Damit markieren sie ihr Revier, und die Würfel rollen nicht so leicht weg.", "tiere"),
    Fact("Flamingos sind nicht rosa geboren", "Flamingos eigentlich grau auf die Welt kommen? Ihre rosa Farbe bekommen sie erst durch ihr Futter: Algen und kleine Krebse enthalten Farbstoffe, die sich in den Federn einlagern.", "tiere"),
    Fact("Nintendo ist über 130 Jahre alt", "Nintendo schon achtzehnhundertneunundachtzig gegründet wurde? Damals stellte die Firma in Japan Spielkarten her. Erst fast hundert Jahre später wurde sie mit Videospielen weltberühmt.", "gaming"),
    Fact("Der kürzeste Krieg der Welt", "der kürzeste Krieg der Geschichte keine Stunde gedauert hat? Achtzehnhundertsechsundneunzig kämpfte Großbritannien gegen Sansibar. Nach etwa vierzig Minuten war alles vorbei.", "geschichte"),
    Fact("Blitze sind heißer als die Sonne", "ein Blitz etwa fünfmal heißer ist als die Oberfläche der Sonne? Die Luft im Blitzkanal wird für einen Moment rund dreißigtausend Grad heiß. Die Sonnenoberfläche hat nur etwa fünftausendfünfhundert Grad.", "wissen"),
    Fact("Otter halten Händchen", "Seeotter beim Schlafen Händchen halten? So treiben sie im Wasser nicht voneinander weg. Manchmal wickeln sie sich zusätzlich in Seetang ein, wie in eine Decke.", "tiere"),
    Fact("Die Mauer vom Mond aus", "man die Chinesische Mauer vom Mond aus nicht sehen kann? Sie ist zwar sehr lang, aber nur wenige Meter breit. Selbst Astronauten auf der Raumstation können sie mit bloßem Auge kaum erkennen.", "wissen"),
    Fact("Das Auge ist größer als das Gehirn", "beim Strauß ein Auge größer ist als sein Gehirn? Mit einem Durchmesser von rund fünf Zentimetern hat er die größten Augen aller Landtiere.", "tiere"),
    Fact("Mehr Schachpartien als Atome", "es mehr mögliche Schachpartien gibt als Atome im sichtbaren Universum? Schätzungen gehen von einer Eins mit hundertzwanzig Nullen aus. Atome gibt es dagegen nur etwa eine Eins mit achtzig Nullen.", "wissen"),
    Fact("Ketchup als Medizin", "Ketchup früher als Medizin verkauft wurde? In den achtzehnhundertdreißiger Jahren gab es in den USA sogar Tomaten-Pillen gegen Verdauungsprobleme.", "geschichte"),
    Fact("Ein Teelöffel Stern", "ein Teelöffel von einem Neutronenstern rund eine Milliarde Tonnen wiegen würde? In diesen Sternen ist Materie so stark zusammengepresst, dass ein ganzer Stern kaum größer ist als eine Stadt.", "weltall"),
    Fact("Sonnenlicht ist 8 Minuten alt", "das Sonnenlicht, das du gerade siehst, schon über acht Minuten unterwegs war? So lange braucht das Licht von der Sonne bis zur Erde. Würde die Sonne plötzlich verschwinden, würdest du es erst acht Minuten später merken.", "weltall"),
    Fact("Kolibris fliegen rückwärts", "Kolibris als einzige Vögel richtig rückwärts fliegen können? Ihre Flügel schlagen bis zu achtzig Mal pro Sekunde, und sie können sie fast in alle Richtungen drehen.", "tiere"),
    Fact("Australien ist breiter als der Mond", "Australien breiter ist als der Mond? Von Ost nach West misst Australien rund viertausend Kilometer. Der Mond hat nur einen Durchmesser von etwa dreitausendfünfhundert Kilometern.", "weltall"),
    Fact("Saturn würde schwimmen", "der Saturn in einer riesigen Badewanne schwimmen würde? Er besteht fast nur aus Gas und hat eine geringere Dichte als Wasser.", "weltall"),
    Fact("Schottlands Nationaltier", "das Nationaltier von Schottland das Einhorn ist? Es steht dort seit Jahrhunderten für Stärke und Reinheit und ist sogar im königlichen Wappen zu sehen.", "geschichte"),
    Fact("Woher das Wort Roboter kommt", "das Wort Roboter aus dem Tschechischen kommt? Der Schriftsteller Karel Čapek hat es neunzehnhundertzwanzig für ein Theaterstück benutzt. Robota bedeutet Frondienst, also Zwangsarbeit.", "technik"),
    Fact("Fanta kommt aus Deutschland", "Fanta in Deutschland erfunden wurde? Im Zweiten Weltkrieg bekam Coca-Cola in Deutschland keinen Sirup mehr aus den USA. Also mischte man aus dem, was da war, ein neues Getränk.", "geschichte"),
    Fact("Gummibärchen aus Bonn", "die Gummibärchen aus Bonn kommen? Neunzehnhundertzweiundzwanzig erfand Hans Riegel, der Gründer von Haribo, die ersten Tanzbären aus Fruchtgummi.", "deutschland"),
    Fact("Der erste Bug war ein Insekt", "der erste Computer-Bug ein echtes Insekt war? Neunzehnhundertsiebenundvierzig fanden Techniker in einem Großrechner eine Motte, die einen Fehler verursacht hatte. Sie klebten sie ins Logbuch.", "technik"),
    Fact("Delfine haben Namen", "Delfine sich gegenseitig mit Namen rufen? Jeder Delfin hat einen eigenen Pfeifton, an dem ihn die anderen erkennen. Andere Delfine können diesen Ton nachmachen, um ihn zu rufen.", "tiere"),
    Fact("Elefanten können nicht springen", "Elefanten nicht springen können? Sie sind zu schwer, und ihre Beinknochen sind dafür nicht gebaut. Beim Laufen hat ein Elefant immer mindestens einen Fuß auf dem Boden.", "tiere"),
    Fact("Krokodile ohne Zunge raus", "Krokodile ihre Zunge nicht herausstrecken können? Sie ist am Unterkiefer festgewachsen. Dafür haben sie im Rachen eine Klappe, damit beim Tauchen kein Wasser in den Hals läuft.", "tiere"),
    Fact("Würfel ergeben immer 7", "die gegenüberliegenden Seiten eines normalen Würfels zusammen immer sieben ergeben? Eins liegt gegenüber der Sechs, zwei gegenüber der Fünf und drei gegenüber der Vier.", "wissen"),
    Fact("Haie verlieren tausende Zähne", "ein Hai im Leben Tausende Zähne verbraucht? Hinter jeder Zahnreihe wachsen ständig neue nach. Fällt ein Zahn aus, rückt einfach der nächste nach vorne.", "tiere"),
    Fact("Die Freiheitsstatue war braun", "die Freiheitsstatue früher kupferbraun war? Sie ist aus Kupfer und hat erst über viele Jahre durch Wind und Regen ihre grüne Farbe bekommen.", "geschichte"),
    Fact("Ein Säugetier, das Eier legt", "das Schnabeltier ein Säugetier ist, das Eier legt? Die Männchen haben an den Hinterbeinen sogar einen Giftsporn. Als die ersten Präparate nach Europa kamen, hielten Forscher es für eine Fälschung.", "tiere"),
    Fact("Über 3.000 Brotsorten", "es in Deutschland über dreitausend Brotsorten gibt? Das deutsche Brotinstitut führt ein eigenes Brotregister. Die deutsche Brotkultur gehört sogar zum immateriellen Kulturerbe.", "deutschland"),
    Fact("Der Kölner Dom war Weltrekord", "der Kölner Dom einmal das höchste Gebäude der Welt war? Nach über sechshundert Jahren Bauzeit wurde er achtzehnhundertachtzig fertig. Vier Jahre lang hielt er den Rekord.", "deutschland"),
    Fact("Die Mauer ist länger weg", "die Berliner Mauer inzwischen länger weg ist, als sie gestanden hat? Sie stand achtundzwanzig Jahre. Seit Februar zweitausendachtzehn ist sie länger gefallen, als sie existiert hat.", "deutschland"),
    Fact("Dein Gehirn frisst Energie", "dein Gehirn etwa ein Fünftel deiner Energie verbraucht? Dabei macht es nur rund zwei Prozent deines Körpergewichts aus.", "körper"),
    Fact("Babys haben mehr Knochen", "Babys mehr Knochen haben als Erwachsene? Bei der Geburt sind es rund dreihundert. Viele davon wachsen später zusammen, am Ende bleiben zweihundertsechs.", "körper"),
    Fact("Giraffen und Menschen", "eine Giraffe genauso viele Halswirbel hat wie du? Es sind bei beiden sieben. Bei der Giraffe ist nur jeder einzelne bis zu fünfundzwanzig Zentimeter lang.", "tiere"),
    Fact("Goldfische vergessen nicht", "Goldfische kein Drei-Sekunden-Gedächtnis haben? Versuche zeigen, dass sie sich Dinge über Monate merken können, zum Beispiel, wann es Futter gibt.", "tiere"),
    Fact("Erdnüsse sind keine Nüsse", "Erdnüsse gar keine Nüsse sind? Sie gehören zu den Hülsenfrüchten, sind also mit Erbsen und Bohnen verwandt. Sie wachsen unter der Erde.", "wissen"),
    Fact("Das erste Apple-Logo", "das erste Logo von Apple gar kein Apfel war? Es zeigte Isaac Newton, der unter einem Baum sitzt. Erst danach kam der bekannte angebissene Apfel.", "technik"),
    Fact("Das erste YouTube-Video", "das erste YouTube-Video nur neunzehn Sekunden lang ist? Es heißt Me at the zoo und zeigt einen der Gründer vor Elefanten im Zoo. Es wurde zweitausendfünf hochgeladen.", "technik"),
    Fact("Orange kommt von der Frucht", "die Farbe Orange nach der Frucht benannt wurde und nicht umgekehrt? Vorher gab es im Deutschen gar kein eigenes Wort für diese Farbe.", "wissen"),
    Fact("Rentiere ändern die Augenfarbe", "Rentiere im Winter ihre Augenfarbe ändern? Im Sommer schimmern ihre Augen golden, im dunklen Winter blau. So können sie im schwachen Licht besser sehen.", "tiere"),
    Fact("Blauwal-Herz", "das Herz eines Blauwals rund hundertachtzig Kilo wiegen kann? Der Blauwal ist das größte Tier, das je gelebt hat, größer als jeder Dinosaurier.", "tiere"),
    Fact("Ein Jahr auf dem Merkur", "ein Jahr auf dem Merkur nur achtundachtzig Tage dauert? Er ist der Planet, der der Sonne am nächsten ist, und rast deshalb besonders schnell um sie herum.", "weltall"),
    Fact("Jeans aus Franken", "der Erfinder der Jeans aus Franken kam? Levi Strauss wurde in Buttenheim in Bayern geboren und wanderte nach Amerika aus. Dort ließ er die Nieten-Jeans achtzehnhundertdreiundsiebzig patentieren.", "deutschland"),
    Fact("Pinguine tauchen 500 Meter", "Kaiserpinguine über fünfhundert Meter tief tauchen können? Dabei halten sie die Luft bis zu zwanzig Minuten lang an.", "tiere"),
    Fact("Der Eiffelturm wächst im Sommer", "der Eiffelturm im Sommer höher ist als im Winter? Das Eisen dehnt sich bei Hitze aus. An heißen Tagen kann er bis zu fünfzehn Zentimeter wachsen.", "wissen"),
    Fact("Koalas schlafen fast immer", "Koalas bis zu zwanzig Stunden am Tag schlafen? Ihr Futter, Eukalyptus, liefert kaum Energie und ist schwer zu verdauen. Also sparen sie Kraft.", "tiere"),
    Fact("Der Everest wächst", "der Mount Everest jedes Jahr ein paar Millimeter höher wird? Die indische Platte schiebt sich langsam unter Asien und drückt das Gebirge nach oben.", "natur"),
    Fact("Ameisen gibt es Billiarden", "es auf der Erde rund zwanzig Billiarden Ameisen gibt? Das haben Forscher zweitausendzweiundzwanzig geschätzt. Das sind etwa zweieinhalb Millionen Ameisen pro Mensch.", "tiere"),
    Fact("Wasser kann gleichzeitig kochen und frieren", "Wasser gleichzeitig kochen und gefrieren kann? Bei einem ganz bestimmten Druck und einer Temperatur knapp über null Grad gibt es Eis, Wasser und Dampf auf einmal. Das nennt man Tripelpunkt.", "wissen"),
    Fact("Die Erde ist nicht rund", "die Erde gar keine perfekte Kugel ist? Weil sie sich dreht, ist sie am Äquator etwas dicker. Der Durchmesser ist dort rund dreiundvierzig Kilometer größer als von Pol zu Pol.", "weltall"),
    Fact("Schmetterlinge schmecken mit den Füßen", "Schmetterlinge mit ihren Füßen schmecken? An den Beinen haben sie Sinneszellen. Landen sie auf einer Pflanze, wissen sie sofort, ob sie dort ihre Eier ablegen können.", "tiere"),
    Fact("Haie, die 400 Jahre alt werden", "Grönlandhaie wahrscheinlich mehrere hundert Jahre alt werden? Forscher schätzten ein Tier auf rund vierhundert Jahre. Damit sind sie die ältesten bekannten Wirbeltiere.", "tiere"),
    Fact("Das Wort Handy gibt es nur bei uns", "Handy kein englisches Wort für Mobiltelefon ist? In England und den USA sagt man mobile phone oder cell phone. Das Wort Handy in dieser Bedeutung benutzt man fast nur im deutschsprachigen Raum.", "deutschland"),
]
