# Änderungen

Format: je Version ein Abschnitt `## [x.y.z] – JJJJ-MM-TT`. Der Abschnitt der Version wird beim Release
automatisch als Beschreibung übernommen. Neue Einträge zuerst unter `## [Unveröffentlicht]` sammeln.

## [Unveröffentlicht]

## [2.7.0] – 2026-12-11

- Übersicht: Umsatz je Monat als Säulendiagramm, Vorjahr (grau) neben dem laufenden Jahr (grün); beim Überfahren
  eines Monats stehen die genauen Beträge im Hinweis. Darunter Summe und Hochrechnung wie bisher
- Beim Bearbeiten direkt in einer Tabellenzelle (z.B. Positionsbezeichnung in Rechnung und Angebot) ist die Schrift
  nicht mehr unten abgeschnitten
- Einstellungen aufgeräumt: DATEV (Kontenrahmen, Exportkonten, Berater/Mandant) steht unter „Steuer und Belege“;
  die Datensicherung liegt komplett im Reiter „Datensicherung“ (Einstellungen, „Jetzt sichern“, Wiederherstellen,
  vorhandene Sicherungen, Speicherorte). Der Menüpunkt heißt jetzt „Export“ und enthält Buchhaltungs- und GoBD-Export
  sowie die Integritätsprüfung. Ohne Hottgenroth-Anbindung heißt der letzte Reiter „Programm-Updates“
- Textbausteine sind ein Reiter der Einstellungen (statt eigener Menüpunkt). Jeder Reiter hat einen eigenen
  „Speichern“-Knopf; wer einen Reiter mit ungespeicherten Änderungen verlässt, wird gefragt (Speichern / Verwerfen /
  Abbrechen)
- Kunden: neuer Reiter „Dateien“ für PDFs und Fotos (JPG, PNG, HEIC), z.B. Baustellenbilder oder Unterlagen.
  Mehrere Dateien auf einmal per Knopf oder aus dem Explorer hineinziehen, Doppelklick öffnet. Die Dateien liegen
  im Datenordner, kommen mit in die Datensicherung und werden von „Integrität prüfen“ mit geprüft; Entfernen steht im
  Protokoll. Kunden mit Dateien werden beim Entfernen nur deaktiviert
- DATEV-Kontenrahmen einstellbar (Einstellungen → Steuer und Belege: SKR03 oder SKR04). Kontonummern bei Ausgaben und
  EÜR-Werten ohne Vorsatz, in den Kategorie-Auswahllisten vorangestellt (z.B. „3200 · Wareneinkauf …“); je Seite ein
  Hinweis, welcher Kontenrahmen gemeint ist
- DATEV-Export: Standard-Erlöskonto jetzt 8192 „Steuerfreie Erlöse Kleinunternehmer nach § 19 Abs. 1 UStG“. Das
  bisherige 8195 ist im DATEV-Kontenrahmen 2026 nicht mehr ohne Weiteres bebuchbar; wer es unverändert übernommen
  hatte, wird beim Start einmalig umgestellt (im Protokoll vermerkt), eigene Konten bleiben

## [2.6.0] – 2026-12-10

- Ausgaben: alle für Kleinunternehmer wichtigen Bereiche der Anlage EÜR als Kategorie, neu u. a. „Wareneinkauf,
  Handelsware, Material“, Personal/Minijob, Steuer- und Rechtsberatung, Miete/Leasing von Geräten, Versicherungen und
  Beiträge, Werbung sowie Verpflegungspauschale; Reihenfolge wie im Formular. Jede Kategorie zeigt ihr DATEV-Konto
  (SKR03, geprüft gegen den DATEV-Kontenrahmen 2026). Bisher erfasste Ausgaben bleiben unverändert
- EÜR-Werte zusätzlich als PDF mit Briefkopf, Konten, Summen und allen Ausgaben des Jahres; auch Excel enthält die Konten
- Übersicht: Umsatz je Monat im Vergleich zum Vorjahr, Hochrechnung bis Jahresende (ab dem 60. Tag) und frühe
  Warnung, wenn die Hochrechnung über einer Kleinunternehmergrenze liegt
