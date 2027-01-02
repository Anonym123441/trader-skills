"""More haunted house stories (title, hook, part 1, part 2), for the five videos a day since 2027-01-03.

A line is "scene: spoken text", with the ready-made scenes of clips/grusel.
"""
ZWEI = "Teil zwei findest du auf meinem Profil."

MORE = [
    ("Der Spiegel im Flur", "SCHAU NICHT\nHINEIN!", f"""
flur_schweben: In unserem Flur hängt ein alter Spiegel. Ich selbst bin darin nie zu sehen.
erzaehler_1: Das ist normal, ich bin ja ein Gespenst. Aber gestern war da jemand anderes.
maedchen_schreck: Mila stellte sich davor. Ihr Spiegelbild hob die Hand. Mila aber nicht.
flur_schreck: Dann legte das Spiegelbild einen Finger auf den Mund.
erzaehler_2: Es wollte uns warnen. Aber wovor? {ZWEI}""", """
schatten_naeher: Im Spiegel stand hinter uns ein Mann mit Hut. Wir drehten uns um. Da war niemand.
maedchen_mutig: Mila schloss die Augen und fragte ihn: Was willst du von uns?
bibliothek_geheim: Da zeigte das Spiegelbild auf die Bibliothek. Genau auf das rote Buch.
schatten_weg: Mila zog es heraus. Und im selben Moment wurde der Spiegel schwarz.
erzaehler_3: Seitdem zeigt er nur noch die Wand. Würdest du nachts hineinschauen? Folg mir für mehr!"""),
    ("Die Treppe mit einer Stufe zu viel", "ZÄHL DIE\nSTUFEN!", f"""
treppe_treffen: Unsere Treppe hat dreizehn Stufen. Das weiß ich genau, ich schwebe jeden Tag darüber.
treppe_hoch: Mila zählte nach. Hinauf waren es dreizehn. Hinunter waren es vierzehn.
erzaehler_1: Wir zählten noch einmal. Und noch einmal. Immer war es eine Stufe zu viel.
flur_schreck: Dann knarrte die vierzehnte Stufe. Dabei stand niemand darauf.
erzaehler_2: Jemand ging mit uns die Treppe hinunter. {ZWEI}""", """
maedchen_schreck: Mila blieb stehen. Das Knarren blieb auch stehen.
treppe_hoch: Sie ging zwei Stufen hinauf. Und hinter ihr knarrte es zweimal.
schatten_naeher: An der Wand sahen wir ihn. Den Schatten mit dem Hut, eine Stufe unter uns.
schatten_weg: Nach dir, flüsterte Mila höflich. Da verbeugte er sich und war verschwunden.
erzaehler_3: Jetzt hat die Treppe wieder dreizehn Stufen. Zählst du deine heute nach? Folg mir für mehr!"""),
    ("Der Gast um Mitternacht", "WER HAT IHN\nEINGELADEN?", f"""
tuer_auf: Um Mitternacht ging unsere Haustür auf. Draußen war Nebel. Sonst nichts.
flur_schweben: Ich suchte den ganzen Flur ab. Aber es war niemand hereingekommen.
treppe_treffen: Warum stehen dann drei Tassen auf dem Tisch? fragte Mila. Wir sind nur zu zweit.
flur_schreck: Ich hatte nur zwei hingestellt. Das schwöre ich bei meiner Lampe.
erzaehler_2: Und die dritte Tasse war noch warm. {ZWEI}""", """
luke_horchen: Über uns hörten wir ein Lachen. Ganz leise, ganz freundlich.
luke_auf: Mila nahm die dritte Tasse und stieg damit hinauf. Ich kam zitternd hinterher.
dachboden_suchen: Oben war niemand. Aber auf der Truhe lag ein Zettel.
dachboden_truhe: Darauf stand: Danke für den Tee. Nächstes Jahr komme ich wieder.
erzaehler_3: Würdest du ihm wieder eine Tasse hinstellen? Ja oder nein? Folg mir für mehr!"""),
    ("Die Uhr ohne Zeiger", "SIE TICKT\nIMMER NOCH!", f"""
erzaehler_1: In diesem Haus gibt es eine Uhr ohne Zeiger. Und trotzdem tickt sie.
flur_schweben: Ich habe sie hundert Jahre lang gesucht. Man hört sie in jedem Zimmer gleich laut.
treppe_treffen: Mila hielt sich die Ohren zu. Und hörte das Ticken trotzdem.
maedchen_schreck: Dann wurde es schneller. Und plötzlich blieb es stehen.
erzaehler_2: In dieser Stille hörten wir jemanden atmen. {ZWEI}""", """
luke_horchen: Das Atmen kam vom Dachboden. Und dann begann das Ticken wieder.
luke_auf: Mila öffnete die Luke. Mit jeder Sprosse wurde es lauter.
dachboden_truhe: In der Truhe lag die Uhr. Sie hatte jetzt Zeiger. Sie standen auf kurz nach drei.
maedchen_mutig: Mila sah auf ihre eigene Uhr. Es war genau kurz nach drei.
erzaehler_3: Seitdem geht sie auf die Sekunde richtig. Wer hat sie repariert? Schreib es mir und folg mir für mehr!"""),
    ("Das Kind auf dem Bild", "ES HAT\nGEBLINZELT!", f"""
flur_schweben: In unserem Flur hängt das Bild eines Kindes. Niemand weiß, wer es gemalt hat.
maedchen_schreck: Mila leuchtete es an. Und das Kind auf dem Bild hat geblinzelt.
erzaehler_1: Ich habe gesagt, das war nur das Licht. Ehrlich gesagt war ich mir nicht sicher.
flur_schreck: Denn am nächsten Abend war der Rahmen leer.
erzaehler_2: Und oben hörten wir jemanden spielen. {ZWEI}""", """
treppe_hoch: Wir schlichen die Treppe hinauf. Oben kicherte jemand.
dachboden_suchen: Auf dem Dachboden waren kleine Fußspuren im Staub. Sie endeten vor der Truhe.
dachboden_truhe: In der Truhe lag nur ein Pinsel. Die Farbe daran war noch nass.
flur_schweben: Als wir zurückkamen, war das Kind wieder im Bild. Und neben ihm standen wir beide.
erzaehler_3: Hängst du Bilder in deinen Flur? Dann schau heute genau hin. Folg mir für mehr!"""),
    ("Der Schlüssel, der singt", "HÖRST DU\nIHN AUCH?", f"""
erzaehler_1: Vor vielen Jahren habe ich einen Schlüssel versteckt. Leider weiß ich nicht mehr, wo.
luke_horchen: Aber seit gestern hören wir ihn. Er singt. Ganz leise, jede Nacht.
treppe_treffen: Was sperrt er auf? fragte Mila. Ich wollte es ihr lieber nicht sagen.
maedchen_mutig: Dann suche ich ihn eben allein, sagte Mila und lief los.
erzaehler_2: Sie hätte nicht allein gehen sollen. {ZWEI}""", """
bibliothek_geheim: Das Lied führte Mila in die Bibliothek. Hinter dem roten Buch ging das Regal auf.
schatten_naeher: Im Gang dahinter wartete der Mann mit dem Hut. Und er summte mit.
maedchen_schreck: Der Schlüssel hing an einem Band um seinen Hals. Er hielt ihn ihr hin.
schatten_weg: Mila nahm ihn. Das Lied verstummte. Und der Mann war frei.
erzaehler_3: Der Schlüssel passte zu gar keiner Tür. Wozu war er dann da? Schreib es mir und folg mir für mehr!"""),
    ("Das Haus atmet", "LEG DEIN OHR\nAN DIE WAND!", f"""
haus_licht: Alte Häuser knarren, sagt man. Unseres knarrt nicht. Es atmet.
luke_horchen: Ein. Aus. Ein. Aus. Man hört es am besten unter der Luke.
treppe_treffen: Mila fragte: Schläft es gerade? Ich nickte. Und wir flüsterten ab da nur noch.
flur_schreck: Denn vor hundert Jahren ist es einmal aufgewacht.
erzaehler_2: Und heute Nacht hörte das Atmen plötzlich auf. {ZWEI}""", """
tuer_auf: Alle Türen gingen gleichzeitig auf. Das Haus war wach.
flur_schreck: Der Boden zitterte. Die Lampen flackerten. Ich versteckte mich hinter mir selbst.
maedchen_mutig: Nur Mila blieb ruhig. Sie legte die Hand an die Wand und summte ein Schlaflied.
haus_licht: Langsam ging oben das Licht aus. Ein. Aus. Ein. Aus. Es schlief wieder.
erzaehler_3: Leg heute Nacht dein Ohr an die Wand. Was hörst du? Schreib es mir und folg mir für mehr!"""),
    ("Der dreizehnte Gast", "ER STEHT AUF\nKEINER LISTE!", f"""
haus_licht: Vor hundert Jahren gab es hier ein großes Fest. Zwölf Gäste waren eingeladen.
erzaehler_1: Ich habe sie alle gezählt. Und jedes Mal kam ich auf dreizehn.
schatten_naeher: Der dreizehnte trug einen Hut. Niemand kannte ihn. Und niemand sah sein Gesicht.
schatten_weg: Um Mitternacht gingen alle Kerzen aus. Danach waren es wieder zwölf.
erzaehler_2: Aber einer der zwölf war nicht mehr derselbe. {ZWEI}""", """
bibliothek_geheim: Mila fand die Gästeliste in einem alten roten Buch.
maedchen_schreck: Zwölf Namen standen darauf. Der letzte war mit frischer Tinte geschrieben.
treppe_treffen: Sie las ihn mir vor. Und mir wurde kalt. Dabei ist mir immer kalt.
flur_schreck: Es war mein Name. Ich war gar nicht der Gastgeber. Ich war der Gast.
erzaehler_3: Und wem gehört dann dieses Haus? Schreib mir deine Idee und folg mir für mehr!"""),
    ("Die Kerze, die nie ausgeht", "PUSTE SIE\nNICHT AUS!", f"""
flur_schweben: In unserem Flur brennt eine Kerze. Seit hundert Jahren. Und sie wird nicht kleiner.
treppe_treffen: Darf ich sie auspusten? fragte Mila. Ich rief sofort: Nein!
erzaehler_1: Denn neben der Kerze hängt ein Schild. Darauf steht: Er sieht nur im Dunkeln.
tuer_auf: In dieser Nacht ging die Haustür auf. Und ein kalter Wind kam herein.
erzaehler_2: Die Flamme wurde kleiner. Und kleiner. {ZWEI}""", """
schatten_weg: Dann war sie aus. Zum ersten Mal seit hundert Jahren war es ganz dunkel.
schatten_naeher: Und da stand er. Der Mann mit dem Hut. Er konnte uns jetzt sehen.
maedchen_mutig: Mila schaltete ihre Taschenlampe ein und hielt sie ihm hin. Für dich, sagte sie.
flur_schweben: Er nahm das Licht, nickte und ging. Und die Kerze brannte von selbst wieder.
erzaehler_3: Er hatte nur Angst im Dunkeln. So wie ich. Und du? Ja oder nein? Folg mir für mehr!"""),
    ("Post für niemanden", "WER SCHREIBT\nIHM?", f"""
tuer_auf: Jeden Abend liegt ein Brief vor unserer Tür. Ohne Absender. Ohne Briefmarke.
erzaehler_1: Ich habe sie nie geöffnet. Denn auf jedem steht: Nicht für das Gespenst.
treppe_treffen: Aber ich bin kein Gespenst, sagte Mila. Und riss den ersten auf.
maedchen_schreck: Darin stand nur ein Wort. Lauf.
erzaehler_2: Im zweiten Brief stand, warum. {ZWEI}""", """
dachboden_suchen: Im zweiten stand: Was auf dem Dachboden steht, ist keine Truhe.
luke_auf: Natürlich stieg Mila sofort hinauf. So ist sie eben.
dachboden_truhe: Der Deckel öffnete sich. Darin lagen Hunderte Briefe. Alle in ihrer eigenen Handschrift.
flur_schreck: Der älteste war hundert Jahre alt. Mila ist aber erst zehn.
erzaehler_3: Wie ist das möglich? Schreib mir deine Erklärung und folg mir für mehr!"""),
    ("Nachts im Regal", "DIE BÜCHER\nFLÜSTERN!", f"""
erzaehler_1: Unsere Bücher reden im Schlaf. Jedes erzählt leise seine eigene Geschichte.
bibliothek_geheim: Mila hielt ihr Ohr an ein rotes Buch. Und wurde ganz blass.
maedchen_schreck: Es erzählt von mir, flüsterte sie. Es weiß, was ich gleich mache.
treppe_treffen: Dann mach doch einfach etwas anderes, sagte ich. Das Buch lachte.
erzaehler_2: Denn genau dieser Satz stand schon darin. {ZWEI}""", """
bibliothek_geheim: Mila blätterte zur letzten Seite. Dort stand: Und dann ging das Licht aus.
schatten_weg: Im selben Moment gingen alle Kerzen aus.
maedchen_mutig: Da nahm Mila einen Stift und schrieb im Dunkeln selbst weiter.
haus_licht: Sie schrieb: Und dann ging das Licht wieder an. Und genau das passierte.
erzaehler_3: Was würdest du in das Buch schreiben? Sag es mir und folg mir für mehr!"""),
    ("Der falsche Freund", "DAS BIN ICH\nNICHT!", f"""
treppe_treffen: Mila traf mich auf der Treppe. Ich winkte ihr zu und sagte kein Wort.
flur_schweben: Das Problem ist nur: Ich war gar nicht auf der Treppe. Ich war im Flur.
maedchen_schreck: Wer war das dann? fragte Mila. Er sah genauso aus wie du.
flur_schreck: Genau in dem Moment hörten wir ihn oben lachen. Mit meiner Stimme.
erzaehler_2: Jetzt gab es mich zweimal. {ZWEI}""", """
luke_auf: Wir folgten dem Lachen auf den Dachboden. Erst Mila, dann ich.
dachboden_suchen: Oder war es der andere, der hinter ihr kam? Mila war sich nicht mehr sicher.
maedchen_mutig: Also stellte sie eine Frage, die nur der Echte beantworten kann.
schatten_weg: Was ist deine größte Angst? Einer sagte: Nichts. Und löste sich in Rauch auf.
erzaehler_3: Ich habe nämlich vor allem Angst. Was hättest du gefragt? Schreib es mir und folg mir für mehr!"""),
    ("Die Stimme im Dachboden", "SIE KENNT\nDEINEN NAMEN!", f"""
luke_horchen: Mila, rief es von oben. Ganz freundlich. Mila, komm doch mal.
treppe_treffen: Warst du das? fragte sie mich. Aber ich stand direkt neben ihr.
erzaehler_1: Ich kenne diese Stimme. Sie ruft alle hundert Jahre jemanden.
flur_schreck: Und wer hinaufgeht, kommt als jemand anderes zurück.
erzaehler_2: Mila stand schon auf der Leiter. {ZWEI}""", """
luke_auf: Ich kletterte hinterher, obwohl ich zitterte. Man lässt Freunde nicht allein.
dachboden_suchen: Oben war es still. Dann rief die Stimme wieder. Diesmal meinen Namen.
dachboden_truhe: Sie kam aus der Truhe. Darin saß eine alte Puppe mit offenem Mund.
maedchen_mutig: Du bist nur einsam, sagte Mila und setzte sie auf ihren Arm.
erzaehler_3: Seitdem ruft sie nicht mehr. Wärst du hinaufgegangen? Ja oder nein? Folg mir für mehr!"""),
    ("Nebel vor der Tür", "GEH NICHT\nHINAUS!", f"""
haus_licht: Einmal im Jahr kommt der Nebel. Dann sollte niemand unser Haus verlassen.
tuer_auf: Mila wollte trotzdem nach Hause. Sie öffnete die Tür und ging drei Schritte.
maedchen_schreck: Dann drehte sie sich um. Und das Haus war nicht mehr da.
erzaehler_1: Ich stand am Fenster und rief nach ihr. Sie konnte mich nicht hören.
erzaehler_2: Aber jemand anderes im Nebel hörte mich. {ZWEI}""", """
schatten_naeher: Ein Schatten mit Hut kam auf Mila zu. Er hob langsam die Hand.
maedchen_mutig: Mila hatte Angst. Aber sie blieb stehen. Und er zeigte nur in eine Richtung.
tuer_auf: Sie lief los. Und da war sie wieder, unsere Tür. Weit offen.
treppe_treffen: Er hat mir den Weg gezeigt, rief sie. Ich hatte ihn immer für böse gehalten.
erzaehler_3: Hast du dich auch schon einmal in jemandem getäuscht? Schreib es mir und folg mir für mehr!"""),
    ("Der Keller ohne Treppe", "WIE KOMMT\nMAN HINEIN?", f"""
erzaehler_1: Unser Haus hat einen Keller. Aber keine Treppe, die hinunterführt.
flur_schweben: Man hört ihn nur. Unter dem Flur läuft nachts jemand hin und her.
luke_horchen: Mila lauschte. Das kommt nicht von unten, sagte sie. Das kommt von oben.
flur_schreck: Da verstand ich es. Unser Haus steht auf dem Kopf.
erzaehler_2: Der Keller war die ganze Zeit über uns. {ZWEI}""", """
luke_auf: Mila stieg durch die Luke. Und hinter ihr wurde oben plötzlich unten.
dachboden_suchen: Die Schritte waren jetzt ganz nah. Jemand suchte auch nach uns.
schatten_naeher: Dann standen wir uns gegenüber. Er hatte genauso viel Angst wie wir.
treppe_treffen: Wohnst du hier unten? fragte Mila. Er schüttelte den Kopf. Nein, ihr wohnt hier unten.
erzaehler_3: Wer steht denn nun auf dem Kopf? Schreib es mir und folg mir für mehr!"""),
    ("Das letzte Foto", "ZÄHL DIE\nPERSONEN!", f"""
dachboden_truhe: In der Truhe fand Mila ein Foto von unserem Haus. Davor standen vier Leute.
maedchen_schreck: Als sie wieder hinsah, waren es nur noch drei.
erzaehler_1: Ich kenne dieses Foto. Jede Nacht verschwindet einer davon.
tuer_auf: Und jede Nacht geht danach unten die Haustür auf.
erzaehler_2: Sie gehen nicht weg. Sie kommen nach Hause. {ZWEI}""", """
haus_licht: In der letzten Nacht war das Foto leer. Und im ganzen Haus brannte Licht.
treppe_hoch: Wir hörten Lachen und Musik. Also gingen wir hinauf.
bibliothek_geheim: Hinter dem Regal saßen sie alle zusammen. Vier Leute an einem gedeckten Tisch.
flur_schreck: Und ein Stuhl war noch frei. Darauf stand mein Name.
erzaehler_3: Nach hundert Jahren hatte ich meine Familie wieder. Hat dir das gefallen? Folg mir für mehr!"""),
    ("Der Wunsch um drei Uhr", "WÜNSCH DIR\nNICHTS!", f"""
erzaehler_1: Um drei Uhr nachts erfüllt dieses Haus einen Wunsch. Aber nie so, wie man denkt.
treppe_treffen: Ich wünsche mir, dass es hier nicht mehr gruselig ist, sagte Mila. Punkt drei.
haus_licht: Sofort gingen alle Lichter an. Kein Nebel. Kein Knarren. Keine Schatten.
maedchen_schreck: Endlich, sagte Mila. Dann drehte sie sich zu mir um. Und ich war weg.
erzaehler_2: Denn ich gehöre auch zum Grusel. {ZWEI}""", """
flur_schweben: Ich war noch da. Aber sie konnte mich nicht mehr sehen und nicht mehr hören.
maedchen_mutig: Mila setzte sich auf den Boden und wartete. Eine ganze Nacht und einen ganzen Tag.
schatten_weg: Um drei Uhr flüsterte sie: Ich will den Grusel zurück. Und alle Kerzen gingen aus.
treppe_treffen: Da stand ich wieder vor ihr. Und sie umarmte mich. Es fühlte sich kalt an, sagte sie.
erzaehler_3: Was würdest du dir um drei Uhr wünschen? Überleg gut! Folg mir für mehr!"""),
    ("Die Spur aus Wasser", "SIE IST\nNOCH NASS!", f"""
tuer_auf: Es hatte seit Wochen nicht geregnet. Trotzdem waren nasse Fußspuren im Flur.
flur_schreck: Sie kamen von draußen. Und es gab keine, die wieder hinausführten.
treppe_hoch: Mila und ich folgten ihnen die Treppe hinauf. Mit jeder Stufe wurden sie kleiner.
luke_horchen: Vor der Luke hörten sie auf. Darüber tropfte es. Tropf. Tropf.
erzaehler_2: Dann sagte jemand: Ihr habt aber lange gebraucht. {ZWEI}""", """
luke_auf: Mila öffnete die Luke. Es roch nach Meer, mitten im Wald.
dachboden_truhe: In der Truhe schwappte Wasser. Und darin schwamm ein kleines Boot aus Papier.
maedchen_schreck: Mila kannte es. Sie hatte es vor Jahren in einen Bach gesetzt.
dachboden_suchen: Jemand hatte es gefunden und den ganzen Weg zurückgebracht. Nur für sie.
erzaehler_3: Wer das war, wissen wir bis heute nicht. Was glaubst du? Schreib es mir und folg mir für mehr!"""),
    ("Das Spiel mit dem Schatten", "MACH IHM\nALLES NACH!", f"""
schatten_naeher: Der Schatten mit dem Hut wollte spielen. Er hob den Arm. Und wartete.
treppe_treffen: Wir sollen ihn nachmachen, flüsterte Mila. Also hoben wir auch den Arm.
erzaehler_1: Zuerst war es lustig. Er hüpfte, wir hüpften. Er drehte sich, wir drehten uns.
maedchen_schreck: Dann nahm er seinen Hut ab. Aber Mila trug gar keinen.
erzaehler_2: Wer einen Fehler macht, verliert. Und er hatte noch nie verloren. {ZWEI}""", """
flur_schreck: Ich wollte ihr meine Lampe als Hut geben. Aber ich war zu langsam.
maedchen_mutig: Da schloss Mila die Augen. Sie tat so, als hätte sie einen Hut, und nahm ihn ab.
schatten_naeher: Der Schatten stand ganz still. Dann fing er langsam an zu klatschen.
schatten_weg: Er verbeugte sich vor ihr. Zum ersten Mal hatte er verloren. Und er war froh darüber.
erzaehler_3: Hättest du die Idee auch gehabt? Ja oder nein? Folg mir für mehr!"""),
    ("Wer wohnt im Turm?", "DAS FENSTER\nIST ZUGEMAUERT!", f"""
haus_licht: Unser Turm ist seit hundert Jahren zugemauert. Trotzdem winkt dort nachts jemand.
treppe_treffen: Mila winkte zurück. Das hätte sie lieber nicht tun sollen.
flur_schreck: Denn jetzt wusste er, dass wir ihn sehen können.
bibliothek_geheim: In der Nacht ging hinter dem Bücherregal ein Gang auf. Ganz von allein.
erzaehler_2: Er führte direkt in den Turm. {ZWEI}""", """
treppe_hoch: Wir stiegen hinauf. Immer im Kreis. Viel höher, als der Turm überhaupt ist.
luke_auf: Am Ende war eine Luke. Mila klopfte. Und von innen klopfte es zurück.
dachboden_suchen: Dahinter war ein Zimmer. Auf dem Boden lagen hundert gemalte Bilder.
maedchen_schreck: Auf jedem waren wir zu sehen. Er hatte uns all die Jahre zugeschaut. Aus Einsamkeit.
erzaehler_3: Seitdem winken wir ihm jeden Abend. Würdest du auch winken? Folg mir für mehr!"""),
]


