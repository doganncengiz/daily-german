# Task 8 – Prüfung der 918 neuen Wörterbucheinträge

Datum: 9. Dezember 2026.

## Umfang und Ergebnis

Alle **918** eindeutig gelisteten Wortformen aus `lesen_woerterbuch_task8.tsv` wurden einschließlich Beispielsatz, Lemma und **aller sechs Übersetzungen** gelesen: 5.508 Sprachfelder und 918 Lemmafelder. Die Prüfung umfasst die albanische Sprache, administrative und rechtliche Bedeutungen, Lemmas samt Artikeln und Wortarten, Mehrdeutigkeiten sowie die fünf anderen Sprachen. Die Stichprobe aus Task 5 wurde damit durch eine vollständige Prüfung des Task-8-Bestands ersetzt, nicht auf 300 Formen begrenzt. Es wurde ausschließlich dieser Bestand geprüft, nicht das gesamte Wörterbuch erneut.

**47 Wortformen** erhalten Korrekturen in `lesen_woerterbuch_korrekturen.json`. Das Masterwörterbuch wurde nicht bearbeitet. Die Korrekturdatei enthält nur tatsächlich geänderte Felder. Beim Beginn der Arbeit existierte keine frühere Korrekturdatei; es wurden keine Task-5-Korrekturen überschrieben.

| Feld | Gelesene Felder | Korrigierte Felder |
|---|---:|---:|
| en | 918 | 16 |
| tr | 918 | 19 |
| sq | 918 | 30 |
| uk | 918 | 20 |
| ar | 918 | 22 |
| fa | 918 | 25 |
| lemma | 918 | 7 |

Insgesamt **139 Feldkorrekturen**, davon **132 Übersetzungen** und **7 Lemmas. Mehrere Sprachen derselben Wortform werden einzeln gezählt.

## Zwanzig wichtigste Befunde

Je Wortform zeigt die Tabelle ein besonders relevantes geändertes Feld; bei mehrsprachigen Fehlern enthält die Korrekturdatei auch die übrigen betroffenen Sprachen. Nicht alle Befunde haben dieselbe Schwere: Die Liste enthält neben falschen Sachbedeutungen auch wichtige Lemma- und Zitierformfehler.

| Wortform | Feld | Vorher | Nachher | Grund |
|---|---|---|---|---|
| Vermittlungsseite | en | job placement website | intermediary website (here: for an official application) | Hier kostenpflichtige Vermittlung eines Behördenantrags, keine Arbeitsvermittlung. |
| Originalbeleg | uk | оригінал чека | оригінал підтвердного документа | Im Zusammenhang Original der Lohnabrechnung, keine Kassenquittung. |
| Minijob | sq | punë e vogël me pagë të ulët | punësim me të ardhura deri në një kufi të caktuar (Minijob) | Beschäftigungsform mit Verdienstgrenze, nicht beliebige schlecht bezahlte Nebenarbeit. |
| Minijobberin | fa | کارمند پاره‌وقت کم‌درآمد (زن) | شاغل زن در مینی‌جاب (اشتغال با سقف درآمد) | Beschäftigte in der Minijob-Kategorie, keine beliebige Teilzeitkraft. |
| Minijobber | en | mini-job worker (low-pay job) | mini-job worker (here: employment subject to an earnings limit) | Minijob-Beschäftigter statt beliebiger Niedriglohnarbeiter. |
| Bewilligungszeitraum | tr | onay süresi | yardımın onaylandığı dönem | Bewilligter Leistungszeitraum statt Dauer des Genehmigungsverfahrens. |
| Fälligkeit | sq | afati i pagesës | afat për kryerjen e një detyrimi | Hier Fälligkeit der HU, nicht Zahlungsfrist. |
| Beglaubigung | sq | vërtetim (noterial) | vërtetim zyrtar (i kopjes) | Amtliche Beglaubigung ist nicht zwingend notariell. |
| Pflegefachperson | uk | кваліфікований фахівець з догляду | кваліфікований фахівець із сестринської справи | Berufliche Pflegequalifikation statt Spezialisierung bzw. allgemeiner Betreuung. |
| Arbeitszeugnis | ar | شهادة خبرة | شهادة عمل تتضمن عند طلبها تقييم الأداء والسلوك | Leistungs- und Verhaltensbeurteilung darf nicht als bloßer Beschäftigungsnachweis verschwinden. |
| Statistiker | sq | statisticien | statistikan | Französisch statisticien durch standardalbanische Berufsbezeichnung ersetzen. |
| Lageralltag | tr | depo iş günlüğü, depodaki günlük iş | depodaki günlük çalışma hayatı | Türkisch Alltag ist kein Arbeitsjournal. |
| Haushaltsmitglied | sq | anëtar i familjes | anëtar i ekonomisë familjare | Haushaltszugehörigkeit statt notwendiger Verwandtschaft. |
| Handschuhfach | fa | داشبورد | محفظه داشبورد | Handschuhfach statt gesamtes Armaturenbrett. |
| Wirtschaftsleistung | uk | економічна продуктивність | обсяг виробництва в економіці | Gesamtwirtschaftliche Produktion, nicht Produktivität pro eingesetzter Einheit. |
| Statistische | lemma | das Statistische Bundesamt | statistisch | Flektiertes Adjektiv nicht mit dem ganzen Behördennamen lemmatisieren. |
| Christi | lemma | Christi Himmelfahrt | Christus | Genitivform des Namens Christus, nicht die gesamte Feiertagsbezeichnung. |
| schränkte | en | (einschränken) restrict, limit | set saw teeth (technical); (einschränken) restrict, limit | Nach Eintragsregel erst Grundverb, danach Bedeutung mit abgetrenntem ein; Grundverb fachsprachlich. |
| Belegvorhaltepflicht | ar | واجب الاحتفاظ بالإيصالات | واجب الاحتفاظ بالمستندات لتقديمها عند الطلب | Steuerbelege umfassen mehr als Kassenquittungen. |
| großzügig | en | generous | liberal (in an estimate), generous | Im Beispiel zu weit angesetzte Berechnung; Personenbedeutung ergänzend behalten. |

