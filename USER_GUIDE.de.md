# Dossiary Benutzerhandbuch

*Neu bei Dossiary? Dann bist du hier richtig. Suchst du die technischen
Details — Datenbankschema, Migrationsinterna, Testaufbau? Dann findest du
sie in der [README.md](README.md) (English) bzw. [README.de.md](README.de.md).
Diese Anleitung ist bewusst nicht-technisch gehalten.*

*[This guide in English](USER_GUIDE.md) · [Esta guía en español](USER_GUIDE.es.md) · [Ce guide en français](USER_GUIDE.fr.md) · [简体中文版](USER_GUIDE.zh-Hans.md) · [繁體中文版](USER_GUIDE.zh-Hant.md) · [Այս ուղեցույցը հայերեն](USER_GUIDE.hy.md)*

## Was ist Dossiary?

Dossiary ist ein privates, persönliches Dokumentenarchiv. Du scannst oder
fotografierst deine Papierdokumente — Rechnungen, Briefe, Kassenbons,
Verträge, alles, was sonst in einer Schublade landen würde — und Dossiary
hält sie organisiert, durchsuchbar und lesbar, dauerhaft.

Ein paar Dinge unterscheiden Dossiary von einer typischen
"Dokumentenverwaltungs-App":

- **Es ist einfach nur eine Datei.** Eine einzige `dossiary.html`-Datei,
  einmal heruntergeladen. Keine Installation, kein Konto, kein Abo.
- **Wenn du eine lokale Bibliothek nutzt, bleiben deine Dokumente auf
  deinem Computer.** Dossiary läuft in deinem Browser, liest die Daten
  direkt aus einem Ordner deiner Wahl auf deinem Laufwerk und schreibt
  sie auch dorthin. Es wird nichts hochgeladen. Wenn du eine Bibliothek
  auch auf anderen Geräten nutzen möchtest, kannst du Dossiary Sync
  separat einrichten.
- **Du behältst deine Daten, auch wenn du die App nicht mehr benutzt.**
  Deine Bibliothek ist ein ganz normaler Ordner mit Dateien (eine kleine
  Datenbankdatei plus deine Originaldokumente), den du wie jeden anderen
  Ordner öffnen, kopieren oder sichern kannst.

Klingt das interessant? Der Rest dieser Anleitung zeigt dir, wie du die
App tatsächlich benutzt.

## Erste Schritte