def bis(n: int) -> str:
    """How a part ends that is followed by part n."""
    return f"Teil {('zwei', 'drei', 'vier', 'fünf')[n - 2]} findest du auf meinem Profil."


THREE = [
    ("Das verbotene Lied", "SUMM ES\nNICHT MIT!", f"""
luke_horchen: Jede Nacht spielt jemand in unserem Haus Klavier. Wir haben aber gar kein Klavier.
treppe_treffen: Das Lied ist schön, sagte Mila und summte leise mit.
erzaehler_1: Ich wurde noch blasser als sonst. Denn wer mitsummt, wird eingeladen.
tuer_auf: Und da ging schon die Tür auf. Ganz langsam.
erzaehler_2: Auf dem Boden lag eine Einladung. Für Mila. {bis(2)}""", f"""
maedchen_schreck: Auf der Karte stand: Heute Nacht, im Musikzimmer. Komm allein.
flur_schweben: Aber hier gibt es kein Musikzimmer. Ich wohne seit hundert Jahren hier.
bibliothek_geheim: Da sprang hinter den Büchern das Regal auf. Und die Musik wurde lauter.
maedchen_mutig: Mila ging hinein. Ich durfte nicht mit. Mein Name stand ja nicht darauf.
erzaehler_2: Dann hörte das Klavier plötzlich auf. {bis(3)}""", """
schatten_naeher: Am Klavier saß der Mann mit dem Hut. Er zeigte auf den freien Platz neben sich.
maedchen_schreck: Auf den Noten fehlte das Ende. Er hatte es vor hundert Jahren vergessen.
maedchen_mutig: Mila schloss die Augen und summte einfach weiter. So, wie es ihr gefiel.
schatten_weg: Er spielte mit. Beim letzten Ton lächelte er. Und war verschwunden.
erzaehler_3: Jetzt ist es nachts still. Ein bisschen fehlt mir das Lied. Dir auch? Folg mir für mehr!"""),
    ("Die Puppe am Fenster", "SIE DREHT\nDEN KOPF!", f"""
haus_licht: Oben am Fenster sitzt eine Puppe. Jeden Abend schaut sie auf die Straße.
tuer_auf: Als Mila heute kam, schaute die Puppe nicht auf die Straße. Sondern zu ihr.
treppe_treffen: Hast du sie umgedreht? fragte sie mich. Ich gehe da nie hinein, sagte ich.
flur_schreck: Denn die Tür zu diesem Zimmer ist seit achtzig Jahren abgeschlossen.
erzaehler_2: Und der Schlüssel steckt innen. {bis(2)}""", f"""
treppe_hoch: Wir schlichen nach oben und blieben vor der Tür stehen.
luke_horchen: Drinnen sprach jemand. Ganz leise. Mit zwei verschiedenen Stimmen.
maedchen_schreck: Die eine Stimme sagte: Sie steht jetzt vor der Tür.
flur_schreck: Die andere sagte: Dann mach ihr doch auf.
erzaehler_2: Und der Schlüssel drehte sich. {bis(3)}""", """
dachboden_suchen: Das Zimmer war leer. Nur die Puppe saß da und sah uns an.
maedchen_mutig: Mila hob sie vorsichtig hoch. Unter ihr lag ein Zettel.
dachboden_truhe: Darauf stand: Bitte bringt mich zu den anderen. Die Truhe auf dem Dachboden war voller Spielzeug.
haus_licht: Mila legte sie dazu. Und in dieser Nacht blieb das Fenster zum ersten Mal dunkel.
erzaehler_3: Sie wollte nur nicht mehr allein sein. Hättest du die Tür aufgemacht? Folg mir für mehr!"""),
    ("Der Mann, der rückwärts geht", "ER KOMMT\nNÄHER!", f"""
schatten_naeher: In unserem Haus geht jemand rückwärts. Man sieht immer nur seinen Rücken.
erzaehler_1: Mit jedem Jahr kommt er einen Schritt näher. Heute stand er schon im Flur.
maedchen_schreck: Warum zeigt er nie sein Gesicht? flüsterte Mila.
flur_schreck: Ich glaube, er weiß gar nicht, dass wir hinter ihm stehen.
erzaehler_2: Da blieb er stehen. Und hob langsam den Kopf. {bis(2)}""", f"""
flur_schreck: Nicht umdrehen, bat ich leise. Bitte nicht umdrehen.
schatten_naeher: Er drehte sich nicht um. Er sagte nur einen Satz.
treppe_treffen: Könnt ihr sehen, was vor mir ist? Ich traue mich nämlich nicht.
maedchen_mutig: Mila ging an ihm vorbei. Ganz langsam. Und schaute nach vorn.
erzaehler_2: Vor ihm war eine Tür, die ich noch nie gesehen hatte. {bis(3)}""", """
tuer_auf: Mila machte sie auf. Dahinter war ein Garten im Mondlicht.
maedchen_mutig: Da ist nichts Schlimmes, sagte sie. Nur ein Garten. Du kannst dich umdrehen.
schatten_weg: Er machte einen Schritt nach vorn. Den ersten seit hundert Jahren. Und war frei.
treppe_treffen: Manchmal muss jemand anderes zuerst nachsehen, sagte Mila.
erzaehler_3: Wer schaut für dich nach, wenn du Angst hast? Schreib es mir und folg mir für mehr!"""),
    ("Achtung, frisch gestrichen", "WESSEN HAND\nIST DAS?", f"""
flur_schweben: An unserer Wand war heute ein Handabdruck. Aus frischer roter Farbe.
treppe_treffen: Mila hielt ihre Hand daran. Sie passte genau. Aber ihre Hände waren sauber.
erzaehler_1: Meine war es auch nicht. Ich gehe durch Wände, ich fasse sie nicht an.
treppe_hoch: Dann sahen wir den nächsten Abdruck. Und noch einen. Sie führten nach oben.
erzaehler_2: Der letzte war an der Decke. {bis(2)}""", f"""
luke_horchen: Direkt daneben war die Luke. Und dahinter pfiff jemand.
luke_auf: Mila stieß sie auf. Überall standen Farbeimer. Alle waren hundert Jahre alt.
maedchen_schreck: Aber die Farbe war noch flüssig. Und auf dem Boden stand ihr Name.
dachboden_suchen: Darunter war ein Pfeil. Er zeigte auf die Truhe.
erzaehler_2: Aus der Truhe tropfte es rot. {bis(3)}""", """
dachboden_truhe: Mila machte sie auf. Darin lag ein Pinsel. Und eine Karte von unserem Haus.
maedchen_mutig: Jemand will, dass wir es wieder schön machen, sagte sie und nahm den Pinsel.
treppe_hoch: Die ganze Nacht haben wir gestrichen. Stufe für Stufe. Zimmer für Zimmer.
haus_licht: Am Morgen war das Haus so schön wie vor hundert Jahren. Und jemand klatschte.
erzaehler_3: Welche Farbe würdest du nehmen? Schreib es mir und folg mir für mehr!"""),
    ("Der Zettel im Buch", "LIES IHN\nNICHT LAUT!", f"""
bibliothek_geheim: In einem roten Buch fand Mila einen Zettel mit sieben Wörtern.
treppe_treffen: Was heißt das? fragte sie und las sie mir vor. Laut. Alle sieben.
erzaehler_1: Ich konnte sie nicht mehr aufhalten. Diese Wörter wecken etwas auf.
schatten_weg: Eine Kerze nach der anderen ging aus. Genau sieben Stück.
erzaehler_2: Und im Dunkeln sagte jemand: Endlich. {bis(2)}""", f"""
flur_schreck: Ich kannte diese Stimme. Es war meine eigene. Von früher.
maedchen_schreck: Wer bist du? rief Mila. Die Stimme sagte: Ich bin das, was er vergessen hat.
luke_horchen: Dann hörten wir Schritte über uns. Langsam und schwer.
treppe_hoch: Ich wollte weglaufen. Aber Mila nahm mich mit nach oben.
erzaehler_2: Dort wartete meine Erinnerung auf mich. {bis(3)}""", """
luke_auf: Oben war es warm. Und es roch nach Kuchen.
dachboden_truhe: In der Truhe lag eine Kerze für eine Torte. Darauf stand eine Zehn.
erzaehler_1: Da wusste ich es wieder. So alt war ich. An meinem letzten Geburtstag.
treppe_treffen: Dann feiern wir eben heute weiter, sagte Mila. Und sang für mich.
erzaehler_3: Es war mein schönster Geburtstag. Wann ist deiner? Schreib es mir und folg mir für mehr!"""),
    ("Die Tür, die wandert", "SIE WAR\nGESTERN NICHT DA!", f"""
flur_schweben: Eine unserer Türen bleibt nie am selben Platz. Heute war sie im Flur.
erzaehler_1: Ich habe eine Regel: Geh niemals durch eine Tür, die dich sucht.
maedchen_mutig: Mila hat auch eine Regel: Geh durch jede Tür.
tuer_auf: Also drückte sie die Klinke. Dahinter lag unser eigener Flur. Nur ohne uns.
erzaehler_2: Und dann fiel die Tür hinter ihr zu. {bis(2)}""", f"""
maedchen_schreck: Auf der anderen Seite war alles gleich. Aber niemand antwortete ihr.
schatten_naeher: Nur der Schatten mit dem Hut war da. Und hier hatte er eine Stimme.
treppe_treffen: In diesem Haus, sagte er, hat es nie ein Gespenst gegeben.
haus_licht: Mila sah hinaus. Draußen wurde es gar nicht dunkel. Es wurde nie Nacht.
erzaehler_2: Und die Tür war schon weitergewandert. {bis(3)}""", """
treppe_hoch: Mila suchte sie in jedem Stockwerk. Oben. Unten. Überall.
maedchen_mutig: Dann blieb sie stehen. Wenn die Tür mich sucht, dachte sie, muss ich nur warten.
tuer_auf: Sie zählte bis hundert. Und da stand sie. Direkt vor ihr. Weit offen.
treppe_treffen: Ich wartete auf der anderen Seite. Ich hatte mich nicht vom Fleck gerührt.
erzaehler_3: Welche Regel ist besser, meine oder die von Mila? Schreib es mir und folg mir für mehr!"""),
]