## Gesondert genannte Unsicherheiten

- **Albanisch:** `duftet` → `kam erë të mirë`, `Auslage` → `vitrinë, ekspozitë`, `Lageralltag` → `puna e përditshme në magazinë`, `abzuarbeiten` → `përfundoj një nga një`, `Betriebserlaubnis` → `leje përdorimi (miratim i tipit)`, `ausstand` → `jam në pritje; duroj`, `mündete` → `dal në` und `qualifizierten` mit der zuerst genannten Bedeutung einer ausführlichen Arbeitsbeurteilung wurden im Kontext beibehalten. Bei `Lageralltag` lag der klare Fehler im Türkischen, bei `abzuarbeiten` wurde das Ukrainische präzisiert. `Minijobberin`, `Minijobber` und die drei Formen von `Haushaltsmitglied` wurden korrigiert.
- **`stattfinde`:** `zhvillohet, bëhet` ist eine verständliche ereignisbezogene Wiedergabe. Die dritte Person wurde bewusst erhalten. Eine mechanische Umformung zu einer personenbezogenen ersten Person würde hier eine andere Lesart nahelegen. Eine muttersprachliche Redaktion sollte für solche unpersönlich gebrauchten Verben eine einheitliche Zitierkonvention festlegen; der Eintrag wird nicht als nachgewiesener Bedeutungsfehler geändert.
- **Ukrainisch:** `Minijob` beschreibt jetzt die Beschäftigungskategorie statt einer beiläufigen Nebenarbeit. `Pflegefachperson` und `Pflegequalifikation` beziehen sich ausdrücklich auf professionelle Krankenpflege, nicht allgemeine Betreuung.
- **Arabisch/Persisch:** `lautet` wurde im Persischen auf Name bzw. Wortlaut präzisiert; die arabische Wiedergabe blieb. Bei `mitlaufen` steht die im Beispiel gemeinte Einbeziehung in eine Zählung jetzt zuerst. `Kita-Träger`/`Kita-Trägers` als betreibende Einrichtung, `Registereinträge` als Registereintrag und `Sachverhalt` als Tatsachen des Falls sind in beiden Sprachen inhaltlich passend und blieben unverändert.
- **Namen:** `Nadia`/`Nadias` behalten arabisch `نادية` und ukrainisch `Надія`; `Navid`/`Navids` behalten arabisch `نويد` und ukrainisch `Навід`. Das sind vertretbare Namenswiedergaben. Ukrainisch `Надія` ist auch für eine international als Nadia bezeichnete Person amtlich belegt, siehe Quelle unten. Die ursprüngliche Schreibweise und Herkunft der fiktiven Personen sind jedoch nicht angegeben; daraus lässt sich keine einzig richtige amtliche Transkription für diese Figuren ableiten. Es wurde keine Herkunft erfunden und kein Name willkürlich geändert.