- Logo im Briefkopf: verdeckt bei hohen oder quadratischen Logos nicht mehr die Anschrift. Neu in Einstellungen →
  Firma: Größe klein/mittel/groß, „weiße Ränder abschneiden“ und „Muster-PDF anzeigen“ (zeigt die Wirkung auch
  ungespeicherter Einstellungen)
- Bankimport ordnet Steuerberatung und Versicherungen/Beiträge den neuen Kategorien zu

## [2.5.0] – 2026-11-28

- Platzhalter: beim Tippen von „{“ öffnet sich eine Auswahlliste (Belegtexte, Textbausteine, E-Mail-Vorlagen) –
  im Beleg mit dem aktuellen Wert; Knopf „Platzhalter…“ zeigt eine Übersicht aller Platzhalter mit Erklärung
  und fügt den gewählten an der Cursorposition ein
- Nummernkreise frei einstellbar (Einstellungen → Steuer und Belege): Präfix, Jahr 4-/2-stellig oder ohne, Monat ja/nein,
  Trennzeichen und Stellen des Zählers – mit Vorschau der nächsten Nummer; der Zähler beginnt je Monat, je Jahr oder
  nie neu. Bisherige Nummern und das Standardschema `JJJJ-MMNN` bleiben unverändert. Nach einem Wechsel der Zählweise
  zählt der Kreis oberhalb der vorhandenen Nummern weiter; die angekündigte Nummer ist stets die tatsächlich vergebene
- Belegtexte (Anrede, Einleitung, Schlusstext, Hinweise): neuer Haken „Als Standard setzen“ – der Text wird beim
  Speichern zum Standard für neue Belege; beim Schlusstext wird die Grußformel nicht doppelt übernommen
- Meldung „Festgeschrieben“: neuer Knopf „Schließen“; X und Escape schließen sie jetzt, ohne PDF oder E-Mail zu öffnen

## [2.4.1] – 2026-11-22

- Einrichtungsassistent und Einstellungen prüfen PLZ, IBAN (Länge und Prüfziffer), BIC und E-Mail; die IBAN wird
  einheitlich in Vierergruppen gespeichert
- Assistent: Optionsfelder für Branche und Besteuerung wieder rund, Seite mit Überschriften „Branche“ und „Besteuerung“
- „Neue Rechnung“ / „Neues Angebot“: beim Öffnen blitzen keine kleinen Fenster mehr auf

## [2.4.0] – 2026-11-22

- Quittungen: Nach dem Buchen einer Barzahlung bietet das Programm eine Quittung (PDF) an; zu jeder erfassten
  Zahlung gibt es sie auch über den neuen Knopf „Quittung“ in der Rechnungsliste. Sie enthält den Betrag in Ziffern
  und Worten, Rechnungsbezug, Restbetrag und ein Unterschriftsfeld. Quittungen werden wie Mahnungen schreibgeschützt
  im Archiv abgelegt und im Protokoll vermerkt; ein erneuter Aufruf öffnet die vorhandene Quittung
- Artikel / Leistungen haben einen eigenen Eintrag im Menü (unter „Rechnungen“); „Textbausteine“ steht für sich
- Beim Öffnen von Dialogen (z. B. „+ Artikel / Leistung…“ im Beleg-Editor) blitzt kein kleines Fenster links oben
  mehr auf

## [2.3.0] – 2026-11-20

- Artikel-Import aus Excel oder CSV (Textbausteine & Artikel → „Importieren…“): Spalten werden wie beim
  Kundenimport per Überschrift zugeordnet, Preise in deutscher Schreibweise („1.234,50“). Eine Vorschau zeigt neue
  Artikel, schon vorhandene (gleiche Bezeichnung) und fehlerhafte Zeilen; vorhandene Artikel werden wahlweise
  übersprungen oder aktualisiert
- „Vorlage speichern…“ legt eine Excel-Vorlage mit den passenden Spalten an, „Exportieren…“ speichert alle Artikel
  im gleichen Format – in Excel bearbeiten und wieder einlesen
- Artikel-Kategorien: frei wählbar, mit Vorschlägen aus den vorhandenen Kategorien. Die Datenbank wird beim ersten
  Start automatisch ergänzt (Schema 3, Kopie vorher unter „vor-update“)
- Artikelliste mit Suchfeld (Bezeichnung und Beschreibung) und Kategoriefilter
- Beleg-Editor: „+ Artikel / Leistung…“ öffnet eine Auswahl mit Suche, Kategoriefilter, Preis und Einheit;
  Doppelklick oder Enter übernimmt den Artikel

## [2.2.4] – 2026-11-20

- Bank-Import: Beträge mit nachgestelltem Minus (z.B. „39,95-“, bei manchen Banken üblich) wurden als Gutschrift
  gelesen und die Abbuchung stillschweigend übersprungen
- Jahresabschluss: Neue Rechnungen und Stornos mit einem Datum im abgeschlossenen Jahr lassen sich nicht mehr
  festschreiben – bisher änderten sie nachträglich Umsatzliste und Umsatz des Jahres. Der Import von Altbelegen
  (unbezahlt) bleibt möglich
- Kleinunternehmer: neue Einstellung „Gründungsjahr“ (Einstellungen → Steuer). Im Jahr der Gründung gilt die
  25.000-€-Grenze schon für das laufende Jahr; Übersicht und Prüfung vor dem Festschreiben warnen entsprechend
- E-Rechnung bei Regelbesteuerung: Hinweis vor dem Festschreiben, dass Positionen mit 0 % als Nullsatz ausgewiesen
  werden (richtig z.B. für Photovoltaik, nicht für steuerfreie Leistungen nach § 4 UStG)
- Rücksicherung: Bleibt nach einem Absturz die entschlüsselte Kopie einer verschlüsselten Sicherung oder ein halb
  entpackter Zwischenordner liegen, wird beides beim nächsten Start entfernt
- Integritätsprüfung: Bei einem Fehler blieb der Mauszeiger dauerhaft auf „Warten“
- Programm-Update: Pfade mit Laufwerksangabe im Update-Paket werden abgelehnt (zusätzlich zur Signaturprüfung)
- Fehlermeldungen: Bricht SQLite einen Vorgang selbst ab (z.B. Datenträger voll), erscheint die eigentliche
  Ursache statt „no transaction is active“
- CSV-Import: Ein nicht erkanntes Trennzeichen veränderte die CSV-Standardeinstellung für das ganze Programm

## [2.2.3] – 2026-11-14

- Datensicherung: Beim Beenden wird jetzt immer gesichert, wenn sich seit der letzten Sicherung etwas geändert
  hat – bisher nur beim ersten Beenden am Tag, später am selben Tag erstellte Rechnungen fehlten dann bis zum
  nächsten Tag in jeder Sicherung. Jede Sicherung wird nach dem Schreiben geprüft (Datenbank fehlerfrei, ZIP
  lesbar). Belege werden unkomprimiert abgelegt, die Sicherung läuft im Hintergrund mit Wartefenster
- Jahresabschluss: Nach dem Abschluss lassen sich keine Zahlungen mehr mit einem Datum im abgeschlossenen Jahr
  erfassen, die Einnahmen des Jahres stehen damit fest. Spätere Eingänge und Korrekturen werden mit ihrem
  tatsächlichen Datum gebucht
- Sicherungspasswort: wird geschützt (Windows-DPAPI, an das Benutzerkonto gebunden) statt im Klartext
  gespeichert; vorhandene Passwörter werden beim ersten Start umgestellt. Nach einem PC- oder Benutzerwechsel
  muss es einmal neu eingetragen werden. Eine Rücksicherung übernimmt Verschlüsselung und Passwort nicht mehr
  aus der Sicherung
- Integritätsprüfung: gleicht zusätzlich jeden festgeschriebenen Beleg mit seinem Protokolleintrag ab (Nummer,
  Betrag, Prüfsummen) und prüft die Datenbankdatei
- E-Rechnung: Ohne USt-IdNr. wird die Steuernummer zusätzlich als Verkäuferkennung ausgegeben, wie die
  EN 16931 es verlangt (Regel BR-CO-26). Betraf vor allem Kleinunternehmer
- Altbeleg-Import: Ein Beleg mit dem Wort „Abgleich“ (z.B. „Hydraulischer Abgleich“) übernahm das
  Rechnungsdatum als Leistungsdatum, auch wenn ein anderes Leistungsdatum genannt war
- Anteiliges Nettoentgelt bei Teilzahlungen von Regel-Rechnungen wird kaufmännisch gerundet (zählt für die
  Kleinunternehmergrenze)
- „Jetzt nach Updates suchen“ friert das Fenster nicht mehr ein
- Entfernt: die nicht verwendete Einstellung „Aufbewahrungsfrist (Jahre)“
- Technik: Umbauschritte für künftige Datenbankänderungen, abgesicherter Release-Ablauf (festgeschriebene
  Abhängigkeiten mit Prüfsummen, Signieren in eigenem Schritt), Prüfung der E-Rechnungen gegen die EN 16931
  und PDF/A-3 in der automatischen Prüfung, deutlich mehr Tests

## [2.2.2] – 2026-11-09

- Rechnungs-PDF: Die Schrift Carlito liegt jetzt bei, Belege sehen dadurch auf jedem PC gleich aus. Bisher wurde
  ohne installiertes Carlito Arial verwendet und die Überschrift „Gesamtpreis“ brach um (Issue #1). Die Spalte
  ist außerdem 1 mm breiter

## [2.2.1] – 2026-10-14

- Wichtiger Hinweis zu Haftung und Verantwortung (keine Steuerberatung, ohne Gewährleistung, Datensicherung und
  Aufbewahrung liegen beim Anwender, Regelbesteuerung eingeschränkt) im Einrichtungsassistenten und unter
  Einstellungen → Hinweise; Website und README entsprechend ergänzt

## [2.2.0] – 2026-10-14

- Mahngebühren: Zahlt ein Kunde Rechnung plus Mahngebühr, gilt die Rechnung als bezahlt statt als überzahlt.
  Gebühren zählen nicht mehr zum Umsatz für die Kleinunternehmergrenze und werden im DATEV-Export auf ein
  eigenes Konto gebucht (Einstellungen → Schnittstellen, Standard 2700)
- Einstellungen: Zahlenfelder werden beim Speichern geprüft, ungültige Werte werden abgelehnt. Bereits
  gespeicherte unlesbare Werte führen nicht mehr zu Abstürzen, es gilt dann der Standardwert
- Texte mit einzelnen geschweiften Klammern („{“ oder „}“) brechen Vorschau, Festschreiben, Mahnung und E-Mail
  nicht mehr ab
- Nach einer Rücksicherung auf einem anderen PC oder unter einem anderen Benutzer werden Archiv-PDFs, Mahnungen,
  Ausgabenbelege und das Logo wieder gefunden; die wiederhergestellten Archivdateien sind wieder schreibgeschützt
- Eingaben wie „1.500“ (Preis, Menge, km, Betrag) werden als 1500 gelesen, nicht als 1,5
- Eine zweite Mahnung derselben Stufe am selben Tag überschreibt die erste nicht mehr; Mahnungs-PDFs sind
  schreibgeschützt. Die Integritätsprüfung umfasst jetzt auch Mahnungen und Ausgabenbelege
- „Kopieren“ einer Stornorechnung ergibt eine Rechnung mit positiven Mengen
- „Per E-Mail“ verschickt bei importierten Altbelegen ohne PDF keine Tabellendatei mehr
- Schutz vor Fehlbedienung bei unumkehrbaren Schritten:
  - Festschreiben fragt nach bei 0-€-Beträgen, Positionen ohne Preis und auffälligem Belegdatum (Zukunft oder
    mehr als drei Monate zurück)
  - „In Rechnung umwandeln“ fragt nach, wenn es zum Angebot schon eine Rechnung gibt
  - „Mahnen“ fragt nach, wenn die Rechnung noch nicht fällig ist
  - Zahlungen über dem offenen Betrag (inkl. Mahngebühren), negative Beträge und Zahlungen auf stornierte
    Rechnungen erfordern eine Bestätigung
  - Das laufende Jahr kann nicht mehr abgeschlossen werden
  - PDF-Ordner und Sicherungsordner dürfen nicht im Beleg-Archiv liegen
  - Sicherungen einer neueren Programmversion werden vor der Rücksicherung erkannt und abgelehnt
- USt-Eingaben wie „19 %“ oder „7%“ werden verstanden; bei unlesbaren Werten nennt die Meldung die Position
- Entfernte Kunden lassen sich unter Kunden → „Entfernte (inaktive) anzeigen“ wieder aktivieren
- Kundenauswahl: Ein eingetippter Name ohne Auswahl aus der Liste übernimmt den eindeutigen Treffer oder setzt
  auf „Kunde wählen“ zurück, statt still den vorher gewählten Kunden zu behalten
- Mausrad: Auswahl-, Datums- und Zahlenfelder ändern sich nur noch, wenn sie angeklickt sind – beim Scrollen
  durch den Beleg sprangen sonst Kunde, Besteuerung oder Datum um. Die Rückfrage vor dem Festschreiben zeigt Kunde,
  Datum und Besteuerung und warnt, wenn die Besteuerung von der Einstellung abweicht oder Zeichen (z.B. Emojis)
  im PDF nicht darstellbar sind
- Angebot → Rechnung übernimmt die aktuell eingestellte Besteuerung samt passendem Hinweis; „Regelbesteuerung
  mit § 19-Hinweis“ wird beim Festschreiben abgelehnt
- Regelbesteuerung ist als „eingeschränkt“ gekennzeichnet (Einstellungen, Einrichtung, Beleg, README) mit
  Hinweis, was nicht unterstützt wird (USt-Voranmeldung, USt im DATEV-Export und in den EÜR-Werten, Abschläge in
  Schlussrechnungen, Reverse Charge). Die Kleinunternehmergrenze zählt Zahlungen auf Regel-Rechnungen netto
- Rücksicherung: läuft über einen Zwischenordner und schiebt bei einem Fehler (z.B. noch geöffnetes Archiv-PDF)
  alles zurück – das Programm startet danach nicht mehr leer. Programme/Skripte aus einer Sicherung werden nicht
  übernommen, Größe und Anzahl sind begrenzt. Gerätebezogene Einstellungen (Sicherungs- und PDF-Ordner,
  Thunderbird, Hottgenroth-Server) bleiben die dieses PCs und werden nicht aus der Sicherung übernommen
- Sicherheit: Das Programm öffnet keine ausführbaren Dateien (auch nicht über manipulierte Belegpfade), startet als
  Thunderbird nur eine thunderbird.exe außerhalb des Datenordners, greift beim Logo und bei Archivpfaden nicht auf
  Netzwerkpfade zu und lässt im Hottgenroth-Verbindungstext keine Zusatzangaben zu. Text, der mit =, +, -, @ beginnt,
  wird in Excel-/CSV-Exporten nicht mehr als Formel ausgeführt. Update-Dateien liegen in Ordnern mit Zufallsnamen
- Sicherungen lassen sich optional mit Passwort verschlüsseln (AES-256); liegt der Sicherungsordner in einem
  Cloud-Ordner (OneDrive, Dropbox …), weist das Programm darauf hin. Ist der Sicherungsordner nicht erreichbar,
  wird gemeldet, wo die Sicherung stattdessen liegt
- GoBD: Schutz-Trigger werden bei jedem Start neu angelegt; Anzahl und letzter Hash des Protokolls stehen in jeder
  Sicherung und im GoBD-Export. Verfahrensdokumentation, README und Website beschreiben ehrlich, dass die Sperren
  im Programm wirken und mit direktem Dateizugriff umgangen werden können
- Updates sind signiert: Das Programm installiert ein Update nur noch, wenn die Release-Dateien mit dem Schlüssel
  des Herstellers signiert sind und zur signierten Prüfsumme passen. Ein manipuliertes Release wird abgelehnt.
  Für Anwender ändert sich nichts; die Prüfung läuft automatisch (ab dieser Version für alle folgenden Updates)
- Nur eine Programminstanz: ein zweiter Start meldet, dass KleinFaktura bereits geöffnet ist
- Verwaiste Archivdatei nach einem Absturz blockiert nicht mehr alle Rechnungen des Monats (wird umbenannt und
  protokolliert)
- Bank-CSV (z.B. Sparkasse): Verwendungszweck statt Buchungstext; mehrere gleiche Abbuchungen werden alle
  übernommen; Beträge wie „-1.500“ werden als 1.500 € gelesen
- Storno: geht an den Empfänger der Ursprungsrechnung und hinterlässt bei einem Fehler keinen Entwurf. Nach einem
  Storno mit Teilzahlung erscheint der zu erstattende Betrag in den offenen Posten; Übersicht und offene Posten
  verrechnen Guthaben nicht mit Forderungen
- E-Rechnung: Länderangaben wie „Österreich“ werden in ISO-Codes umgesetzt; Unbekanntes wird vor dem
  Festschreiben gemeldet statt abgeschnitten („Germany“ wurde zu GE = Georgien)
- Sehr lange Positionsbeschreibungen laufen über mehrere Seiten statt das PDF abzubrechen
- Verständlichere Meldungen: Entwurf löschen, der schon weiterverwendet wurde; Datei noch in Excel geöffnet;
  kein PDF-Programm installiert
- Bedienung:
  - In der Beleg-Liste sind nur die Knöpfe aktiv, die zum markierten Beleg passen (z.B. „Stornieren“ nur bei
    festgeschriebenen Rechnungen); der Tooltip erklärt, warum ein Knopf gerade nicht geht. Entwürfe zeigen keinen
    offenen Betrag mehr
  - Im Beleg steht unter der Anrede, was im Brief erscheint (z.B. „Im Brief: Sehr geehrte Frau Mustermann,“)
  - Der Knopf heißt jetzt „Festschreiben (endgültig)…“
  - Einstellungen in Reitern (Firma, Steuer und Belege, E-Mail und PDF, Datensicherung, Schnittstellen und Updates);
    „Absender Zeile 1“ heißt „Zusatzzeile im Briefkopf“
  - Einheitlich „Sie“ statt teils „du“, richtige Einzahl („1 Ausgabe“), EÜR-Hinweis passend zur Besteuerung,
    Hinweis bei noch leerer Sicherungsliste
- Kleinere Korrekturen: Ausgaben-Lieferant überschreibt keine selbst gewählte Kategorie mehr; leerer Mahntext
  fällt auf den Standard zurück; Umschalten auf Regelbesteuerung löscht nur noch den § 19-Hinweis; Logo aus den
  Einstellungen wird in den Datenordner kopiert; Vorschau-PDFs werden aufgeräumt; Fehlerprotokoll ist begrenzt;
  schnellere Belegliste bei vielen Mahnungen

## [2.1.0] – 2026-10-13

- Rechnungen und Angebote per E-Mail: Der Button „Per E-Mail“ sitzt in der Belegliste und im
  festgeschriebenen Beleg, außerdem wird der Versand direkt nach dem Festschreiben angeboten. Er öffnet
  Thunderbird mit Empfänger, Betreff, Text und dem PDF als Anhang. Gesendet wird erst in Thunderbird. Betreff
  und Text sind unter Einstellungen → E-Mail & PDF-Ablage als Vorlagen mit Platzhaltern einstellbar.
  Thunderbird wird automatisch gefunden oder kann dort gewählt werden
- PDF automatisch an einen Wunschort: Nach dem Festschreiben (auch bei Stornos) wird auf Wunsch eine Kopie des
  PDFs in einen frei gewählten Ordner gelegt, optional mit Unterordner je Jahr. Das Archiv bleibt unverändert

## [2.0.0] – 2026-10-10

Erste öffentliche Version (MIT-Lizenz).

- Windows-Installer (ohne Administratorrechte, Startmenü, optionale Desktop-Verknüpfung, Deinstallation
  über die Windows-Einstellungen; die Daten bleiben erhalten). Updates laufen über das neue Setup
- Einrichtungsassistent beim ersten Start: Firmendaten, Bankverbindung, Branche, Besteuerung, Logo und
  Sicherungsordner
- Branchenprofile unter Einstellungen → Branche: „Allgemein“ mit neutralen Startartikeln und Fahrtanlässen,
  „Energieberatung“ mit Fachartikeln, passenden Fahrtanlässen und dem Kundenimport aus Hottgenroth
- Updates direkt aus den öffentlichen GitHub-Releases, ohne Anmeldung und ohne GitHub CLI; der Download wird
  per SHA-256-Prüfsumme geprüft
- Kein eingebautes Logo mehr: Das eigene Logo wird in den Einstellungen gewählt. Startbild und Programmsymbol
  sind neutral
- Standard-Sicherungsordner: `Dokumente\KleinFaktura-Sicherung` (bestehende Einstellungen bleiben)
- Umstieg von der nicht veröffentlichten Vorgängerversion „EEE-Faktura“: Datenordner, Einstellungen und Logo
  werden automatisch übernommen, die Datenbank erhält das Profil „Energieberatung“
