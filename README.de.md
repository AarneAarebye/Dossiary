# Dossiary

*[Read this in English](README.md)*

**Neu hier? Starten Sie stattdessen mit dem [Benutzerhandbuch](USER_GUIDE.de.md)**
— diese README behandelt die technischen Interna (Schema, Architektur,
Tests).

Eine konsequent lokale, browserbasierte Dokumentenablage: Dokumente
erfassen, per OCR erkennen, verschlagworten und durchsuchen — kein Server,
kein Konto, kein Upload. Alles liegt in einer einzigen SQLite-Datenbank und
einem Ordner mit Dateien auf Ihrer eigenen Festplatte, die der Browser
direkt öffnet und beschreibt.

## Warum

Die meisten Programme zur Dokumentenverwaltung wollen Ihre Dateien am
liebsten in der Cloud haben. Dossiary macht das Gegenteil: Es ist eine
einzige HTML-Datei, die einen von Ihnen gewählten Ordner über die
[File System Access API](https://developer.mozilla.org/en-US/docs/Web/API/File_System_API)
des Browsers und [sql.js](https://github.com/sql-js/sql.js) (SQLite,
kompiliert nach WebAssembly) liest und beschreibt — nichts wird jemals
irgendwohin hochgeladen. Zeigen Sie auf einen Ordner, und dieser Ordner
*ist* Ihr Archiv.

Außerdem hat es keinerlei native Code-Abhängigkeit und läuft dadurch
identisch auf Apple Silicon oder Intel, macOS/Windows/Linux — überall dort,
wo ein moderner Chromium-Browser läuft — und zwar dauerhaft, ohne das
Risiko des „Intel-only-App funktioniert irgendwann nicht mehr“-Problems,
das dieses Projekt überhaupt erst ausgelöst hat.

## Funktionen

- **Bibliotheksdetails** — geben Sie einer Bibliothek einen Titel und eine
  kurze Beschreibung. Beides wird in der Bibliothek selbst gespeichert,
  sodass jedes Gerät, das sie öffnet, sie anzeigt. Bearbeiten Sie sie über
  Werkzeuge → Bibliotheksdetails…, per Klick auf den Bibliotheksnamen in
  der Kopfzeile oder mit dem ✎-Stift bei einem Eintrag in „Zuletzt
  geöffnete Bibliotheken". Der Titel erscheint in der
  Kopfzeile und in der Liste (solange er leer ist, der Ordnername).
- **Zuletzt geöffnete Bibliotheken** — die letzten 5 von Ihnen geöffneten
  Bibliotheken erscheinen auf dem Startbildschirm; klicken Sie auf eine,
  um sie mit einem einzigen Berechtigungsklick erneut zu öffnen, ohne den
  Ordner erneut auswählen zu müssen. Dazu wird das Zugriffs-Handle des
  Ordners in der IndexedDB Ihres Browsers gespeichert und die Berechtigung
  erneut angefragt — es wird nichts hochgeladen oder kopiert, und auf die
  Daten selbst wird erst beim Klick zugegriffen. Entfernen Sie einen
  Eintrag über das ✕ (z. B. auf einem gemeinsam genutzten Computer, oder
  bei einer Bibliothek, die Sie nicht mehr brauchen) — eine separate
  Einstellung zum Deaktivieren gibt es nicht, das Entfernen ist die
  Abmeldung. Hinweis: Bei `file://`-Seiten wird die IndexedDB-Speicherung
  von allen lokal geöffneten Dateien im Browser gemeinsam genutzt —
  grundsätzlich könnte also auch jede andere lokale HTML-Seite, die Sie
  öffnen, das gespeicherte Zugriffs-Handle einer Bibliothek auslesen,
  bräuchte dafür aber trotzdem Ihren Klick auf „Zulassen" bei einer
  Berechtigungsabfrage, die den echten Ordner nennt.
- **Durchsuchen** — sortierbare, durchsuchbare, filterbare Liste aller
  Dokumente in der Bibliothek, mit Kategorie-/Typ-/Personen-Filtern und,
  für jedes benutzerdefinierte Feld, das in das generische Spaltensystem
  aufgenommen wurde (siehe „Jedes benutzerdefinierte Feld kann
  zu einer Tabellenspalte, einem Filter und Autocomplete werden“ weiter
  unten), auch dessen eigenem Filter-Dropdown. Die Suche durchsucht Titel,
  Kategorie, Unterkategorie, Dokumenttyp, Notizen, OCR-Text, Tags, Personen
  und den Wert jedes benutzerdefinierten Feldes. Betrag bekommt statt eines
  Dropdowns einen eigenen **Bereichsfilter** (ein Dropdown mit jedem
  einzelnen Betrag wäre nicht sinnvoll) — ein Min- und ein Max-Zahlenfeld
  in der Symbolleiste, beide optional, sowie ein separates Kontrollkästchen
  „Betrag nicht gesetzt“, um Dokumente ohne gespeicherten Betrag zu finden
  (das die Min-/Max-Felder deaktiviert, solange es aktiviert ist, da beide
  sich gegenseitig ausschließende Wege sind, dasselbe Feld zu filtern).
- **Erfassen** — ein neues Dokument (PDF oder Bild) hinzufügen, mit
  clientseitiger OCR über [Tesseract.js](https://github.com/naptha/tesseract.js),
  die vollständig im Browser läuft. Sprachoptionen: Deutsch, Englisch, oder
  beide automatisch erkannt zusammen, außerdem einzeln Französisch,
  Spanisch, Chinesisch (Vereinfacht), Chinesisch (Traditionell /
  Kantonesisch — Tesseract hat kein eigenes Modell für Kantonesisch, da
  kantonesischer Text mit derselben traditionellen Schrift geschrieben
  wird) und Armenisch. Bei JPEG/PNG-Bildern sowie bei gescannten PDFs ohne eigene
  echte Textebene wird zusätzlich ein **durchsuchbares PDF**
  erzeugt — das Bild mit einer unsichtbaren, markierbaren Textebene über
  jedem erkannten Wort (dieselbe „Sandwich“-Technik, die auch Tools wie
  `ocrmypdf` verwenden) — während das Originalbild unverändert in einem
  Unterordner daneben erhalten bleibt, ganz so, wie Mariner Paperless
  selbst verarbeitete und Originaldateien angeordnet hat. Dokumente, die
  schon in der Bibliothek sind, lassen sich später genauso behandeln: Die
  Schaltfläche **Durchsuchbar machen** im Detailbereich führt OCR für einen
  gespeicherten Scan aus und baut ihn als durchsuchbares PDF neu auf; das
  unveränderte Original bleibt erhalten (PDFs, die bereits Text enthalten,
  bleiben unverändert). Mit mehreren ausgewählten Dokumenten geht das über
  das Menü **Mehr ▾** der Leiste für Mehrfachaktionen für alle auf einmal: Sie werden
  nacheinander verarbeitet, mit Fortschrittsanzeige, einer Stopp-Schaltfläche
  und einer Zusammenfassung, was geklappt hat. Die **Bibliotheksprüfung**
  zeigt, was noch nicht durchsuchbar ist, in zwei Zahlen: noch nicht
  geprüfte PDFs („Auf Text prüfen“ öffnet jedes und sucht eine Textebene,
  ohne OCR — die meisten PDFs aus Mariner oder von einem ScanSnap haben
  schon eine) und Dokumente, die OCR brauchen; diese lassen sich in der
  Tabelle anzeigen oder auf einmal durchsuchbar machen. Ein Dokument, dessen
  OCR-Text Sie selbst eingetragen haben, ist bereits durchsuchbar und wird
  nicht mitgezählt. Findet die OCR gar keinen Text (leere Seite, Foto,
  Handschrift), wird das als solches gemeldet und nicht als Fehler; versuchen
  Sie eine andere OCR-Sprache. Lässt sich eine Datei nicht speichern, nennt
  die Meldung sie und den Grund — eine schreibgeschützte Datei etwa muss im
  Finder unter „Geschützt“ freigegeben werden. Der eigene Text
  eines PDFs wird außerdem in den OCR-Text des Dokuments übernommen, wenn
  dieser leer ist, sodass die Suche der App (und Spotlight) es über seinen
  Inhalt findet; die Duplikatprüfung erledigt das nebenbei, während sie die
  Dateien ohnehin liest; PDFs, deren Text noch nicht in der Suche ist,
  zählt die Bibliotheksprüfung eigens, damit „Auf Text prüfen“ auch ältere
  nachholt. Wenn Sie von
  einem Papierdokument ausgehen, erklärt ein Schalter „Need to scan a
  paper document first?“ im Erfassungsformular, wie Sie zuerst mit
  macOS' Digitale Bilder (Image Capture) oder Vorschau scannen können, da
  ein Browser keine Möglichkeit hat, Scanner-Hardware direkt anzusteuern
  — siehe Einschränkungen unten.
- **Scannen** — 📷 **Scannen** öffnet einen Dialog mit allen Scannern, die
  ein Scan-Helfer auf diesem Computer anbietet, und nur den Einstellungen,
  die der jeweilige Scanner kann (Papierquelle, beidseitig, Farbe,
  Auflösung, bei Flachbettscannern, die es anbieten, Format (PDF, JPEG oder
  PNG, für Fotos) und Papiergröße, beim ScanSnap iX500 „An leeren Seiten
  trennen“). Zwei Helfer
  werden unterstützt:
  [dossiary-scan-helper](https://github.com/AarneAarebye/dossiary-scan-helper)
  für die meisten Scanner (macOS und Windows) und
  [scanix500](https://github.com/AarneAarebye/iX500) für einen ScanSnap
  iX500. Dossiary findet sie selbst auf den Ports 8766 und 8765; ein Helfer
  auf einem anderen Port lässt sich im Dialog oder in den Feldeinstellungen
  eintragen. Jeder Browser wird einmal mit einem Helfer gekoppelt: „Pair a
  Browser…“ im Helfer zeigt einen 6-stelligen Code, der im Dialog
  eingegeben wird. Gescannte Seiten landen im Posteingang. Um aus einem
  Stapel mehrere Dokumente zu machen (Scan Multi),
  „Stapel an leeren Blättern trennen“ anhaken (angeboten von Scannern, die
  das können, etwa dem iX500) und zwischen die Dokumente je ein leeres
  Blatt legen: Ein Blatt ohne Inhalt auf beiden Seiten beginnt ein neues
  Dokument und wird weggelassen.
  Das Anhaken setzt auch „Leere Seiten weglassen“, das die leeren
  Rückseiten einseitiger Briefe entfernt, und der Scan-Button heißt dann
  „Scannen und trennen“. Dossiary merkt sich den letzten Scanner und seine
  Einstellungen pro Bibliothek. (Früher gab es dafür einen eigenen Button
  📸 Mehrfach scannen; seit v1.51 ist es das Kontrollkästchen.) Was jede
  Kombination ergibt, für einen beidseitig gescannten Stapel ein- und
  zweiseitiger Briefe mit leeren Trennblättern (der Dialog zeigt dieselbe
  Tabelle unter „Was bewirken diese Optionen?“):

  | Trennen | Weglassen | Ergebnis |
  |---|---|---|
  | ✓ | ✓ | Ein Dokument pro Brief, leere Rückseiten entfernt |
  | ✓ | – | Ein Dokument pro Brief, leere Rückseiten bleiben |
  | – | ✓ | Ein Dokument, alle leeren Seiten entfernt, auch die Trennblätter |
  | – | – | Ein Dokument mit allen Seiten |

  Der Scanner muss nicht an diesem Computer hängen. Ein iX500 kann an
  einem Raspberry Pi mit scanix500-server angeschlossen sein: Dossiary
  spricht weiterhin nur mit dem Scan-Helfer auf dem eigenen Computer (ab
  Version 0.3.0), der sich einmal mit dem Pi koppelt („Add network
  scanner…“, dann Scan am iX500 drücken) und jeden Scan per HTTPS mit
  festem Zertifikat weiterleitet. Das PDF kommt zurück, sobald das Papier
  durch ist; der Pi macht es im Hintergrund durchsuchbar, und das
  durchsuchbare PDF ersetzt dann den Scan, das Original bleibt erhalten.

  ![Dossiary spricht über localhost mit dem Scan-Helfer; nur dessen Verbindung zu scanix500-server auf dem Raspberry Pi geht über das Netzwerk. Ein gemessener 6-seitiger Duplex-Scan ist nach 27 s im Posteingang und nach etwa 179 s durchsuchbar, statt 332 s, wenn der Pi den Text vorab erkannt hätte.](docs/images/pi-scan-path.de.svg)
- **Inbox** — ein dezentes gelbes Banner erscheint beim Öffnen einer
  Bibliothek, wenn deren `inbox/`-Ordner (im Bibliotheks-Wurzelverzeichnis,
  neben `library.sqlite` und `files/`, und automatisch angelegt, genau wie
  `files/` — keine manuelle Einrichtung nötig, bevor Sie eine Datei von
  Hand hineinlegen oder `scan_watch.py` darauf zeigen lassen) Dateien
  enthält, die noch warten. Klicken Sie auf „Add all" (oder auf den stets
  sichtbaren Werkzeugleisten-Button „📥 Check inbox" für Dateien, die erst
  hinzukommen, während die Bibliothek bereits geöffnet ist), um alle
  wartenden Dateien mit Standardwerten hinzuzufügen (nur die Datei plus ein
  aus dem Dateinamen abgeleiteter Titel) — die restlichen Metadaten bleiben
  leer, zum späteren Ausfüllen über den Bearbeiten-Dialog des Dokuments.
  Dies ergänzt das eigenständige Skript
  [`scan_watch.py`](#scan_watchpy-hilfsskript-für-überwachte-ordner)
  weiter unten, das fertige Scans aus dem Speicherordner Ihrer Scan-Software
  in den `inbox/`-Ordner einer Bibliothek verschiebt — Dossiary selbst
  beobachtet niemals das Dateisystem und legt nie von selbst ein Dokument
  an; Dateien aus der Inbox hinzuzufügen erfordert immer diesen
  ausdrücklichen Klick.
- **Drag & Drop** — ziehen Sie eine oder mehrere Dateien bei geöffneter
  Bibliothek irgendwo auf die Seite; jede wird zu einem eigenen Dokument
  und landet mit denselben Standardwerten wie bei der Inbox in der
  Prüfliste.
- **Prüfliste („Review queue“)** — eine zweite Stufe nach der Inbox: jedes
  aus der Inbox hinzugefügte Dokument (zu diesem Zeitpunkt sind Kategorie,
  Typ und Datum noch leer) wird automatisch als „zu prüfen“ markiert und im
  Navigationspunkt „🚩 Inbox“ neben „📁 All Documents“ und „🗑 Waste bin“
  angezeigt, statt an einer möglicherweise unbemerkten Stelle in der
  Haupttabelle einsortiert zu werden. Klicken Sie auf ein Dokument in der
  Prüfliste, um es zu öffnen, und dann auf „Edit“, um seine Metadaten
  auszufüllen. Nur der ausdrückliche „Done“-Button — in der Detailansicht
  des Dokuments — hebt die Markierung auf und entfernt das Dokument aus
  der Prüfliste; das Speichern einer
  Zwischenbearbeitung tut dies nicht, sodass Sie Ihren Fortschritt
  zwischenspeichern können, ohne Ihren Platz in der Prüfliste zu verlieren.
  Jedes Dokument kann auf diese Weise markiert werden, nicht nur
  Inbox-Importe — öffnen Sie ein Dokument und klicken Sie auf „Flag for
  review“, wenn Sie später darauf zurückkommen möchten. Markierung und
  Archivierung sind voneinander unabhängig: Ein archiviertes Dokument zu
  markieren hebt die Archivierung nicht auf, und umgekehrt — ein
  archiviertes Dokument steht in der Ansicht **📦 Archiv** (und in der
  Haupttabelle mit aktiviertem „Show archived“), wie jedes andere
  archivierte Dokument auch.
- **Archiv-Ansicht** — „📦 Archiv“ in der Navigation zeigt alle
  archivierten Dokumente samt Anzahl, sodass Alle Dokumente + Inbox +
  Archiv + Papierkorb immer die Gesamtzahl der Bibliothek ergeben. Wählen
  Sie dort Dokumente aus, wird die Schaltfläche der Leiste für
  Mehrfachaktionen zu **Aus Archiv holen**.
- **Vorschläge beim Prüfen** — hat ein Dokument aus der Prüfliste OCR-Text,
  schlägt sein Bearbeitungsformular daraus ein Datum, einen Betrag und
  eine Währung vor (das erste plausible Datum; den Betrag nur aus einer
  Zeile, die eine Summe nennt). Vorschläge sind gelb markiert mit einem
  „bitte prüfen“-Hinweis, füllen nur leere Felder und verschwinden, sobald
  Sie sie bearbeiten. Auch OCR im Erfassungs- oder Bearbeitungsformular
  macht Vorschläge.
- **Automatisch ausfüllen aus früheren Dokumenten** — geben Sie einen
  Titel ein, den schon ein früheres Dokument hat (einen bereits abgelegten
  Händler oder Absender), werden leere Felder für Dokumenttyp, Kategorie,
  Unterkategorie, Zahlungsmethode und Währung vom jüngsten solchen Dokument
  übernommen — gelb markiert mit einem Hinweis auf die Quelle. Eigene
  Eingaben werden nie ersetzt.
- **Werte umbenennen oder zusammenführen** — „🛠 Werkzeuge → ✎ Werte
  umbenennen oder zusammenführen…“ listet Kategorien, Unterkategorien,
  Dokumenttypen, Tags, Personen oder die Werte eines Textfelds, jeweils mit
  der Zahl der Dokumente. Umbenennen korrigiert einen Tippfehler überall
  auf einmal; umbenennen in einen schon vorhandenen Wert (z. B. „Grocery“ →
  „Groceries“) führt beide zusammen. Smart Collections, die Felder eines
  Typs und der Standardtyp ziehen mit.
- **Sicherung** — „🛠 Werkzeuge → 🗄 Bibliothek sichern…“ kopiert die
  ganze Bibliothek in einen neuen, datierten Ordner innerhalb eines Ordners
  Ihrer Wahl (externe Festplatte, andere Cloud). Eine Sicherung ist einfach
  ein weiterer Bibliotheksordner: zum Wiederherstellen öffnen Sie ihn. Jede
  Sicherung enthält außerdem `dossiary.html` und eine kurze
  `How to open.txt` und lässt sich so auf jedem Computer mit Chrome oder
  Edge öffnen, auch ohne installiertes Dossiary. Beim
  Öffnen der Bibliothek erinnert ein Hinweis, wenn eine Sicherung fällig ist
  (standardmäßig alle 30 Tage, einstellbar oder abschaltbar).
- **Rasteransicht** — Dokumente erscheinen standardmäßig als
  Vorschau-Kacheln; der Schalter **☰ Liste / ▦ Raster** rechts neben
  „Showing N of M“ wechselt zur Tabelle und zurück, mit einem Regler für die Kachelgröße; die Wahl wird je
  Bibliothek gespeichert. Kacheln verhalten sich wie Zeilen (mit eigenem **Alle sichtbaren auswählen** darüber): Klick zeigt
  die Details, Doppelklick öffnet, Rechtsklick öffnet das Menü, Haken
  wählt aus, J/K wechselt. Dokumente ohne Vorschau zeigen einen Platzhalter,
  und **Fehlende Vorschauen erstellen** erzeugt sie für die angezeigten
  Dokumente (Bilder, PDFs, RTF-Dateien und seit 1.81.0 EPUBs; lässt sich anhalten). Neue Vorschauen sind doppelt so scharf
  wie bisher und werden als kompakte JPEGs gespeichert; **Ältere
  Vorschauen neu erstellen** ersetzt kleine (etwa aus Mariner übernommene)
  durch scharfe und lässt bereits ausreichend große unverändert. Die
  Bibliotheksprüfung bietet danach an, die alten, von keinem Dokument mehr
  verwendeten Vorschaudateien zu löschen.
- **Auf Kategorien aufteilen** — im Erfassungs- und im Bearbeiten-Formular teilt **+ Auf
  Kategorien aufteilen** den Betrag eines Dokuments in Zeilen mit je einer
  Kategorie, einem Betrag und einer optionalen Notiz auf (ein
  Supermarkt-Bon: Lebensmittel plus Haushaltswaren); was nicht aufgeteilt
  ist, bleibt bei der Kategorie des Dokuments. Die Zeilen dürfen nicht mehr
  als den Betrag ergeben. Berichte nach Kategorie zählen jede Zeile unter
  ihrer Kategorie (die Gesamtsumme ändert sich nicht), und der
  Kategoriefilter sowie Kategorie-Regeln intelligenter Sammlungen finden
  ein Dokument auch über seine Zeilen. Die Zeilen erscheinen im
  Detailbereich und in der Spotlight-Begleitdatei, und das Umbenennen oder
  Zusammenführen einer Kategorie ändert sie mit.
- **Kalenderansicht** — die dritte Option am selben Schalter
  (**▤ Kalender**): ein Monatsraster mit jedem Dokument an seinem Datum,
  beginnend mit dem ersten Wochentag Ihrer Sprache, mit ‹ › zum Blättern
  und **Heute** zum Zurückkehren. **Dokumentdatum | Hinzugefügt am**
  wählt, nach welchem Datum ein Dokument einsortiert wird: das Datum des
  Dokuments (Dokumente ohne Datum stehen unter dem Monat) oder den Tag, an
  dem es der Bibliothek hinzugefügt wurde. Die Wahl wird pro Bibliothek
  gemerkt, wie die Ansicht. Gezeigt wird,
  was Suche und Filter auflisten, und die Einträge verhalten sich wie
  Zeilen (Klick, Doppelklick, Rechtsklick, auf eine Collection ziehen,
  J/K).
- **Seiten bearbeiten** — **Seiten bearbeiten…** im Detailbereich zeigt die
  Seiten eines PDFs: drehen, umsortieren, entfernen, Seiten aus einem
  anderen PDF oder einem Bild hinzufügen oder das Dokument mit ✂ in mehrere
  aufteilen (jeder Teil wird ein eigenes Dokument mit derselben Kategorie,
  denselben Tags, Personen und Feldern). Zum Zusammenfügen Dokumente
  auswählen und **Mehr ▾ → Zusammenfügen…** wählen: Ihre Seiten landen in
  der gewählten Reihenfolge in einem PDF; das Dokument, dessen Angaben Sie
  behalten, erhält die zusammengefügte Datei, die anderen wandern mit
  unveränderten Dateien in den Papierkorb. Die Originaldatei bleibt immer
  erhalten.
- **Export** — Dokumente auswählen und in der Leiste für Mehrfachaktionen
  **Mehr ▾ → Exportieren…** wählen: Ihre Dateien werden in einen Ordner Ihrer Wahl
  kopiert. Jeder Export legt dort einen eigenen neuen Unterordner an (benannt
  nach Titel sowie Datum und Uhrzeit, z. B. `Steuer 2025 · 2026-11-08 14-32`,
  ohne Titel `Export …`), sodass sich Exporte nie vermischen; die Dateien
  heißen nach Datum und Titel, auf Wunsch mit einer `index.csv`
  ihrer Angaben (Betrag, Währung, Tags, eigene Felder …) — praktisch für
  die Steuerberatung. Exportierte PDFs tragen ihre Angaben auch in den
  eigenen PDF-Eigenschaften (Titel, Thema aus Kategorie und Typ, Tags als
  Stichwörter), sichtbar in Finders „Informationen“ oder einem PDF-Reader;
  das lässt sich abschalten, und ein PDF, das sich nicht öffnen lässt,
  wird unverändert kopiert. In der Bibliothek ändert sich nichts — nur die
  Kopien bekommen die Angaben. Der Dialog hat außerdem einen optionalen
  **Titel** und eine **Beschreibung** für den Export (vorbelegt mit denen der
  Bibliothek, nur für diesen Export änderbar, höchstens 60 bzw. 300 Zeichen).
  Mit der `index.csv` werden sie als `export-details.json` daneben
  gespeichert und beim Import des Ordners angezeigt; sind beide leer, wird
  keine solche Datei geschrieben.
- **Als Bibliothek exportieren** — Dokumente auswählen, **Mehr ▾ → Exportieren…**
  wählen und unter **Exportieren als** **Neue Bibliothek** anklicken: Daraus entsteht eine neue
  `<Name>.dossiary`-Bibliothek, die sich sofort öffnen lässt — zum
  Weitergeben oder um eine Bibliothek aufzuteilen. **Kopieren** lässt diese
  Bibliothek, wie sie ist; **Verschieben** legt die Dokumente hier in den
  Papierkorb, sobald die neue Bibliothek geschrieben ist (Wiederherstellen
  macht es rückgängig). Die neue Bibliothek bekommt nur die Felder und
  Einstellungen, die diese Dokumente nutzen, oder auf Wunsch alles aus
  dieser Bibliothek. Ein Dokument, dessen Datei nicht lesbar ist, wird
  ausgelassen und aufgeführt.
  Unter **Was erstellen** lässt sich Dossiary selbst mitgeben: die Bibliothek
  plus eine Kopie von `dossiary.html` und eine kurze `How to open.txt`, als
  Ordner, als `.zip`-Datei oder beides — zum Weitergeben an jemanden ohne
  Dossiary. Die Person entpackt es, öffnet `dossiary.html` in Chrome oder Edge
  auf einem Computer und wählt den Bibliotheksordner. Dossiary lädt seine
  eigene Kopie in der laufenden Version herunter; offline fragt es einmal nach
  `dossiary.html` und merkt sie sich. Die Zip-Datei ist nicht komprimiert
  (Scans werden kaum kleiner), große Pakete schicken Sie daher besser per
  AirDrop, geteiltem Ordner oder USB-Stick als per E-Mail.
- **Ordner oder früheren Export importieren** — **Werkzeuge → Ordner oder
  früheren Export importieren…** fügt jede
  Datei eines Ordners Ihrer Wahl als neues Dokument hinzu. Liegt dort eine
  `index.csv` (wie sie der Export schreibt), erhält jede darin aufgeführte
  Datei Titel, Datum, Kategorie, Tags, Betrag und weitere Angaben zurück und
  wird abgelegt; jede andere Datei — oder jede Datei, wenn es keine
  `index.csv` gibt — kommt zur Prüfung in den Posteingang. Der Ordner wird
  nicht verändert, und Dateien, die schon in der Bibliothek sind, werden
  übersprungen. Die Spalte „Hinzugefügt am“ wird auch unter ihrem früheren
  Namen „Importiert“ gelesen (Exporte vor 1.77.0). Hat der Ordner eine
  `index.csv`, können Sie die importierten
  Dokumente außerdem zu einer neuen oder bestehenden Sammlung hinzufügen;
  es werden nur die in der `index.csv` aufgeführten Dateien hinzugefügt (ein
  übersprungenes Duplikat mit Zeile ebenfalls). Intelligente Sammlungen
  werden nicht angeboten. Die Auswahl beginnt bei **Eine neue Sammlung**,
  benannt nach dem Titel des Exports (oder dem Ordnernamen) mit Datum und
  Uhrzeit, z. B. `Birgits Papiere · 2026-11-07 14:32` — änderbar, oder wählen
  Sie **Keine Sammlung**. Liegt im Ordner auch die `export-details.json`, die
  ein Export schreibt, zeigt der Dialog deren Titel und Beschreibung unter
  „Über diesen Export“; die Datei selbst wird nie als Dokument importiert.
  Dossiary-Versionen vor 1.61.0 kennen diese Datei nicht und würden sie als
  Dokument in den Posteingang legen.
  Wählen Sie einen Ordner, der mehrere Exporte enthält (ohne eigene
  `index.csv`, aber mit Export-Unterordnern), listet der Dialog sie mit Titel,
  Beschreibung und Zahl der aufgeführten Dateien auf, alle angehakt; die
  angehakten importieren Sie in einem Durchgang, jeden in eine eigene neue
  Sammlung (oder alle in keine bzw. eine vorhandene Sammlung). Scheitert ein
  Export, läuft der nächste trotzdem. Zusätzliche `index (2).csv` aus älteren
  Exporten im selben Ordner werden übersprungen und nicht als Dokumente
  importiert (außer die `index.csv` des Ordners führt sie auf: dann sind es
  exportierte Dokumente und kommen als solche zurück). Versionen vor 1.63.0 sehen in einem solchen Elternordner nur die
  Unterordner; wählen Sie dann stattdessen einen Export-Unterordner.
- **Teilen** — **Teilen…** (im Detailbereich eines Dokuments oder unter
  Mehr ▾ für eine Auswahl) übergibt die Dateien an das Teilen-Menü des
  Systems — Mail, Nachrichten, AirDrop oder jede andere App, die es
  anbietet —, benannt wie exportierte Kopien und bei PDFs mit denselben
  Angaben. Die Dateien werden zuerst gelesen, dann klicken Sie auf
  **Teilen**. In einem Browser, der keine Dateien teilen kann, bietet der
  Dialog stattdessen den Export und eine vorbereitete E-Mail mit der Liste
  der Dokumente an, an die Sie die Dateien selbst anhängen.
- **Tastenkürzel** — **?** zeigt die Liste. J/K (oder ↓/↑) wechseln
  zwischen Dokumenten, E bearbeitet, D markiert das aktuelle als fertig und
  springt zum nächsten, Enter öffnet die Datei; im Bearbeitungsformular
  speichert Strg/⌘+Enter, Strg/⌘+Umschalt+Enter ist „Speichern & fertig“ —
  praktisch zum Abarbeiten der Prüfliste.
- **Papierkorb** — „Delete“ bei einem Dokument zerstört nichts wirklich; es
  verschiebt das Dokument nur in den „🗑 Waste bin“ (aus der Symbolleiste),
  wo es bleibt, bis Sie auf „Restore“ klicken — es gibt nirgendwo eine
  Funktion zum Leeren des Papierkorbs, sodass nichts, was Sie löschen, je
  wirklich verschwindet. Ein gelöschtes Dokument ist überall sonst
  ausgeblendet, auch in der Haupttabelle mit aktiviertem „Show archived“
  und in der Prüfliste, und seine Detailansicht bietet bis dahin nur
  „Restore“ an. Dateien auf der Festplatte, Vorschaubilder und die
  `.txt`-Begleitdatei werden in beide Richtungen nie angefasst.
- **Reports** — eine 4. Navigationsansicht, die Ihre Dokumente nach Category, Type,
  People, Tags oder benutzerdefinierten Feldern summiert, gruppiert nach Währung,
  damit Beträge in verschiedenen Währungen nie zusammengezählt werden, mit
  einem Datumsbereichsfilter und einem druckfreundlichen Layout für
  Steuererklärung oder Spesenerstattung. Ein Klick auf eine Zeile —
  auch auf die Gesamtsumme einer Währung — zeigt die dahinterstehenden
  Dokumente in der normalen Tabelle, mit einem Link „← Back to Reports"
  zurück. Jede Währung bekommt außerdem neben der Tabelle ein
  Tortendiagramm ihrer Summen, für das die Tabelle als Legende dient (die
  7 größten Werte haben eine eigene Farbe, der Rest teilt sich „Sonstige“);
  ein Klick auf ein Segment wirkt wie ein Klick auf die Zeile. Negative
  Summen fehlen im Diagramm, und eine Aufschlüsselung nach People oder
  Tags hat keins, weil ein Dokument dort für jeden Namen einmal zählt.
- **Collections** — organisieren Sie Dokumente in Ihren eigenen benannten Gruppierungen, erreichbar über einen erweiterbaren Collections-Bereich in der Navigation. Manuelle Collections sind handgewählte Listen (wählen Sie Dokumente in der Tabelle aus, um sie stapelweise einer Collection hinzuzufügen, zu archivieren, zu löschen oder zur Überprüfung zu kennzeichnen, oder fügen Sie sie einzeln aus der Detailansicht eines Dokuments hinzu, oder ziehen Sie Zeilen bzw. Kacheln auf eine manuelle Collection in der Navigation — eine angehakte Zeile nimmt die ganze Auswahl mit); Smart Collections sind Live-Views, die durch Regeln festgelegt werden — *Feld, Bedingung, Wert*, wobei alle oder mindestens eine erfüllt sein müssen — und automatisch auch neu hinzugekommene Dokumente erfassen. Legen Sie eine von Grund auf an (Werkzeuge → Collections verwalten → **+ Neue Smart Collection**) oder speichern Sie die aktuellen Filter der Werkzeugleiste mit **☆ Als Smart Collection speichern**; in beiden Fällen lässt sie sich später mit **Regeln bearbeiten…** ändern. Collections lassen sich in Ordnern gruppieren (Werkzeuge → Collections verwalten → **+ Neuer Ordner**, dann pro Collection einen Ordner wählen); jeder Ordner lässt sich in der Navigation auf- und zuklappen, und beim Löschen eines Ordners bleiben seine Collections erhalten. Regeln gibt es für Text (ist, enthält, …), Tags und Personen (enthält), Zahlen wie den Betrag (mindestens, höchstens, zwischen), Kontrollkästchen, den Status archiviert/in Prüfung, leer/nicht leer und Datumsangaben — auch relative wie *in den letzten 30 Tagen*, *diesen Monat* oder *letztes Jahr*, die jeden Tag neu ausgewertet werden.
- **Spotlight-/Finder-Suche** — jedes erfasste Dokument bekommt zusätzlich
  eine einfache `.txt`-Begleitdatei (Sidecar-Datei) daneben (Titel,
  Kategorie, Tags, Notizen, OCR-Text, Werte der benutzerdefinierten
  Felder), damit die in macOS eingebaute Dateisuche auch nach Feldern
  finden kann, die sonst nur innerhalb von `library.sqlite` existieren.
  Ein Dokument, das selbst eine `.txt` ist, bekommt keine: Seine eigene
  Datei heißt schon so.
  Das ist keine echte Spotlight-*Integration* (aus einem Browser heraus
  nicht möglich — siehe Einschränkungen unten), sondern lediglich eine
  ganz gewöhnliche Textdatei, die wie jede andere mitindiziert wird.
- **Vollständig generische benutzerdefinierte Felder** — Text-, Zahlen-,
  Datums-, Checkbox- und Personen-Felder (Organisation, Jahr, Datum von,
  Bezahlt, Erstattungsfähig, Autor, Mitwirkende — was auch immer Ihre
  Bibliothek nutzt) werden alle auf dieselbe Weise abgebildet, aus
  Mariners eigenen Felddefinitionen und Werten übernommen. Kein fest
  vorgegebener Satz an Feldern. Ein Feld vom Typ „Person" funktioniert wie
  Personen selbst (siehe „Verschlagworten & organisieren" unten):
  kommagetrennt, ein Dokument kann sich über dieses Feld auf mehr als eine
  Person beziehen, und jedes Personen-Feld greift auf dieselbe zugrunde
  liegende Namensliste zu — ein bei Autor eingetragener Name wird also
  genauso automatisch vervollständigt und durchsucht wie einer bei
  Personen.
- **Erinnerungen** — geben Sie einem benutzerdefinierten Feld den Typ
  `Reminder` (neben Text/Number/Date/Checkbox/Person), um es in eine
  Fälligkeitsquelle zu verwandeln — Verlängerungsdatum, Garantieablauf,
  Prüftermin, was auch immer Sie brauchen; ein Dokument kann mehr als eins
  davon tragen. Dossiary prüft Fälliges beim Öffnen einer Bibliothek und
  jederzeit auf Wunsch über den Button „🔔 Check reminders" in der
  Symbolleiste, listet Fälliges oder Überfälliges auf (das dringendste
  zuerst) und bietet pro Zeile ein Zurückstellen an — 1 Woche, 1 Monat, 3
  Monate oder ein frei wählbares Datum — für alles, worum Sie sich noch
  nicht kümmern möchten; eine zurückgestellte Erinnerung taucht von selbst
  wieder auf, sobald die Frist verstrichen ist, ohne dass Sie sie manuell
  reaktivieren müssten. „Dismiss" beendet die Erinnerungen für dieses
  Feld an diesem Dokument dauerhaft (reaktivierbar im Bearbeiten-Formular),
  „Delete" löscht das Erinnerungsdatum selbst. Dies wird nur auf Anfrage
  geprüft — siehe Einschränkungen unten.
- **Schnelle „Add reminder"** — per Rechtsklick auf ein Dokument (oder über
  dessen Detailansicht) eine Erinnerung mit einem Klick setzen, ganz ohne
  vorher ein Feld einzurichten: Heute, Morgen, Nächste Woche oder ein
  frei wählbares Datum. Dahinter steckt derselbe `Reminder`-Feldtyp, nur
  über ein einziges, reserviertes Feld, das beim ersten Gebrauch
  automatisch angelegt wird.
- **Verschlagworten & organisieren** — Kategorie, Unterkategorie,
  Dokumenttyp, Zahlungsmethode, Betrag, Datum, Notizen, Personen,
  benutzerdefinierte Felder und freie Tags pro Dokument — ein Dokument
  kann sich auf mehr als eine Person beziehen und ist genauso filterbar
  wie über Tags
- **Originale öffnen** — ein Klick öffnet die eigentliche Datei direkt von
  der Festplatte
- **Dateipfade in der Detailansicht** — eine Zeile „File" (und „Original"
  für die unveränderte Kopie der Datei, wie sie hinzugefügt wurde — bei
  fast jedem erfassten oder über die Inbox hinzugefügten Dokument
  vorhanden) zeigt den Pfad relativ zu Ihrem Bibliotheksordner, damit Sie die
  Datei selbst im Finder (macOS), im Explorer (Windows) oder Ihrem
  Dateimanager (Linux) finden können. Browser haben keine Möglichkeit,
  eine Datei direkt im Dateimanager des Betriebssystems anzuzeigen oder
  ihren absoluten Pfad offenzulegen — das ist so nah, wie die App
  herankommt. Jede Zeile zeigt außerdem die Größe der Datei (z. B.
  `· 2,4 MB`), sodass Sie ein durchsuchbares PDF mit seinem Original
  vergleichen können, oder „fehlt", wenn die Datei nicht gefunden wird.
- **Detailbereich und Kontextmenü** — ein Klick auf eine Zeile zeigt deren
  Details und Aktionen (Datei öffnen, Edit, Archive, Flag for review, Add
  to collection, Delete, ...) in einem Seitenbereich neben der Tabelle;
  über die Symbolleiste lässt er sich einklappen, um der Tabelle mehr
  Breite zu geben. Ein Rechtsklick auf eine Zeile bietet dieselben
  Aktionen als Kontextmenü, ein Doppelklick öffnet die Datei.
- **Bearbeiten** — ein Dokument auswählen, dann „Edit“, um dessen
  Metadaten nachträglich zu ändern (Titel, Kategorie, Unterkategorie, Typ,
  Zahlungsmethode, Betrag, Datum, Personen, Tags, Werte benutzerdefinierter
  Felder, Notizen, OCR-Text). Dabei wird ausschließlich `library.sqlite`
  verändert — die zugrunde liegende Datei auf der Festplatte wird nie
  angefasst oder ersetzt.
- **Stapelbearbeitung** — mehrere Zeilen ankreuzen und in der
  Stapelaktionsleiste auf „Edit" klicken (oder Rechtsklick auf eine
  angekreuzte Zeile), um Felder für alle auf einmal zu setzen. Geschrieben
  werden nur Felder, bei denen „Apply to all" angehakt ist; Tags und
  Personenfelder können wahlweise ergänzt oder ersetzt werden. Ein Hinweis
  warnt, wenn die ausgewählten Dokumente bei einem Feld, das Sie
  überschreiben wollen, derzeit unterschiedliche Werte haben.
- **Library check** — „🛠 Tools → 🔍 Library check" sucht Probleme in
  der ganzen Bibliothek: exakt doppelte Dateien (per Inhalts-Hash) und
  wahrscheinliche Duplikate (gleicher Titel und gleiches
  Datum), Dokumente, deren Datei oder Original auf der Festplatte fehlt
  (mit einem Button „Re-link…", um die Datei neu auszuwählen), Tags oder
  Personen, die kein Dokument mehr verwendet, sowie benutzerdefinierte
  Felder, für die kein Dokument einen Wert hat — mit Hinweis, wenn eines
  noch für einen Dokumenttyp eingerichtet ist oder nur von Dokumenten im
  Papierkorb verwendet wird (jeweils löschbar nach Bestätigung; beim
  Löschen eines Felds verschwinden auch seine Einrichtung pro Typ, seine
  Beschreibung und jeder Smart-Collection-Filter darauf). Außerdem listet
  er unter „Dateien ohne Dokument“ die Dateien in `files/` auf, die kein
  Dokument verwendet (ohne die in der letzten Stunde geänderten). Jede
  lässt sich öffnen, als neues Dokument hinzufügen (außer einer `.txt`,
  meist die Suchdatei eines Dokuments, das es nicht mehr gibt) oder
  entfernen, einzeln oder alle zusammen; entfernte Dateien landen im
  versteckten Ordner `.removed` der Bibliothek.
  Ein Klick auf ein Dokument in einer Duplikatgruppe zeigt
  nur diese Gruppe in der Tabelle, sodass Sie die Kopien vergleichen und
  die überzähligen archivieren oder löschen können, mit einem Link zurück
  zur Bibliotheksprüfung. Ist eine Gruppe doch kein echtes Duplikat,
  setzen Sie das Häkchen „Not a duplicate": Sie bleibt in der Liste,
  markiert und abgeblendet, unterhalb der noch offenen Gruppen (und
  erscheint wieder unmarkiert, falls später ein weiteres Dokument
  hinzukommt). Der erste Durchlauf muss jede Datei einmal
  lesen, um ihren Fingerabdruck zu berechnen — bei einer großen oder per
  Cloud synchronisierten Bibliothek (iCloud-Drive-Dateien müssen evtl.
  erst geladen werden) kann das dauern; er liest mehrere Dateien
  gleichzeitig, speichert den Fortschritt laufend und hat einen
  Stopp-Button, sodass die nächste Bibliotheksprüfung einfach dort
  weitermacht. Beim Erfassen warnt Dossiary außerdem, wenn die gewählte
  Datei schon in der Bibliothek ist, und Inbox/Drag & Drop überspringen
  exakte Duplikate mit einem Hinweis in der Statuszeile.
- **Storage stats** — „🛠 Tools → 💾 Storage stats"
  zeigt, wie viel Speicherplatz der Bibliotheksordner belegt: Dokumente
  (aufgeteilt in aktive Dateien, aufbewahrte Originale und nicht
  zugeordnete Dateien, auf die kein Dokument verweist), Vorschaubilder,
  Inbox und die Datenbank selbst. Nur zur Ansicht; nichts wird verändert.
- **Dossiary Sync** — „🛠 Tools → 🔗 Dossiary Sync…“ verbindet Dossiary
  einmal mit [Dossiary Sync](https://github.com/AarneAarebye/dossiary-sync)
  auf diesem Mac (er zeigt dazu einen Code in einer Mitteilung; angesprochen
  wird nur `127.0.0.1`), damit die Seite eine synchronisierte Bibliothek,
  solange sie geöffnet ist, mit Dossiary Sync abgleicht: Sie übernimmt
  neuere Versionen, ihre eigenen Speichervorgänge schieben die Basis weiter,
  und ein Löschen an anderer Stelle wird bemerkt.
  Während die erste Version einer geteilten Bibliothek auf den Pi
  hochgeladen wird, zeigt die Statuszeile „Wird auf den Pi hochgeladen…
  m:ss“ mit der bisherigen Dauer, meldet, wenn der Pi nicht erreichbar ist
  oder das Hochladen ein Problem hat, und sagt, wann es fertig ist.
- **Neue Scans** — ist Dossiary Sync 0.46.0 verbunden, sieht der Admin des
  Hubs Scans, die ohne Computer am Hub gemacht wurden: Eine Zeile über den
  Dokumenten (und auf dem Startbildschirm) nennt ihre Zahl. „Anzeigen“ listet
  sie mit ihren Seiten auf; jeder Scan wird zur geöffneten Bibliothek
  hinzugefügt, wo er im Posteingang wartet, oder gelöscht (der Hub
  behält ihn 30 Tage lang).
- **Aufgeräumte Symbolleiste** — die Symbolleiste enthält, was Sie
  täglich brauchen (Check inbox, Check reminders, Scan, Add document,
  Details, Columns); Gelegentliches — Manage fields, Manage collections,
  Library check und Storage stats — steckt im Dropdown „🛠 Tools“
  daneben. „⇄ Switch library“ steht direkt neben dem Namen der geöffneten
  Bibliothek in der Kopfzeile; es führt zurück zum Startbildschirm, wo Sie
  eine zuletzt geöffnete Bibliothek wählen oder einen anderen Ordner
  öffnen. Buttons, die Sie nie nutzen (etwa ohne Scanner), lassen sich
  über „🛠 Werkzeuge → 👁 Werkzeugleisten-Buttons…“ ausblenden; die Wahl
  wird je Bibliothek gespeichert, „Dokument hinzufügen“ und „Werkzeuge“
  bleiben immer.
- **Konfigurierbare Spalten & Filter** — über den Schalter „⚙ Columns“ in
  der Symbolleiste lassen sich Tabellenspalten ein-/ausblenden (Kategorie,
  Typ, Zahlungsmethode, Personen, Datum, Hinzugefügt am, Betrag, Tags und
  Dateityp — die Dateiendung wie PDF oder JPG, ausgeblendet, bis man sie
  einschaltet); jede
  Spalte, die Filterung unterstützt, blendet dabei gleichzeitig ihr
  passendes Filter-Dropdown ein oder aus. Die Auswahl wird in
  `library.sqlite` selbst gespeichert und reist damit mit dem
  Bibliotheksordner mit, statt an einen Browser oder ein Gerät gebunden zu
  sein. Jedes benutzerdefinierte Feld, das als Spalte markiert ist, erhält
  hier ebenfalls sein eigenes Filter-Dropdown, genau wie die eingebauten
  Felder.
- **Die Tabellenkopfzeile bleibt beim Scrollen sichtbar** — nützlich,
  sobald eine Bibliothek genug Dokumente enthält, dass die Liste wirklich
  scrollt. Die Dokumentliste selbst ist ein begrenzter, unabhängig
  scrollender Bereich (nicht die ganze Seite), sodass die Spaltenköpfe
  (und die Möglichkeit, durch Klicken zu sortieren) immer erreichbar
  bleiben, egal wie weit unten in der Liste man sich befindet.
- **Dokumentvorschauen** — jedes Dokument kann in seiner Detailansicht ein
  kleines Vorschaubild anzeigen. Migrierte Dokumente erhalten Mariners
  eigenes Vorschaubild, direkt von `migrate_to_new_library.py` übernommen.
  Neu erfasste Dokumente bekommen automatisch eines erzeugt (ein Bild wird
  direkt verkleinert; bei einem PDF wird die erste Seite über
  [pdf.js](https://mozilla.github.io/pdf.js/) gerendert; bei einem RTF wird
  die erste Seite über [rtf.js](https://github.com/tbluemel/rtf.js)
  gezeichnet; ein EPUB zeigt sein Titelbild, wenn es eines hat). Ein Schalter
  „Generate preview“ / „Regenerate preview“ in der Detailansicht erlaubt
  es, für jedes Dokument ohne Vorschau eine zu erzeugen, oder eine
  bestehende zu erneuern.
- **Dynamische Felder pro Dokumenttyp** — Erfassungs-/Bearbeitungsformulare
  zeigen nur die benutzerdefinierten Felder (und Personen), die für den
  jeweils gewählten Dokumenttyp konfiguriert sind, in der konfigurierten
  Reihenfolge — genau wie Mariner Paperless selbst entschieden hat, welche
  Felder pro Typ angezeigt werden. Ein nicht konfigurierter Dokumenttyp
  (ein brandneuer Typ, oder eine Bibliothek, in der das nie erfasst wurde)
  zeigt gar keine benutzerdefinierten Felder — genau wie bei Mariner
  müssen Felder einem Typ erst ausdrücklich zugewiesen werden, bevor sie
  erscheinen.
- **Das Datum wird beim Erfassen standardmäßig auf heute gesetzt** — das
  ist bei einem frisch eingegangenen Dokument richtig, bei der
  Nacherfassung älterer Post aber falsch, deshalb ist es optisch
  gekennzeichnet (bernsteinfarben, mit einem „bitte prüfen“-Hinweis), bis
  Sie das Feld tatsächlich anfassen — so gibt sich eine ungeprüfte
  Vermutung nicht stillschweigend als echter Wert aus.
- **Lösch-Button bei jedem Datalist-Feld, plus Betrag und Währung** — ein
  kleines „✕“ bei Kategorie, Unterkategorie, Dokumenttyp, Zahlungsmethode,
  Personen, Tags, Betrag und Währung, sowohl im Erfassungs- als auch im
  Bearbeitungsformular, leert das jeweilige Feld und setzt den Fokus
  wieder dorthin — bei den Datalist-gestützten Feldern klappt dabei die
  vollständige Liste vorhandener Werte wieder auf, statt weiter auf das
  bereits Eingetippte gefiltert zu bleiben, praktisch, wenn Sie einen
  anderen Wert aus der Liste wählen statt neu tippen möchten.
- **Ein bestehendes Dokument durchsuchbar machen** — der
  Bearbeiten-Dialog hat einen eigenen „Durchsuchbar machen“-Button. Bei
  einem noch nicht durchsuchbaren Dokument stellt er Dossiarys eigene OCR
  im Hintergrund in die Warteschlange (wie der Ausweg bei Scans; Text und
  durchsuchbares PDF erscheinen im Dokument, sobald sie fertig sind, bis
  dahin ist das OCR-Textfeld gesperrt). Bei einem Dokument, das schon eine
  Textebene hat, liest er den Text einfach aus der gespeicherten Datei in
  das OCR-Textfeld, wobei jede PDF-Seite zunächst in ein Bild gerendert wird.
- **Der Dokumenttyp ist auffällig platziert, nahe am Anfang beider
  Formulare** — da er das eine Feld ist, das bestimmt, ob Organisation,
  Personen oder überhaupt benutzerdefinierte Felder erscheinen (siehe
  „Dynamische Felder pro Dokumenttyp“), ist er bewusst nicht einfach nur
  irgendein Feld in der Mitte des Formulars. Erst diesen wählen, dann
  spiegelt alles darunter diese Wahl wider.
- **Feldeinstellungen** — „🛠 Tools → ⚙ Manage fields“ öffnet einen
  Dialog zur Verwaltung, welche Felder pro Dokumenttyp angezeigt werden
  (und in welcher Reihenfolge), dazu ein Standard-Dokumenttyp und eine
  Standardwährung, die das Erfassungsformular vorausfüllen (siehe „Betrag
  hat ein verknüpftes Währungsfeld“ unten), sowie zwei Kontrollkästchen
  pro Feld — **Column** und **Autocomplete** (siehe unten) — verfügbar
  für jedes echte benutzerdefinierte Feld. Entspricht Mariner Paperless'
  eigenem Bildschirm für Dokumenttypen/Felder/Anzeigefelder: links einen
  Typ wählen, in der mittleren Spalte Felder dazu hinzufügen, rechts
  umsortieren oder entfernen — Änderungen werden sofort gespeichert. Die
  Typenliste enthält die bereits genutzten Dokumenttypen (ein brandneuer
  Typ entsteht durch Eintippen im Erfassungs-/Bearbeitungsformular, nicht
  in diesem Dialog). Ein Typ, den kein Dokument verwendet, für den aber
  noch Felder eingerichtet sind, bekommt unter der Liste die Schaltfläche
  **Feldeinrichtung entfernen**, die ihn von der Liste nimmt (Felder und
  Werte bleiben); das Entfernen seines letzten Felds wirkt genauso. Für
  einen gerade eingetippten Typ gibt es unter dem
  Dokumenttyp im Formular **Felder für diesen Typ einrichten…**: Der Link
  öffnet diesen Dialog über dem Formular, mit diesem Typ ausgewählt; nach
  dem Schließen ist man zurück im Formular, mit den neuen Feldern und
  allem, was schon eingetippt war. Außerdem beschränkt sich der Dialog auf
  das Ein-/Ausblenden bzw. Umsortieren *bestehender* benutzerdefinierter
  Felder — neue werden hier nicht von
  Grund auf erstellt (siehe unten, wo das stattdessen geschieht). Jedes
  benutzerdefinierte Feld lässt sich über den ✎-Button in der
  Feldbeschreibungsliste des Dialogs **umbenennen** — seine Werte, die
  Einrichtung pro Typ, die Beschreibung und Smart-Collection-Filter darauf
  folgen dem neuen Namen. People, Amount, Currency, Payment method und
  Reminder lassen sich nicht umbenennen, da die App auf diese Namen
  angewiesen ist.
  **Zahlungsmethode ist ein ganz gewöhnliches benutzerdefiniertes Feld**
  — obwohl es in Mariner selbst ein verpflichtendes, immer vorhandenes
  Feld war, gibt es für ein allgemeines Werkzeug keinen Grund, es als
  fest einprogrammierten Sonderfall zu behandeln; es ist einfach eine
  weitere Zeile in der Feldliste: pro Dokumenttyp ein-/ausblendbar,
  umsortierbar und (siehe unten) genau wie alles andere spalten-/
  filter-/autocomplete-fähig. Betrag behält eine kleine, bewusste
  Ausnahme — siehe „Betrag hat ein verknüpftes Währungsfeld“. Ein Dokument
  in einen Typ umzuklassifizieren, für den ein Feld nicht konfiguriert
  ist, verwirft nie den bereits gespeicherten Wert — er wird nur nicht
  angezeigt, bis Sie entweder das Feld für diesen Typ wieder hinzufügen
  oder erneut umklassifizieren. Die Kopfzeile der Detailansicht
  berücksichtigt das ebenfalls: Zahlungsmethode und Betrag erscheinen dort
  nur, wenn ein Dokument tatsächlich einen Wert dafür hat, statt immer
  einen leeren Platzhalter anzuzeigen.
- **Jedes benutzerdefinierte Feld kann zu einer Tabellenspalte,
  einem Filter und Autocomplete werden** — zwei Kontrollkästchen neben
  jedem Feld in der Feldliste der Feldeinstellungen (Personen behält
  stattdessen seine eigene, fest eingebaute Spalte). Ein Feld vom Typ
  Person wie Autor zeigt seine Namen als Pills, und sein Filter findet
  jedes Dokument, das den gewählten Namen enthält; Autocomplete gibt es
  nur für Textfelder. **Column** fügt eine
  sortierbare Tabellenspalte hinzu (auf die Kopfzeile klicken zum
  Sortieren, bei Zahlenfeldern numerisch) und, bei Text-/Checkbox-/Personen-Feldern,
  ein Filter-Dropdown in der Symbolleiste, gebildet aus den tatsächlichen,
  in Ihrer Bibliothek vorkommenden Werten — Zahlen-/Datumsfelder bekommen
  die Spalte ohne Filter-Dropdown, genau wie es bei den eingebauten
  Spalten Datum und Betrag bereits funktioniert, da ein Dropdown mit jeder
  einzelnen Zahl oder jedem Datum nicht sinnvoll wäre. **Autocomplete**
  (nur Textfelder) schlägt beim Tippen bereits verwendete Werte vor —
  derselbe Mechanismus, den auch Zahlungsmethode inzwischen nutzt. Beide
  sind bei einem neu erstellten Feld zunächst deaktiviert, damit ein
  frisches benutzerdefiniertes Feld die Tabelle oder Symbolleiste nicht
  überfüllt, bevor Sie entscheiden, dass es dort sichtbar sein soll.
- **Jedes Feld kann eine kurze Beschreibung erhalten** — der Bereich
  „Feldbeschreibungen" in den Feldeinstellungen listet jedes Feld auf,
  eingebaute (Kategorie, Unterkategorie, Dokumenttyp, Datum, Tags) wie
  benutzerdefinierte gleichermaßen, jeweils mit eigenem optionalem Text.
  Nützlich für ein Feld, dessen Name allein nicht genug aussagt — etwa um
  klarzustellen, dass „Organization" auch den Namen einer Person enthalten
  kann, nicht nur den einer Firma. Einmal gesetzt, erscheint sie als
  kleiner Hinweistext unter der Feldbeschriftung sowohl im Erfassungs- als
  auch im Bearbeitungsformular; ein Feld ohne gesetzten Text zeigt gar
  keinen Hinweis. Dokumenttyp ist das einzige Feld, das bereits einen
  eigenen eingebauten Hinweis hatte („Nicht in der Liste? Einfach einen
  neuen Typ eintippen — er wird angelegt.") — wird dort zusätzlich eine
  Beschreibung gesetzt, erscheinen beide gestapelt, statt den
  ursprünglichen zu ersetzen.
- **Ein benutzerdefiniertes Feld direkt aus dem Erfassungs-/
  Bearbeitungsformular anlegen** — ein Schalter „+ Add a custom field“
  unterhalb der benutzerdefinierten Felder, verborgen, bis ein
  Dokumenttyp eingetragen ist (ein Feld muss immer zu *irgendeinem* Typ
  gehören). Namen und Typ wählen (Text/Zahl/Datum/Checkbox/Person — keine
  Währungsoption; für einen Geldbetrag stattdessen das eingebaute
  Betrags-Feld verwenden, worauf das Formular hinweist), und es wird
  sofort erstellt und im gerade bearbeiteten Dokument angezeigt — kein
  Umweg über die Feldeinstellungen nötig, und dafür auch kein vorab
  angelegter Dokumenttyp erforderlich, was wichtig ist für eine
  Bibliothek, die noch nie ein benutzerdefiniertes Feld hatte (nichts aus
  Mariner übernommen, noch nichts angelegt). Ein Feld auf diesem Weg
  hinzuzufügen stört nie etwas bereits in *andere* Felder des Dokuments
  Eingetragenes — ein reales Risiko, das bewusst von vornherein vermieden
  wurde, nicht nur nachträglich getestet; eine naive Umsetzung, die
  einfach den gesamten Bereich der benutzerdefinierten Felder neu
  gerendert hätte, hätte stillschweigend bereits Ausgefülltes verworfen.
  Ein bereits verwendeter Name wird abgelehnt, statt ihn stillschweigend
  an den aktuellen Typ anzuhängen oder zu duplizieren — dafür stattdessen
  die Feldeinstellungen verwenden (die ohnehin jedes bestehende Feld
  auflisten).
- **Betrag hat ein verknüpftes Währungsfeld** — beide sind inzwischen
  technisch ganz gewöhnliche benutzerdefinierte Felder (ihre Eingabefelder
  in Erfassung/Bearbeitung sind zwei normale, unabhängig platzierte
  Felder, jedes mit eigenem Lösch-Button). Betrag allein behält eine
  bewusste Ausnahme vom sonst vollständig generischen System: Es bekommt
  keine Column-/Autocomplete-Kontrollkästchen in den Feldeinstellungen, und
  seine *Tabellenspalte und Zeile in der Detailansicht* bleiben immer mit
  der Währung zu einer Anzeige „123.45 EUR“ zusammengefasst (Betrag, dann
  Währung, immer in dieser Reihenfolge) statt eine eigene Spalte zu werden
  — das Sortieren dieser zusammengefassten Betrags-Spalte sortiert nur nach
  der reinen Zahl, und es gibt keine Währungsumrechnung, da dies eine
  persönliche Dokumentenablage ist, kein Buchhaltungsprogramm. **Währung
  selbst ist ein ganz gewöhnliches benutzerdefiniertes Feld, genau wie
  Zahlungsmethode** — sie bekommt ihre eigene, optionale Tabellenspalte,
  ein Filter-Dropdown in der Symbolleiste (mit jeder tatsächlich in Ihrer
  Bibliothek verwendeten Währung, plus „— Nicht gesetzt —“) und
  Autocomplete, über die Column-/Autocomplete-Kontrollkästchen der
  Feldeinstellungen ein-/ausschaltbar wie bei jedem anderen Textfeld —
  völlig unabhängig von der oben beschriebenen zusammengefassten
  Betrag/Währung-Anzeige, die unverändert weiterfunktioniert, egal ob die
  eigene Spalte der Währung gerade eingeblendet ist oder nicht. Das
  Autocomplete der Währung schöpft aus bereits in der Bibliothek
  verwendeten Währungen statt aus einem festen Dropdown, da echte Dokumente
  Symbole wie „€“/„$“ und Codes wie „EUR“/„USD“ mischen und freier Text es
  unmöglich macht zu wissen, ob ein Wert als vorangestelltes Symbol oder
  nachgestellter Code gemeint ist. Eine **Standardwährung**, einmalig in den
  Feldeinstellungen festgelegt, ist optional und standardmäßig nicht
  gesetzt — wenn konfiguriert, füllt sie das Währungsfeld neuer Erfassungen
  genauso vor wie das Datumsfeld auf heute vorausgefüllt wird: optisch als
  Vorschlag gekennzeichnet (bernsteinfarben, mit „bitte prüfen“-Hinweis),
  bis Sie das Feld tatsächlich anfassen. Es ist eine Einstellung pro
  Bibliothek, keine fest einprogrammierte Annahme, da Dossiary ein
  allgemeines, herunterladbares Einzeldatei-Werkzeug ist — eine feste
  Vorgabe wäre für jeden, dessen Bibliothek nicht in genau dieser Währung
  geführt wird, stillschweigend falsch. Auch beim Bearbeiten wird
  vorgeschlagen, allerdings nur bei einem Dokument, das bereits einen
  echten Betrag, aber keine gespeicherte Währung hat — etwa eines, das
  erfasst wurde, bevor je eine Standardwährung eingestellt war —, damit
  diese Lücke tatsächlich geschlossen werden kann, statt die Währung von
  Grund auf neu eintippen zu müssen. Jede andere leere Währung beim
  Bearbeiten (kein Betrag, oder ein Betrag von null) bleibt unangetastet:
  Das ist der echte, gespeicherte Zustand des Dokuments, kein Rateversuch.
- **Bearbeiten verbirgt nie Daten hinter einer Konfigurationsänderung** —
  wenn ein Dokument einen Wert in einem Feld hat, das für seinen
  aktuellen Typ nicht (mehr) konfiguriert ist — weil es umklassifiziert
  wurde, oder das Feld in den Feldeinstellungen aus diesem Typ entfernt
  wurde —, zeigt der Bearbeiten-Dialog ihn trotzdem an, angehängt nach
  den regulär konfigurierten Feldern und optisch markiert („Not shown for
  this document type“), sodass Sie immer die Möglichkeit haben, ihn zu
  prüfen, zu korrigieren oder zu löschen. Er erscheint nur dann nicht
  mehr, wenn er einmal gelöscht wurde, oder wenn Sie den Dokumenttyp auf
  etwas ändern, das ihn nicht enthält, und ihn dabei nicht anfassen.
- **Sieben Oberflächensprachen** — die gesamte Benutzeroberfläche
  (nicht nur OCR — siehe „Erfassen" oben) gibt es auf Englisch, Deutsch,
  Spanisch, Französisch, Chinesisch (vereinfacht), Chinesisch
  (traditionell) und Armenisch (Հայերեն), auswählbar über das Sprachmenü in der Fußzeile; sie startet
  passend zur Sprache Ihres Browsers und merkt sich danach Ihre Wahl.

## Erste Schritte

1. Öffnen Sie `dossiary.html` direkt in **Chrome oder Edge** (Doppelklick,
   oder in ein Browserfenster ziehen — nicht in einer eingebetteten
   Vorschau öffnen; Schreibzugriff auf Ordner erfordert eine echte
   Top-Level-Seite).
2. Klicken Sie auf **„Bibliothek öffnen oder anlegen…“** und wählen Sie einen Ordner.
   Enthält er bereits ein `library.sqlite` (z. B. aus einer Migration —
   siehe unten), öffnet er sich direkt mit Ihren vorhandenen Dokumenten.
   Andernfalls wird angeboten, dort eine neue Bibliothek anzulegen: Geben
   Sie einen Namen ein, und Dossiary legt im gewählten Ordner einen Ordner
   `<Name>.dossiary` an (dieselbe Benennung wie bei migrierten
   Bibliotheken) — oder klicken Sie auf **Diesen Ordner als Bibliothek
   verwenden**, um den gewählten Ordner selbst einzurichten. Die Endung
   `.dossiary` ist nur eine Namenskonvention: Eine Browser-App kann keinen
   Dateityp registrieren, der Ordner bleibt also ein gewöhnlicher Ordner,
   und jeder Ordner mit `library.sqlite` lässt sich so oder so öffnen.
   **Einrichtung übernehmen von** startet die neue Bibliothek mit den
   eigenen Feldern, Dokumenttypen samt Feldreihenfolge,
   Feldbeschreibungen, intelligenten Sammlungen und Einstellungen einer
   anderen Bibliothek (praktisch für eine Bibliothek pro Jahr) — gewählt
   aus den zuletzt geöffneten Bibliotheken oder einem beliebigen
   Bibliotheksordner, der dabei nur gelesen wird. Dokumente, Tags,
   Personen, manuelle Sammlungen und das Datum der letzten Sicherung
   werden nie übernommen.
3. Klicken Sie auf **„＋ Add document“**, um etwas Neues zu erfassen.

### Als App installieren (derzeit nicht verfügbar)

Chrome und Edge haben beide eine Funktion, die eine bereits geöffnete Seite
in etwas verwandelt, das wie eine native App aussieht und startet — mit
eigenem Symbol und eigenem Fenster, ohne Tabs oder Adressleiste. Das
funktionierte früher auch für eine Datei, die direkt von der Festplatte
geöffnet wurde, aber aktuelle Versionen beider Browser beschränken das auf
Seiten, die von einem echten `http://`/`https://`-Ursprung ausgeliefert
werden — öffnet man `dossiary.html` direkt (`file://...`), sind sowohl
**Create Shortcut…** (Chrome) als auch **Install this site as an app**
(Edge) ausgegraut, bestätigt in beiden Browsern. Das ist eine
Browser-seitige Einschränkung des `file://`-Protokolls selbst, kein Fehler
in dieser App und auch nicht durch ein Manifest zu beheben.

Die Datei direkt in einem normalen Browser-Tab zu öffnen funktioniert in
jedem Fall genau gleich — das war immer nur eine kosmetische Annehmlichkeit,
nie eine Voraussetzung. Wer den Look eines eigenen Fensters unbedingt haben
möchte, hat als einzige echte Umgehung die Möglichkeit, die Datei über
`http://` statt direkt zu öffnen (z. B. `python3 -m http.server` im
Bibliotheksordner ausführen und dann `http://localhost:8000/dossiary.html`
öffnen) — das führt aber genau den „braucht einen Server“-Schritt wieder
ein, den dieses Projekt eigentlich vermeiden soll, und wird hier deshalb
nicht standardmäßig empfohlen.

### Von einem anderen Werkzeug wechseln?

Wenn Sie von der eingestellten App Mariner Paperless kommen, finden Sie
die Konvertierungswerkzeuge und die einzelnen Schritte in
[MIGRATION.de.md](MIGRATION.de.md).

### scan_watch.py (Hilfsskript für überwachte Ordner)

Ein kleines eigenständiges Python-Skript (nur Standardbibliothek — kein
`pip install` nötig), das einen Ordner überwacht, in den Ihre
Scan-Software fertige Scans speichert (z. B. das eigene
„Speichern in Ordner“-Ziel von ScanSnap Home), und jede stabile Datei in
den `inbox/`-Ordner einer Dossiary-Bibliothek verschiebt, damit die
oben beschriebene Inbox-Funktion in der App sie aufgreifen kann:

```
python3 scan_watch.py --drop-folder ~/Scans --library ~/Documents/MyLibrary
```

Standardmäßig läuft es dauerhaft (prüft alle `--poll-interval` Sekunden,
Standard 2), oder einmalig mit `--once`. Eine Datei wird erst verschoben,
wenn sie `--settle-seconds` (Standard 2) lang nicht mehr verändert wurde,
damit ein noch geschriebener Scan nicht mitten im Schreibvorgang erfasst
wird.

Das Skript arbeitet bewusst ausschließlich auf Dateisystemebene — es
fasst `library.sqlite` selbst nie an, vergibt keine Dokument-IDs und
setzt keine Metadaten. Dossiary ist der einzige Schreibzugriff auf
`library.sqlite` (die gesamte Datenbank wird im Browser-Tab in den
Speicher geladen und nur bei einem expliziten Speichern wieder
zurückgeschrieben), sodass ein zweiter Prozess, der direkt Zeilen
einfügt, stillschweigend Arbeit verlieren könnte, je nachdem, welche
Seite zuletzt gespeichert hat. Dieses Skript auf „nur die Datei
verschieben“ zu beschränken, umgeht dieses Risiko vollständig und
bedeutet, dass niemals etwas ohne einen expliziten Klick innerhalb der
App selbst zu Ihrem Archiv hinzugefügt wird — ganz im Sinne von Dossiarys
eigenem Prinzip „keine stillschweigenden Schreibvorgänge“ (Dokumente
entstehen ausschließlich durch etwas, das Sie angeklickt haben, nicht
durch Daten, die von selbst auf der Festplatte auftauchen).

## Datenbankschema

```mermaid
erDiagram
  documents }o--o{ tags : "getaggt (document_tags)"
  documents }o--o{ people : "beteiligt (document_people, veraltet)"
  documents }o--o{ fields : "Werte benutzerdefinierter Felder (document_field_values)"
  documents }o--o{ fields : "Werte personenbezogener Felder (document_field_people)"
  documents }o--o{ people : "Werte personenbezogener Felder (document_field_people)"
  fields ||--o{ document_type_fields : "field_name entspricht fields.name (per Name, kein FK)"

  documents {
    int id PK
    string title
    string category
    string subcategory
    string document_type
    string payment_method
    float amount
    string currency
    string date
    string import_date
    string notes
    string ocr_text
    string ocr_language
    string file_path
    string original_file_path
    string created_at
    string source
    int source_legacy_id
    string thumbnail_path
    int archived
    int needs_review
    int deleted
    int searchable_pdf_built
  }
  tags {
    int id PK
    string name
  }
  people {
    int id PK
    string name
  }
  fields {
    int id PK
    string name
    string type
    int show_as_column
    int autocomplete
  }
  document_type_fields {
    string document_type
    string field_name
    int position
  }
```

`document_type_fields.document_type` und `documents.document_type` werden
über den reinen Textnamen abgeglichen, nicht über einen SQLite-Fremdschlüssel
— genau wie `category`/`subcategory`/`payment_method` bei `documents` selbst
speichert dieses Schema aufgelöste Namen direkt als `TEXT`, statt eigene
Nachschlagetabellen zu führen, sodass es keinen echten Fremdschlüssel mehr
gibt, gegen den man verweisen könnte. `document_field_people` ist eigentlich
eine dreiseitige Beziehung (Dokument × Feld × Person), oben der
Übersichtlichkeit halber als zwei separate binäre Linien dargestellt statt
als eigene Box. `document_people` ist veraltet — siehe unten. `settings`
wird hier nicht gezeigt, da es eine reine Schlüssel-Wert-Tabelle ohne
Beziehungen zu anderen Tabellen ist; siehe die eigene Beschreibung unten.

Das Diagramm oben ist ein relationaler Überblick; die vollständige,
spaltenweise Auflistung (Typen, Standardwerte und die Gründe hinter
veralteten/nullbaren Spalten) folgt:

```
documents
    id                  INTEGER PRIMARY KEY
    title               TEXT
    category            TEXT
    subcategory         TEXT     -- unabhängig von category, KEIN Kind davon (siehe Hinweis unten)
    document_type       TEXT
    payment_method      TEXT     -- VESTIGIAL -- siehe „fields“/„document_field_values“
    amount              REAL     -- unten. Wird nicht mehr gelesen oder geschrieben; bleibt
    currency            TEXT     -- (nie gelöscht) erhalten, damit alte Bytes nicht zerstört werden.
    date                TEXT     -- ISO 8601, das eigene Datum des Dokuments (z. B. Rechnungsdatum)
    import_date         TEXT     -- ISO 8601, wann das Dokument gescannt/erfasst/importiert wurde
                                  -- (bei migrierten Dokumenten stammt das aus Mariners eigenem
                                  -- Importdatum; bei erfassten Dokumenten entspricht es created_at)
    notes               TEXT
    ocr_text            TEXT
    ocr_language        TEXT     -- 'deu' / 'eng' / 'eng+deu' / NULL
    file_path           TEXT     -- relativ zur Bibliothekswurzel, z. B. "files/3_invoice.pdf"
    original_file_path  TEXT     -- relativ zur Bibliothekswurzel; jetzt bei jedem neuen
                                  -- Dokument gesetzt (Posteingang oder Erfassung), nicht
                                  -- mehr nur bei durchsuchbaren PDFs
    searchable_pdf_built INTEGER -- 0/1, Standard 0; ob Dossiarys eigene OCR+jsPDF-Pipeline
                                  -- die Datei erzeugt hat, die aktuell unter file_path liegt --
                                  -- allein das Vorhandensein von original_file_path bedeutet
                                  -- das nicht mehr
    created_at          TEXT     -- ISO 8601, wann der Datensatz angelegt wurde
    source              TEXT     -- 'migrated', 'captured' oder 'scan-inbox'
    source_legacy_id    INTEGER  -- nur zur Nachvollziehbarkeit, bei migrierten Dokumenten
    thumbnail_path      TEXT     -- relativ zur Bibliothekswurzel, nullable
    archived            INTEGER  -- 0/1, Standard 0; umkehrbare Markierung „nicht mehr
                                  -- benötigt“, in der Standardansicht ausgeblendet --
                                  -- siehe Funktionen oben
    needs_review        INTEGER  -- 0/1, Standard 0; Markierung „noch nicht geprüft“,
                                  -- erscheint in der Prüfliste statt in der Haupttabelle --
                                  -- siehe Funktionen oben
    deleted             INTEGER  -- 0/1, Standard 0; Soft-Delete-Markierung, nur über den
                                  -- Papierkorb erreichbar -- siehe Funktionen oben. Keine
                                  -- Datei/kein Vorschaubild/keine Begleitdatei wird je
                                  -- angefasst, und es gibt keine Funktion zum Leeren.

tags
    id    INTEGER PRIMARY KEY
    name  TEXT UNIQUE

document_tags
    document_id  INTEGER
    tag_id       INTEGER
    PRIMARY KEY (document_id, tag_id)

people
    id    INTEGER PRIMARY KEY
    name  TEXT UNIQUE

document_people
    document_id  INTEGER      -- VESTIGIAL -- siehe „fields“/„document_field_people“ unten.
    person_id    INTEGER      -- Wird nicht mehr gelesen oder geschrieben; bleibt (nie gelöscht)
    PRIMARY KEY (document_id, person_id)   -- erhalten, damit alte Bytes nicht zerstört werden.

settings
    key    TEXT PRIMARY KEY
    value  TEXT

fields
    id                INTEGER PRIMARY KEY
    name              TEXT UNIQUE
    type              TEXT      -- 'text', 'number', 'date', 'checkbox', 'person' oder 'reminder'
    show_as_column    INTEGER   -- 0/1; fügt eine sortierbare Tabellenspalte hinzu, und (nur bei
                                  -- text/checkbox) ein Filter-Dropdown in der Symbolleiste.
                                  -- Nicht verfügbar für Felder vom Typ 'person' (siehe unten).
    autocomplete      INTEGER   -- 0/1; nur bei text-Feldern -- schlägt beim Tippen bereits
                                  -- verwendete Werte vor

document_field_values
    document_id  INTEGER
    field_id     INTEGER
    value        TEXT     -- immer als Text gespeichert; wird beim Lesen anhand von fields.type interpretiert.
    PRIMARY KEY (document_id, field_id)   -- Nicht verwendet für Felder vom Typ 'person' -- siehe unten.

document_field_people
    document_id  INTEGER
    field_id     INTEGER  -- eine `fields`-Zeile vom Typ 'person' -- Personen, Autor, Mitwirkende, ...
    person_id    INTEGER
    PRIMARY KEY (document_id, field_id, person_id)

document_type_fields
    document_type  TEXT
    field_name     TEXT      -- ein Name aus `fields` -- schließt jetzt auch 'People' selbst ein,
                              -- nicht nur benutzerdefinierte Felder (siehe unten)
    position       INTEGER   -- Anzeigereihenfolge innerhalb dieses Dokumenttyps
    PRIMARY KEY (document_type, field_name)
```

`settings` ist eine kleine Schlüssel-Wert-Tabelle für App-Einstellungen,
die mit der Bibliothek mitreisen sollen statt im Browser-Speicher zu
liegen — aktuell `visible_columns` (ein JSON-Array, welche Tabellenspalten
und ihre passenden Filter angezeigt werden), `default_document_type`
(füllt das Dokumenttyp-Feld des Erfassungsformulars vor) und
`default_currency` (füllt das Währungsfeld neuer Erfassungen als
löschbaren Vorschlag vor — siehe Funktionen oben; standardmäßig nicht
gesetzt, da dies ein allgemeines Werkzeug ist, für das keine Währung für
alle richtig anzunehmen wäre).

**Benutzerdefinierte Felder sind vollständig generisch** (`fields` +
`document_field_values` für einwertige Typen, `fields` +
`document_field_people` für Felder vom Typ `person`) — Organisation, Jahr,
Datum von, Bezahlt, Zahlungsmethode, Betrag, Währung, Personen, Autor,
Mitwirkende, was auch immer Ihre Bibliothek tatsächlich nutzt. Jedes Feld
hat einen Typ (`text`/`number`/`date`/`checkbox`/`person`/`reminder`), der bestimmt,
wie es dargestellt und wie sein Wert interpretiert wird, plus die oben
beschriebenen Fähigkeits-Flags `show_as_column`/`autocomplete` (Personen
selbst behält stattdessen seine eigene feste Spalte und seinen Filter;
andere Felder vom Typ `person` bekommen Column, nie Autocomplete). Wird von `migrate_to_new_library.py` aus
Mariners eigenen Felddefinitionen und echten Werten für migrierte
Bibliotheken befüllt, sowie von zwei einmaligen, idempotenten Migrationen,
die bei jedem Öffnen einer Bibliothek laufen: `migrateSentinelFieldsToGeneric()`
für Zahlungsmethode/Betrag/Währung, und `migratePeopleToGenericField()`
für Personen selbst — beide befördern, was früher ein fest einprogrammierter
Sonderfall war (eigens dafür vorgesehene `documents`-Spalten beim einen,
die einzelne Tabelle `document_people` beim anderen), zu gewöhnlichen
`fields`-Zeilen, samt Übernahme jedes bereits unter der alten Form
gespeicherten Werts. Neue Felder, einschließlich neuer Felder vom Typ
`person`, lassen sich auch direkt aus den Erfassungs-/
Bearbeitungsformularen anlegen (Schalter „+ Add a custom field“) — siehe
Funktionen oben.

`document_type_fields` steuert das dynamische Feldverhalten der
Erfassungs-/Bearbeitungsformulare (siehe „Dynamische Felder pro
Dokumenttyp“ oben): Für einen in dieser Tabelle vorhandenen Dokumenttyp
werden nur die aufgeführten Felder angezeigt — Personen eingeschlossen,
da es hier jetzt ein ganz gewöhnlicher Feldname ist, kein Sonderfall mehr
—, in der angegebenen Reihenfolge. Ein in dieser Tabelle fehlender Typ
zeigt **überhaupt keine** benutzerdefinierten Felder — genau wie bei
Mariner müssen Felder einem Typ erst ausdrücklich zugewiesen werden,
bevor sie erscheinen. Wird von `migrate_to_new_library.py` befüllt, das
Mariners eigene Anzeigefeld-Konfiguration pro Typ dekodiert; dessen
`'People'`-Zeilen brauchten keine eigene Migration, als Personen zu einem
echten Feld wurde — die Spalte enthielt bereits genau diese Zeichenkette
und stimmt weiterhin unverändert überein.

Jedes Feld vom Typ `person` (Personen, Autor, Mitwirkende, ...)
funktioniert wie Tags: Ein Dokument kann sich über dieses Feld auf mehr
als eine Person beziehen (eine gemeinsame Rechnung, gemeinsame Autoren,
ein gemeinsamer Termin usw.), es handelt sich also um eine
Mehrfachbeziehung (`document_field_people`, sowohl nach Feld als auch
nach Dokument geschlüsselt), kein einzelner Textwert — und jedes
Personen-Feld greift auf dieselbe zugrunde liegende Tabelle `people` zu,
sodass ein bei Autor eingetragener Name genauso automatisch
vervollständigt und durchsucht wird wie einer bei Personen. Bei
migrierten Dokumenten wird Personen speziell aus Mariners
benutzerdefiniertem Feld „Person“ übernommen — das manchmal mehrere, mit
„&“ verbundene Namen enthielt (z. B. „Arne & Jana“) —, aufgeteilt in
einzelne Personen, damit die Suche nach einem Namen jedes Dokument
findet, an dem diese Person beteiligt ist, nicht nur solche, bei denen
sie der *einzige* Name ist. Dieses Aufteilen bei „&“ geschah historisch
nur einmal, in `migrate_to_new_library.py`s eigenem Migrationsschritt —
innerhalb der App selbst hat jedes Personen-Feld schon immer nur
kommagetrennte Eingabe verwendet.

`subcategory` ist trotz des Namens **nicht** unter `category`
verschachtelt — so war es schon in Mariners eigenem Schema (kein
Fremdschlüssel zwischen den beiden Tabellen), und das zeigt sich auch in
den echten Daten: Derselbe Unterkategorie-Name taucht bei verschiedenen
Dokumenten unter verschiedenen Kategorien auf (z. B. erscheint „Dentist“
sowohl unter „Medical“ als auch unter „Health“). Es wird unverändert
übernommen: ein zweites, unabhängiges Klassifizierungsfeld.

Anders als bei Personen werden **die meisten benutzerdefinierten Felder
nicht bei „&“ aufgeteilt.** Person ist in der Praxis wirklich
mehrwertig („Arne & Jana“ bedeutet zwei Personen); die meisten anderen
Felder sind es nicht — ein echter „Organisation“-Wert kann legitim ein
„&“ als Teil eines einzigen Namens enthalten (z. B. „Dres. Ernestus & Cop,
Sandhausen“, eine deutsche Arztpraxis-Partnerschaft; „Stadtwerke
Walldorf GmbH & Co. KG“), und ein Aufteilen daran würde den Namen
verfälschen, statt tatsächlich getrennte Werte zu trennen.

## Einschränkungen

- **Keine echte Spotlight-/Core-Spotlight-Integration.** Eine
  browserbasierte App hat keinen Zugriff auf `CSSearchableIndex` oder die
  Möglichkeit, einen Spotlight-Importer zu registrieren — beides
  erfordert nativen, auf Systemebene installierten Code. Die
  `.txt`-Begleitdateien profitieren *indirekt* von Spotlight (da Spotlight
  den Inhalt jeder einfachen Textdatei indiziert), aber das ist ein
  Workaround, keine echte Integration, und es deckt keine PDFs ohne
  Textebene ab.
- **Keine direkte Scanner-Integration.** Ein Browser hat keine API, um
  Scanner-Hardware anzusteuern oder eine native App wie Digitale Bilder
  (Image Capture) zu starten — der Schalter „Need to scan a paper
  document first?“ im Erfassungsformular bietet nur Anleitungen zum
  Scannen außerhalb der App und anschließendem Auswählen der entstandenen
  Datei über die normale Dateiauswahl; einen Scan selbst auslösen kann er
  nicht, jedenfalls nicht von sich aus. Für einen automatisierteren Ablauf
  „scannen → erscheint bereit zur Prüfung“ siehe die Inbox-Funktion und
  [`scan_watch.py`](#scan_watchpy-hilfsskript-für-überwachte-ordner)
  oben — auch dort ist, wie beabsichtigt, weiterhin ein expliziter Klick
  in der App nötig, um jede Datei tatsächlich als Dokument hinzuzufügen.

  Der Werkzeugleisten-Button „📷 Scannen" (siehe Funktionen
  oben) ist der eine Weg, auf dem Dossiary tatsächlich einen echten Scan
  auslöst -- aber nur, indem er mit einer separaten Hilfs-App auf
  demselben Computer spricht, nicht dadurch, dass Dossiary selbst Zugriff
  auf Scanner-Hardware erhält; die oben beschriebene grundlegende
  Plattform-Einschränkung bleibt bestehen. Die beiden unterstützten
  Helfer, die Erkennung und die einmalige Kopplung stehen oben unter
  „Scannen“.
- **Das erneute Verbinden mit einer zuletzt geöffneten Bibliothek braucht
  weiterhin einen Klick.** Browser lassen eine Seite nach einem Neuladen
  nicht stillschweigend wieder auf das Dateisystem zugreifen — selbst mit
  einer in „Zuletzt geöffnete Bibliotheken" gemerkten Bibliothek (siehe
  Funktionen oben) braucht das erneute Öffnen einen expliziten Klick zur
  Bestätigung der Berechtigung. Das ist eine Sicherheitsanforderung des
  Browsers, kein Punkt, den Dossiary umgehen könnte.
- **Durchsuchbare PDFs aus einem PDF-Upload werden gerastert.** Ein
  gescanntes PDF ohne echten Text wird als Seitenbilder plus unsichtbare
  Textebene neu aufgebaut, die neue Kopie besteht also nur aus Bildern;
  das unveränderte Original bleibt daneben erhalten. Ein PDF, das bereits
  echten Text enthält, bleibt unverändert und wird beim Erfassen nicht per
  OCR erkannt. Andere Bildformate (WEBP, GIF, TIFF) werden für die
  Textextraktion per OCR erkannt, aber nicht in ein durchsuchbares PDF
  umgewandelt, da jsPDFs Bild-Einbettung hier nur mit JPEG/PNG verwendet
  wird.
- **Die Textpositionierung im durchsuchbaren PDF ist Best-Effort.**
  Die Begrenzungsrahmen der Wörter stammen direkt von Tesseract; eine
  horizontale Streckung, um exakt die Breite jedes Worts zu treffen, wird
  nicht versucht (nur Position und ungefähre Schriftgröße), sodass die
  unsichtbare Textebene bei genauer Betrachtung nicht pixelgenau mit dem
  sichtbaren Wort darunter übereinstimmen muss — auswählen und
  durchsuchen sollte trotzdem korrekt funktionieren.
- **Die Vorschau-Erzeugung deckt nur Bilder und PDFs ab.** Andere
  Dateitypen (falls Sie je etwas anderes erfassen) bekommen keine
  Vorschau — „Generate preview“ meldet dann nur, dass dieses Format nicht
  unterstützt wird.
- **Die Feldeinstellungen selbst legen weiterhin keine neuen
  benutzerdefinierten Felder an.** Der Dialog „⚙ Manage fields“ erlaubt
  nur, *bestehende* Felder pro Dokumenttyp ein-/auszublenden,
  umzusortieren und umzubenennen (unbenutzte löscht der Library check). Ein brandneues Feld von Grund auf
  anzulegen geschieht stattdessen über die Erfassungs-/
  Bearbeitungsformulare — siehe „Ein benutzerdefiniertes Feld direkt aus
  dem Erfassungs-/Bearbeitungsformular anlegen“ oben.
- **Keine Push-Benachrichtigungen oder Erinnerungsprüfung im Hintergrund.**
  Erinnerungen werden nur beim Öffnen einer Bibliothek geprüft, oder wenn
  Sie auf „Check reminders" klicken — eine statische Single-Page-App ohne
  Server hat keine Möglichkeit, Code auszuführen oder einen Browser-Tab
  aufzuwecken, während dieser nicht geöffnet ist. Dasselbe Prinzip „kein
  stilles, automatisches Handeln" gilt bereits für den „Check inbox"-Button
  der Inbox oben, hier nur auf eine reine Prüfung statt auf einen
  Schreibvorgang angewendet.
- **Erfordert Chrome oder Edge.** Safari und Firefox unterstützen zum
  Zeitpunkt der Erstellung die Schreibseite der File System Access API
  nicht.
- **Benötigt bei der ersten Nutzung eine Netzwerkverbindung**, um die
  WebAssembly-/JS-Pakete von sql.js, Tesseract.js, jsPDF, pdf.js, pdf-lib und
  rtf.js von deren CDNs zu laden. Ihre Dokumente verlassen dabei niemals Ihren
  Rechner. Mit Ausnahme von Tesseract.js speichert der Browser diese
  Codebibliotheken nach der ersten Nutzung lokal, sodass Dossiary-Bibliotheken,
  Vorschauen neuer PDF- und RTF-Dateien sowie die Seitenwerkzeuge danach auch
  offline funktionieren, sofern die gespeicherten Dateien erhalten bleiben. Die
  Texterkennung (Tesseract.js) und damit auch das Erstellen durchsuchbarer PDFs
  benötigt dagegen bei jeder Nutzung eine Netzwerkverbindung oder die
  erforderlichen Ressourcen im Browsercache.

## Lizenz

MIT — siehe [LICENSE](LICENSE).

## Entwicklung

Es gibt eine echte, lauffähige Playwright-Testsuite in `tests/` (99
Skripte, keine echten Nutzerdaten — jeder Test erzeugt seinen eigenen
synthetischen Bibliothekszustand). Jedes Skript ist eigenständig:
`cd tests && python3 test_<name>.py`. Der Abschnitt „How this was
tested“ in `CLAUDE.md` (auf Englisch) beschreibt, was abgedeckt ist und
wie der Stubbing-Ansatz funktioniert, falls Sie Änderungen vornehmen und
auf dieselbe Weise überprüfen möchten. Siehe [CONTRIBUTING.md](CONTRIBUTING.md)
(auf Englisch) für mehr.

## Drittanbieter-Bibliotheken

Dossiary selbst hat keine zu installierenden Abhängigkeiten — alles
Folgende wird zur Laufzeit von einem CDN geladen, nur dann, wenn eine
Funktion, die es benötigt, tatsächlich genutzt wird (OCR, Erzeugen eines
durchsuchbaren PDFs, Rendern einer PDF-Seite für eine Vorschau/OCR oder
Lesen eines RTFs für eine Vorschau).
Nichts davon fasst Ihre Dokumente jemals an, außer lokal, in Ihrem
eigenen Browser.

| Bibliothek | Verwendet für | Lizenz |
|---|---|---|
| [sql.js](https://github.com/sql-js/sql.js) | Lesen/Schreiben von `library.sqlite` (SQLite, kompiliert nach WebAssembly) | MIT |
| [Tesseract.js](https://github.com/naptha/tesseract.js) | OCR-Texterkennung | Apache-2.0 |
| [jsPDF](https://github.com/parallax/jsPDF) | Aufbau der durchsuchbaren PDF-Ebene für erfasste Bilder | MIT |
| [pdf.js](https://github.com/mozilla/pdf.js) | Rendern der ersten Seite eines PDFs (für Vorschauen und OCR) | Apache-2.0 |
| [rtf.js](https://github.com/tbluemel/rtf.js) | Lesen von RTF-Dokumenten für Vorschauen (erste Seite) | MIT |
| [pdf-lib](https://github.com/Hopding/pdf-lib) | Seiten bearbeiten: PDFs drehen, umsortieren, aufteilen und zusammenfügen | MIT |

Dasselbe auch innerhalb der App, über den Link „Libraries“ im Footer.