## Eintragsregeln und Grenzen

Natürliche Plurale wie `die Antragsunterlagen (Pl.)`, `die Personalien (Pl.)` und `die Wertsachen (Pl.)` bleiben erhalten. Bei `Gepäckbestimmungen` wurde die übliche Sammelbezeichnung als Plurallemma mit den bereits pluralischen Übersetzungen in Einklang gebracht. Die einfache Singularbildung ist nicht automatisch ein Fehler, wenn ein geläufiges Einzelwort vorliegt.

Abgetrennte Verben behalten die Grundform als Lemma und eine Erklärung der Zusammensetzung, etwa `laden`/`einladen`. Bei `schränkte` fehlte bislang die Grundverbbedeutung vollständig; sie wurde als seltene technische Bedeutung gekennzeichnet und von `einschränken` getrennt. Mehrdeutigkeiten wie `Gerichts`, `Botschaften`, `Register`, `Scheibe`, `raten` und `Beförderung` wurden im Kontext geprüft. Das ist keine Erweiterung zu einem vollständigen Wörterbuch aller möglichen Bedeutungen.

Die Minijob-Präzisierungen beziehen sich auf die in den Beispielen vorkommende regelmäßige Beschäftigung mit Verdienstgrenze. Daneben existiert die kurzfristige Beschäftigung als weitere Minijob-Art; die Einträge sind keine vollständige sozialrechtliche Definition. Es wurden weder aktuelle Eurobeträge noch neue Anspruchsregeln eingeführt.

**Was nicht abschließend beurteilt werden konnte:** Die Übersetzungen wurden redaktionell geprüft, aber nicht von sechs unabhängigen Muttersprachlern abgenommen. Regionale Registerpräferenzen, institutionell verbindliche Übersetzungen und die genaue Namenstranskription ohne Originalschreibweise bleiben offen. Die Beispielsätze liefern jeweils einen Kontext; sämtliche weiteren Vorkommen jeder Wortform in allen 101 Themen wurden nicht erneut einzeln geprüft. Die Sprachkontrolle ersetzt auch keine erneute Sachprüfung aller Lesetexte. Unauffällige Übersetzungsvarianten wurden nicht allein aus Stilpräferenz umgeschrieben.

## Gezielt herangezogene Quellen

- [Minijob-Zentrale: Arten von Minijobs](https://magazin.minijob-zentrale.de/arten-minijobs/) – Unterscheidung zwischen Verdienstgrenze und kurzfristiger Beschäftigung; keine Gleichsetzung mit beliebiger schlecht bezahlter Teilzeit.
- [Duden: besonder](https://www.duden.de/rechtschreibung/besonder) – Grundform für `besonderes`.
- [Duden: schränken](https://www.duden.de/rechtschreibung/schraenken) – selbständige technische Bedeutung des Grundverbs.
- [Präsidialamt der Ukraine: offizieller Beitrag mit der Namensform Надія Мурад](https://www.youtube.com/watch?v=dMspEA4QeB0) – Beleg für eine übliche ukrainische Wiedergabe des Vornamens Nadia, kein Identitätsbeleg für die fiktive Figur.

Die übrigen Sprachurteile beruhen auf dem vollständigen Lesen der gelieferten Einträge und Beispielsätze; eine externe Bestätigung jedes einzelnen Übersetzungsfeldes wird nicht behauptet.

## Validierung

- Eingabe: 918 unterschiedliche TSV-Schlüssel, alle im Masterwörterbuch vorhanden; alle sieben erwarteten Felder vorhanden und nicht leer.
- Ausgabe: 47 Schlüssel ausschließlich aus dem Task-8-Bestand; nur erlaubte, nicht leere und gegenüber dem Master tatsächlich abweichende Felder.
- `lesen_woerterbuch.json` und sämtliche vorgefundenen Dateien in `lesen/` per SHA-256 unverändert gegenüber der Bestandsaufnahme. Nur der neue Task-8-Bericht und die neue Korrekturdatei gehören zu den Quelländerungen.
- `python3 build_lesen.py website`: erfolgreich; 101 Themen, 505 Texte, 151 mit vorhandenem Audio.
- Keine Audioerzeugung, kein Commit.