FIVE = [
    ("Die Nacht der fünf Kerzen", "WENN DIE\nLETZTE AUSGEHT …", f"""
haus_licht: Einmal in hundert Jahren brennen in diesem Haus fünf Kerzen. Heute ist es so weit.
erzaehler_1: Jede Kerze bewacht ein Geheimnis. Geht sie aus, kommt es heraus.
treppe_treffen: Und wenn alle fünf aus sind? fragte Mila. Ich sagte nichts.
schatten_weg: Da ging ein kalter Wind durch den Flur. Und die erste Kerze war aus.
erzaehler_2: Unten klopfte jemand an die Tür. {bis(2)}""", f"""
tuer_auf: Die Tür ging auf. Draußen stand niemand. Aber auf der Matte lag ein Hut.
maedchen_schreck: Mila hob ihn auf. Innen war ein Name eingenäht. Man konnte ihn kaum noch lesen.
flur_schreck: Leg ihn zurück, bat ich. Er holt ihn sich sonst.
luke_horchen: Zu spät. Über uns hörten wir schon Schritte. Und die zweite Kerze ging aus.
erzaehler_2: Jetzt waren es nur noch drei. {bis(3)}""", f"""
luke_auf: Wir stiegen auf den Dachboden. Das zweite Geheimnis wartete dort.
dachboden_truhe: In der Truhe lag ein Brief. Darin stand, wem dieses Haus wirklich gehört.
maedchen_schreck: Es war derselbe Name wie im Hut.
schatten_weg: Da pustete jemand ganz leise. Und die dritte Kerze war aus.
erzaehler_2: Er stand die ganze Zeit hinter uns. {bis(4)}""", f"""
schatten_naeher: Der Mann mit dem Hut. Nur dass er keinen Hut mehr hatte.
flur_schreck: Die vierte Kerze ging aus. Ich konnte nur noch seine Umrisse sehen.
maedchen_mutig: Mila holte tief Luft. Dann hielt sie ihm den Hut hin.
treppe_treffen: Das ist dein Haus, oder? fragte sie. Wir wollten es dir nicht wegnehmen.
erzaehler_2: Er streckte die Hand aus. Und nur noch eine Kerze brannte. {bis(5)}""", """
schatten_naeher: Er nahm den Hut. Aber er setzte ihn nicht auf. Er stellte ihn über die letzte Kerze.
maedchen_schreck: Nein! rief Mila. Doch die Kerze ging nicht aus. Er beschützte sie vor dem Wind.
haus_licht: Und dann gingen alle Lichter im Haus wieder an. Eins nach dem anderen.
treppe_treffen: Ihr dürft bleiben, sagte er. Ein Haus ohne Freunde ist nur ein Haus.
erzaehler_3: Welches Geheimnis hättest du gern gewusst? Schreib es mir und folg mir für mehr!"""),
    ("Der verschwundene Tag", "GESTERN GAB\nES NICHT!", f"""
treppe_treffen: Was haben wir gestern gemacht? fragte Mila. Ich wollte antworten. Aber ich wusste es nicht.
erzaehler_1: Sie wusste es auch nicht. Uns beiden fehlte ein ganzer Tag.
maedchen_schreck: Dann sah Mila auf ihre Hand. Dort stand in ihrer Schrift: Trau ihm nicht.
flur_schreck: Meinte sie mich? Ich hatte doch gar nichts getan. Oder?
erzaehler_2: In meiner Lampe steckte auch ein Zettel. {bis(2)}""", f"""
flur_schreck: Auf meinem Zettel stand: Lass sie nicht in die Bibliothek.
maedchen_mutig: Dann gehen wir genau dorthin, sagte Mila. So findet man Antworten.
bibliothek_geheim: Das rote Buch stand verkehrt herum im Regal. Jemand war vor uns hier gewesen.
maedchen_schreck: Auf der letzten Seite klebte ein Foto von gestern. Darauf waren wir zu dritt.
erzaehler_2: Aber wer war der Dritte? {bis(3)}""", f"""
schatten_naeher: Auf dem Foto sah man nur einen Hut und einen langen Schatten.
treppe_treffen: Er lachte darauf. Und wir lachten mit. Wir sahen aus wie gute Freunde.
luke_horchen: In dem Moment hörten wir ihn. Er ging über uns auf und ab.
treppe_hoch: Mila lief los. Ich wollte sie festhalten. Aber meine Hände gehen ja durch alles hindurch.
erzaehler_2: Oben stand die Luke schon offen. {bis(4)}""", f"""
luke_auf: Kommt herauf, rief eine Stimme. Ich erkläre euch alles.
dachboden_suchen: Der Dachboden war geschmückt. Überall hingen Girlanden. Und in der Mitte stand die Truhe.
dachboden_truhe: Darin lag unser gestriger Tag. Er leuchtete wie eine kleine Lampe.
maedchen_schreck: Warum hast du ihn uns weggenommen? fragte Mila.
erzaehler_2: Der Schatten sah traurig aus. Dann sagte er es uns. {bis(5)}""", """
schatten_naeher: Ihr habt mich darum gebeten, sagte er. Weil gestern so schön war.
treppe_treffen: Wir wollten ihn noch einmal zum ersten Mal erleben. Darum sollte er ihn verstecken.
maedchen_mutig: Und der Zettel? Trau ihm nicht? Mila musste lachen. Der gehörte zum Spiel.
haus_licht: Also feierten wir den Tag noch einmal. Bis oben im Haus das letzte Licht ausging.
erzaehler_3: Welchen Tag würdest du gern noch einmal erleben? Schreib es mir und folg mir für mehr!"""),
]