1. **Lade `dossiary.html` herunter** aus dem
   [GitHub-Repository](https://github.com/AarneAarebye/Dossiary) und öffne
   die Datei in Chrome oder Edge (einer dieser beiden Browser wird
   benötigt — Safari und Firefox unterstützen die zugrunde liegende
   Technik nicht, mit der die App auf deiner Festplatte liest und
   schreibt).
2. Du siehst zunächst den Bildschirm "Keine Bibliothek geöffnet". Das ist
   normal — das ist das Allererste, was du siehst, bevor du einen Ordner
   für dein Archiv ausgewählt hast.

   ![Der Startbildschirm "Keine Bibliothek geöffnet"](docs/user-guide/de/01-no-library.png)

3. Klicke auf **Bibliothek öffnen oder anlegen…** und wähle, wo deine
   Bibliothek liegen soll — zum Beispiel deinen Dokumente-Ordner. Dein
   Browser fragt nach der Erlaubnis, diesen Ordner lesen und beschreiben
   zu dürfen; erlaube das, denn genau so speichert Dossiary deine
   Dokumente.
4. Da dort noch keine Bibliothek ist, bietet Dossiary an, eine anzulegen.
   Gib einen Namen ein (oder lass „Meine Dokumente“ stehen) und klicke auf
   **Bibliothek in diesem Ordner anlegen**. Dossiary legt einen Ordner mit
   diesem Namen und der Endung `.dossiary` an — `Meine
   Dokumente.dossiary` — und darin eine kleine Datenbankdatei und ein paar
   Ordner. Das ist der gesamte Fußabdruck; sonst wird nichts auf deiner
   Festplatte verändert. (Hast du selbst schon einen leeren Ordner für die
   Bibliothek angelegt, wähle ihn und klicke stattdessen auf **Diesen
   Ordner als Bibliothek verwenden**.)
5. Danach hast du eine leere, einsatzbereite Bibliothek — bereit für dein
   erstes Dokument.

Wenn du Dossiary das nächste Mal benutzen willst, öffne einfach wieder
`dossiary.html` — die App merkt sich diese Bibliothek und bietet dir an,
sie mit einem Klick erneut zu öffnen.

## Dein erstes Dokument hinzufügen

Klicke auf **+ Dokument hinzufügen**. Das öffnet das Erfassungsformular:

![Das leere Formular "Dokument hinzufügen"](docs/user-guide/de/03-capture-blank.png)

1. Klicke auf das gestrichelte Feld oben und wähle eine Datei aus — ein
   Foto oder einen Scan deines Dokuments (JPEG/PNG) oder ein PDF. (Falls
   du es noch nicht gescannt hast, gibt dir der Link "Musst du zuerst ein
   Papierdokument scannen?" kurze Hinweise für die integrierten
   Scan-Werkzeuge deines Betriebssystems.)
2. Sobald eine Datei ausgewählt ist, klicke auf **Durchsuchbar machen**. Das
   liest den Text aus dem Bild heraus, damit er später durchsuchbar ist —
   Dossiary erkennt standardmäßig sowohl Deutsch als auch Englisch
   (weitere Sprachen sind ebenfalls auswählbar). Das dauert nur ein paar
   Sekunden; der erkannte Text erscheint danach im Feld darunter und
   lässt sich bearbeiten, falls die OCR etwas falsch erkannt hat:

   ![OCR abgeschlossen, mit ausgefülltem erkanntem Text](docs/user-guide/de/04-capture-ocr.png)

3. Fülle den Rest aus: wähle oder tippe einen **Dokumenttyp** (Rechnung,
   Brief, Kassenbon — was auch immer passt; neue Typen werden einfach
   durch Eintippen angelegt), einen **Titel**, das tatsächliche **Datum**
   des Dokuments, eine **Kategorie** und beliebige **Tags**, nach denen
   du später filtern möchtest. Nichts davon ist Pflicht außer dem
   Dokumenttyp — fülle nur aus, was für dich nützlich ist.

   ![Das ausgefüllte, speicherbereite Erfassungsformular](docs/user-guide/de/05-capture-filled.png)

4. Klicke auf **Dokument speichern**. Das war's — dein Dokument ist jetzt
   dauerhaft in deiner Bibliothek, zusammen mit dem erkannten Text.

Wiederhole das für so viele Dokumente, wie du möchtest. Dossiary zeigt
deine Dokumente als Vorschau-Kacheln:

![Die Dokumente als Vorschau-Kacheln nach ein paar Erfassungen](docs/user-guide/de/02-table.png)

Der Schalter **☰ Liste / ▦ Raster** neben „Showing N of M documents“
wechselt zu einer Tabelle mit einer Zeile pro Dokument und zurück; der
Regler daneben stellt die Kachelgröße ein. **▤ Kalender** auf demselben
Schalter zeigt jeweils einen Monat, jedes Dokument an seinem Datum.

## Es wiederfinden

Der ganze Sinn der Sache ist, etwas Monate oder Jahre später innerhalb
von Sekunden wiederzufinden. Über deinen Dokumenten:

- Die **Suche** durchsucht Titel, Kategorien, Notizen, Tags und den
  per OCR erkannten Text — selbst wenn du nicht mehr weißt, wie du etwas
  genannt hast, findest du es meist, indem du ein Wort eintippst, das
  *auf* dem Dokument stand.
- **Filter** (Kategorie, Typ, Person) grenzen die Liste auf genau das
  ein, was passt.
- Klicke in der Tabelle auf eine **Spaltenüberschrift**, um danach zu
  sortieren; die Kacheln folgen derselben Reihenfolge.

![Suchergebnisse, gefiltert auf ein passendes Dokument](docs/user-guide/de/06-search.png)

## Der alltägliche Papierstapel

Ein Dokument nach dem anderen über das Formular zu erfassen funktioniert,
aber die meisten Menschen bekommen ihre Unterlagen nicht einzeln — sie
kommen als Stapel oder gehen in einem Rutsch durch den Scanner. Dafür hat
Dossiary einen leichteren Weg: den **Posteingang**.

Jede Bibliothek hat einen `inbox`-Ordner direkt neben deiner
Bibliotheksdatei. Lege gescannte Dateien dort hinein — indem du sie selbst
hineinziehst, über die "In Ordner speichern"-Funktion deines Scanners,
oder (für eine vollautomatische Variante) mit dem mitgelieferten Skript
`scan_watch.py`, das in der technischen README beschrieben ist — und
klicke dann in Dossiary auf **Posteingang prüfen**.

Jede dort wartende Datei wird sofort hinzugefügt, zunächst nur mit einem
aus dem Dateinamen abgeleiteten Titel und sonst nichts ausgefüllt, und
landet in einer Prüfwarteschlange statt direkt in deiner
Hauptdokumentenliste:

![Der Posteingang mit einem neu hinzugefügten, noch nicht geprüften Scan](docs/user-guide/de/07-inbox.png)

Klicke ein Dokument an, um in deinem eigenen Tempo die Details
auszufüllen, die dir wichtig sind (Kategorie, Typ, Tags, Datum), und
markiere es dann als **Fertig** — oder **archiviere** es, oder
**lösche** es, falls sich herausstellt, dass es nichts Aufbewahrenswertes
ist. Nichts wird jemals stillschweigend verworfen; jede dieser Aktionen
lässt sich aus der Detailansicht des Dokuments rückgängig machen.

![Die Detailansicht eines Dokuments während der Prüfung, mit den verfügbaren Aktionen](docs/user-guide/de/08-review-detail.png)

Das ist die praktische Antwort auf "Wie bekomme ich mein ganzes
Papierarchiv hinein": Alles in Stapeln in den Posteingang scannen und
dann die Prüfwarteschlange abarbeiten, wann immer du ein paar freie
Minuten hast — statt für jedes einzelne gescannte Blatt sofort ein
Formular sorgfältig ausfüllen zu müssen.

## Direkt in Dossiary scannen

Mit einem Scanner kann Dossiary direkt in den Posteingang scannen. Dafür
braucht es eine kleine Hilfs-App auf deinem Computer:
[dossiary-scan-helper](https://github.com/AarneAarebye/dossiary-scan-helper)
für die meisten Scanner oder [scanix500](https://github.com/AarneAarebye/iX500)
für einen ScanSnap iX500.

1. Starte den Helfer.
2. Klicke auf **📷 Scannen**. Beim ersten Mal fragt der Dialog nach einem
   Kopplungscode: Wähle **Pair a Browser…** im Menü des Helfers und gib den
   6-stelligen Code ein, den er anzeigt.
3. Wähle Scanner und Einstellungen und klicke auf **Scannen**. Die Seiten
   landen im Posteingang und warten auf die Prüfung.

Dossiary merkt sich Scanner und Einstellungen für das nächste Mal. Kann dein
Scanner einen Stapel an leeren Blättern trennen, hake im Dialog
**Stapel an leeren Blättern trennen** an, um aus einem Stapel mehrere
Dokumente zu machen: Lege einfach ein leeres Blatt zwischen sie (Scan Multi).

Um ein Foto zu scannen, wähle unter **Format** **JPEG** oder **PNG** (der
Dokumenteneinzug scannt nur PDF) und unter **Papiergröße** die Größe des
Abzugs, zum Beispiel 10 × 15 cm. Auflösungen, die ein riesiges Bild
ergäben, werden für die Standardgrößen nicht angeboten.

## Dein iPhone oder iPad

Die Dossiary-App auf iPhone und iPad zeigt deine Bibliotheken auch unterwegs.
Sie bekommt sie von [Dossiary Sync](https://github.com/AarneAarebye/dossiary-sync),
einer kleinen eigenen App auf deinem Mac, die du installierst und mit der du
jede Bibliothek einmal teilst (siehe ihre eigene Anleitung).

Dossiary im Browser verbindet sich nur mit Dossiary Sync, damit eine
synchronisierte Bibliothek sicher bleibt, während du sie hier bearbeitest:

1. Wähle **🛠 Werkzeuge → 🔗 Dossiary Sync…**.
2. Klicke beim ersten Mal auf **Verbinden**: Dossiary Sync zeigt auf deinem
   Mac einen Code in einer Mitteilung. Gib ihn im Dialog ein.

Speichern auf dem Mac schreibt direkt in die Bibliothek auf der Festplatte.
Änderungen vom iPhone werden sofort übernommen, auch wenn Dossiary auf dem Mac
geöffnet ist. Kollidiert ein Speichern auf dem Mac mit einer Änderung vom
iPhone, gilt die Änderung vom iPhone, und die Version des Macs wird im Ordner
`.kept-aside` der Bibliothek beiseitegelegt. Hast du Dossiary mit Dossiary Sync
verbunden (oben), regelt Dossiary Sync das, und Dossiary zeigt nur
eine Meldung in der Statuszeile: Die Änderungen vom Mac an diesem Tag ließen
sich nicht zusammenführen und sind sicher aufbewahrt. Hast du es nicht
verbunden, zeigt Dossiary eine Mitteilung, die den Ordner nennt.

Trifft ein Speichern auf dem Mac auf eine Änderung von einem anderen Gerät,
führt ein aktuelles Dossiary Sync beides zusammen. Haben beide dieselbe Angabe
eines Dokuments geändert, gilt der Wert vom Mac, und ein Hinweis über den
Dokumenten sagt das. **Anzeigen** listet auf, was ersetzt wurde:
**Wiederherstellen** holt den anderen Wert zurück, **Verwerfen** entfernt nur
den Eintrag. Einträge verschwinden nach 30 Tagen.

## Ein kurzer Rundgang durch alles Weitere

Sobald du mit den Grundlagen oben vertraut bist, gibt es noch mehr, das
sich zu kennen lohnt — jedes davon ist wirklich nützlich, aber nichts
davon ist nötig, um anzufangen, deshalb bleibt dieser Abschnitt bewusst
kurz.

- **Berichte** — Summen gruppiert nach Kategorie, Typ oder Person, mit
  einem Datumsbereichsfilter und einem Tortendiagramm, wohin das Geld
  ging. Nützlich zur Steuerzeit oder für Spesenabrechnungen. Ein Klick auf
  eine Zeile oder ein Segment zeigt die Dokumente dahinter.

  ![Die Berichte-Ansicht mit Dokumentenanzahl und Summen pro Kategorie](docs/user-guide/de/09-reports.png)

- **Einen Beleg aufteilen** — ein Beleg kann mehrere Kategorien betreffen
  (ein Supermarkt-Bon mit Lebensmitteln und Haushaltswaren). Klicke unter
  den Feldern des Erfassungs- oder Bearbeiten-Formulars auf **+ Auf
  Kategorien aufteilen** und lege pro Kategorie eine Zeile mit ihrem
  Betrag an, auf Wunsch mit Notiz. Was du nicht aufteilst, bleibt bei der
  Kategorie des Dokuments. Berichte nach Kategorie zählen dann jeden Teil
  dort, wo er hingehört, und der Kategoriefilter findet auch Dokumente, die
  nur teilweise dazugehören.

- **Aufgeräumte Werkzeugleiste** — du nutzt manche Buttons der
  Werkzeugleiste nicht (etwa ohne Scanner)? **🛠 Werkzeuge → 👁
  Werkzeugleisten-Buttons…** blendet sie für diese Bibliothek aus; ein
  Haken holt sie zurück.

- **Teilen** — **Teilen…** im Detailbereich eines Dokuments (oder unter
  Mehr ▾ für mehrere ausgewählte Dokumente) sendet die Dateien per Mail,
  Nachrichten, AirDrop oder jeder anderen App, die dein System anbietet.

- **Sammlungen** — fasse eine Gruppe von Dokumenten zusammen, entweder von
  Hand (auswählen und hinzufügen, oder Dokumente auf den Namen der
  Sammlung in der Seitenleiste ziehen) oder als "Intelligente Sammlung", die
  automatisch mit deiner aktuellen Such-/Filtereinstellung mitwächst,
  sobald neue Dokumente dazukommen. Ordner (unter Werkzeuge → Sammlungen
  verwalten) halten eine lange Liste übersichtlich.
- **Archivieren** — eine Markierung für "brauche ich nicht mehr in meiner
  alltäglichen Liste zu sehen, aber nicht löschen", unabhängig vom
  Papierkorb.
- **Papierkorb** — das Löschen eines Dokuments zerstört nichts auf der
  Festplatte; es wandert in den Papierkorb, jederzeit vollständig
  wiederherstellbar (es gibt keinen "Papierkorb leeren"-Button — diese
  App zerstört deine Daten niemals endgültig).
- **Bibliothek prüfen** — **🛠 Werkzeuge → 🔍 Bibliothek prüfen** listet unter
  „Dateien ohne Dokument“ die Dateien im Ordner „files“ deiner Bibliothek auf,
  die kein Dokument verwendet (Dateien, die in der letzten Stunde geändert
  wurden, fehlen in der Liste). **Öffnen** zeigt eine PDF-, Bild- oder
  Textdatei (jede andere Datei wird heruntergeladen), **Zur Bibliothek
  hinzufügen** macht daraus ein neues Dokument, und **Entfernen** (oder **Alle
  entfernen**) nimmt sie aus dem Ordner „files“. Bei einer .txt-Datei fehlt
  **Zur Bibliothek hinzufügen**, weil sie meist die Suchdatei eines Dokuments
  ist, das es nicht mehr gibt; willst du sie trotzdem hinzufügen, ziehe sie
  auf die Seite. Entfernte Dateien werden nicht gelöscht: Sie landen im
  versteckten Ordner .removed der Bibliothek, und nichts leert ihn. In einer
  synchronisierten Bibliothek wird die Datei auch auf dem Hub und deinen
  anderen Geräten entfernt.
- **Benutzerdefinierte Felder** — über die eingebauten Felder hinaus
  kannst du eigene hinzufügen (Autor, Bezahlt, Erstattungsfähig, was
  auch immer deine Dokumente brauchen), direkt aus dem Erfassungs- oder
  Bearbeitungsformular heraus, pro Dokumenttyp.
- **Erinnerungen** — gib einem benutzerdefinierten Feld den Typ
  „Reminder" (Verlängerungsdatum, Garantieablauf, was auch immer eine
  Erinnerung braucht), und Dossiary meldet sich, wenn es fällig wird —
  entweder automatisch beim Öffnen der Bibliothek, oder jederzeit über
  den Button „🔔 Check reminders" in der Symbolleiste, mit einer
  Zurückstell-Option, falls du dich noch nicht darum kümmern möchtest.
  Für eine schnelle Erinnerung ohne ein Feld einzurichten, per Rechtsklick
  auf ein Dokument „Add reminder" wählen. Nichts läuft im Hintergrund —
  Dossiary prüft nur, wenn du die App tatsächlich öffnest oder den Button
  klickst.

- **Eine Bibliothek pro Jahr** — beim Anlegen einer neuen Bibliothek
  kann „Einrichtung übernehmen von“ sie mit den eigenen Feldern,
  Dokumenttypen, Feldbeschreibungen, intelligenten Sammlungen und
  Einstellungen einer anderen Bibliothek starten. Deren Dokumente bleiben,
  wo sie sind.

## Wie geht es weiter?

- Neugierig, wie Dossiary deine Daten tatsächlich speichert, oder willst
  du die vollständige Liste aller Funktionen samt Sonderfällen sehen?
  Siehe die technische [README.de.md](README.de.md).
- Migrierst du eine alte Mariner-Paperless-Bibliothek? Siehe
  [MIGRATION.de.md](MIGRATION.de.md) — das ist ein einmaliger
  Umwandlungsschritt, den diese Anleitung nicht abdeckt.
