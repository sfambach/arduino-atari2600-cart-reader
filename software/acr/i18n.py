"""User-visible texts in English and German."""
from __future__ import annotations

LANGUAGES = {"en": "English", "de": "Deutsch"}

_DE = {
    "Cartridge": "Cartridge",
    "Reader": "Reader",
    "Port": "Port",
    "Connect": "Verbinden",
    "Disconnect": "Trennen",
    "Search for the reader": "Reader suchen",
    "searching for the reader...": "suche den Reader...",
    "Searching for the reader...": "Suche den Reader...",
    "{count} readers found: choose one and connect": "{count} Reader gefunden: einen wählen und verbinden",
    "no reader found: plug it in and press ↻": "kein Reader gefunden: einstecken und ↻ drücken",
    "Also list serial ports without USB": "Auch serielle Ports ohne USB anzeigen",
    "Project on GitHub": "Projekt auf GitHub",
    "{version} on {board}": "{version} auf {board}",
    "Program": "Programm",
    "Firmware": "Firmware",
    "Reads Atari 2600 cartridges with an Arduino shield, including bankswitched games and multicarts, keeps them in a collection and plays them in Stella.":
        "Liest Atari-2600-Cartridges mit einem Arduino-Shield, auch mit Bankswitching und Multicarts, verwaltet sie in einer Sammlung und spielt sie in Stella.",
    "Scheme": "Bankswitching",
    "Auto (2K/4K/F8/F6/F4)": "Automatisch (2K/4K/F8/F6/F4)",
    "READ": "LESEN",
    "SAVE": "SPEICHERN",
    "PLAY": "SPIELEN",
    "Check": "Prüfen",
    "not connected": "nicht verbunden",
    "connected: {board}, firmware {version}": "verbunden: {board}, Firmware {version}",
    "Orientation": "Richtung",
    "Supply": "Versorgung",
    "ok": "ok",
    "reversed: turn the cartridge round": "verkehrt herum: Cartridge umdrehen",
    "off": "aus",
    "unknown": "unbekannt",
    "Reading {done} of {total} bytes": "Lese {done} von {total} Bytes",
    "Read {size} bytes, scheme {scheme}": "{size} Bytes gelesen, Schema {scheme}",
    "Title": "Titel",
    "Size": "Größe",
    "unknown game": "unbekanntes Spiel",
    "Hex": "Hex",
    "Library": "Sammlung",
    "Go to": "Gehe zu",
    "Find bytes": "Bytes suchen",
    "Compare with file...": "Mit Datei vergleichen...",
    "{count} differences": "{count} Unterschiede",
    "identical": "identisch",
    "not found": "nicht gefunden",
    "Bank {n}": "Bank {n}",
    "Play": "Spielen",
    "Remove": "Entfernen",
    "Remove {title} from the collection?": "{title} aus der Sammlung entfernen?",
    "File": "Datei",
    "Open ROM...": "ROM öffnen...",
    "Save ROM as...": "ROM speichern unter...",
    "Quit": "Beenden",
    "Update firmware...": "Firmware aktualisieren...",
    "Settings": "Einstellungen",
    "Clear collection...": "Sammlung leeren...",
    "Clear collection": "Sammlung leeren",
    "The collection is empty.": "Die Sammlung ist leer.",
    "Delete all {count} games and their ROM files from the collection? This cannot be undone.":
        "Alle {count} Spiele samt ROM-Dateien aus der Sammlung löschen? Das lässt sich nicht rückgängig machen.",
    "Stella path": "Pfad zu Stella",
    "Language": "Sprache",
    "Check for updates at start": "Beim Start nach Updates suchen",
    "Download game titles and covers": "Spieltitel und Cover herunterladen",
    "Language changes apply after a restart.": "Die Sprache wechselt nach einem Neustart.",
    "Help": "Hilfe",
    "Check for updates": "Nach Updates suchen",
    "About": "Über",
    "Error": "Fehler",
    "Stella not found: set its path in the settings.": "Stella nicht gefunden: Pfad in den Einstellungen eintragen.",
    "No ROM read yet.": "Noch kein ROM gelesen.",
    "Saved to the collection: {title}": "In der Sammlung gespeichert: {title}",
    "Version {version} is available.": "Version {version} ist verfügbar.",
    "Firmware {version} is available for your reader.": "Firmware {version} ist für deinen Reader verfügbar.",
    "Everything is up to date.": "Alles ist aktuell.",
    "No release found on GitHub.": "Kein Release auf GitHub gefunden.",
    "Open download page": "Download-Seite öffnen",
    "Firmware file (.hex)": "Firmware-Datei (.hex)",
    "Board": "Board",
    "Uploading firmware...": "Firmware wird übertragen...",
    "Firmware uploaded.": "Firmware übertragen.",
    "empty = latest firmware from GitHub": "leer = neueste Firmware von GitHub",
    "No firmware for {board} in the latest GitHub release.": "Keine Firmware für {board} im neuesten GitHub-Release.",
    "Update firmware now": "Firmware jetzt aktualisieren",
    "Multicart (next game at power-on)": "Multicart (nächstes Spiel beim Einschalten)",
    "Reading game {n}...": "Lese Spiel {n}...",
    "The game is not in the game list. If this is a multicart (e.g. 32 in 1), the reader only sees the game that is active right now. Read all games of the multicart?":
        "Das Spiel steht nicht in der Spieleliste. Ist das ein Multicart (z. B. 32 in 1), sieht der Reader nur das gerade aktive Spiel. Alle Spiele des Multicarts lesen?",
    "Read as multicart": "Als Multicart lesen",
    "Multicart: in Stella, Ctrl+R starts the next game.": "Multicart: In Stella startet Strg+R das nächste Spiel.",
    "Split multicart into the collection": "Multicart in die Sammlung aufteilen",
    "Splitting the multicart...": "Multicart wird aufgeteilt...",
    "{title}, game {n}": "{title}, Spiel {n}",
    "{count} games saved, {known} of them found in the game list": "{count} Spiele gespeichert, davon {known} in der Spieleliste gefunden",
    "Demo mode: simulated reader with a demo cartridge": "Demo-Modus: simulierter Reader mit Demo-Cartridge",
    "Demo cartridge": "Demo-Cartridge",
    "Board test": "Platinentest",
    "3. Measure lines (empty slot, multimeter)": "3. Leitungen messen (Slot leer, Multimeter)",
    "Self-test": "Selbsttest",
    "All off": "Alle aus",
    "pin": "Pin",
    "on": "an",
    "Pins 1-12, pin 1 bottom left · click a pin: red = high (5 V), orange = supply on, black = GND":
        "Pins 1-12, Pin 1 links unten · Pin anklicken: rot = high (5 V), orange = Versorgung an, schwarz = GND",
    "Empty slot. Click a pin to put it high (5 V); every other address and data line stays low (0 V). Data lines only with the supply off and an empty slot. Several pins can be high at once; pin 23 switches the cartridge supply. Measure at the slot against GND (pin 12).<br>With a cartridge: switch on pin 23 and A12 (pin 18): the ROM then drives the data lines, the reader reads them back (blue = 1, grey = 0); set the address with the other address pins.":
        "Slot leer. Pin anklicken, um ihn auf high (5 V) zu setzen; alle anderen Adress- und Datenleitungen bleiben low (0 V). Datenleitungen nur bei Versorgung aus und leerem Slot. Mehrere Pins können gleichzeitig high sein; Pin 23 schaltet die Cartridge-Versorgung. Am Slot gegen GND (Pin 12) messen.<br>Mit Cartridge: Pin 23 und A12 (Pin 18) einschalten: dann treibt das ROM die Datenleitungen, der Reader liest sie zurück (blau = 1, grau = 0); die Adresse mit den übrigen Adress-Pins einstellen.",
    "<b>ROM at ${addr}:</b> {byte} = {bits} (D7-D0). Compare with a reading on another board or with the ROM file.":
        "<b>ROM an ${addr}:</b> {byte} = {bits} (D7-D0). Mit dem Wert eines anderen Boards oder der ROM-Datei vergleichen.",
    "The cartridge supply is off: switch on pin 23 for a valid value.":
        "Cartridge-Versorgung ist aus: Pin 23 einschalten, sonst ist der Wert ungültig.",
    "<b>High:</b> {pins}. Expect about 5 V at these pins against GND (pin 12) and 0 V at every other bus pin. 0 V at a high pin: open connection between Arduino / MCP23017 / 74HC595 and the slot. 5 V at a low pin: short to a high one.":
        "<b>High:</b> {pins}. An diesen Pins etwa 5 V gegen GND (Pin 12), an allen anderen Bus-Pins 0 V. 0 V an einem High-Pin: offene Verbindung zwischen Arduino / MCP23017 / 74HC595 und Slot. 5 V an einem Low-Pin: Schluss zu einem High-Pin.",
    "Cartridge supply {state}: the reader measures {volts} V behind the BC327.": "Cartridge-Versorgung {state}: der Reader misst {volts} V hinter dem BC327.",
    "Measure lines": "Leitungen messen",
    "Measure lines...": "Leitungen messen...",
    "Slot seen from above on the board: pins 24-13": "Slot von oben auf die Platine gesehen: Pins 24-13",
    "Data lines can only be switched with the supply off and an empty slot.":
        "Datenleitungen lassen sich nur bei Versorgung aus und leerem Slot schalten.",
    "data lines only with an empty slot and the supply off":
        "Datenleitungen nur bei leerem Slot: es steckt eine Cartridge (oder eine Datenleitung hängt auf GND). Cartridge ziehen.",
    "A12 (pin 18) is off: the ROM is not selected and drives nothing. Switch on A12.":
        "A12 (Pin 18) ist aus: ROM nicht gewählt, es treibt nichts. A12 einschalten.",
    "Fetch": "Abrufen",
    "Address (hex):": "Adresse (hex):",
    "Enter the address in hex, e.g. 1FFC.": "Adresse hexadezimal eingeben, z. B. 1FFC.",
    "<b>Show the byte at an address:</b> cartridge in, enter the address in hex and press Fetch (switches on the supply, A12 CS and the address pins). Or by hand: pin 23 on, A12 CS (pin 18) on, then click the address pins; switching an address pin shows the new byte at once. A12 CS off: the ROM drives nothing, the value is gone.":
        "<b>Byte an einer Adresse anzeigen:</b> Cartridge stecken, Adresse hexadezimal eingeben, „Abrufen“ (schaltet Versorgung, A12 CS und die Adresspins ein). Oder von Hand: Pin 23 an, A12 CS (Pin 18) an, dann Adresspins anklicken; jedes Umschalten zeigt sofort das neue Byte. A12 CS aus: ROM treibt nichts, der Wert ist weg.",
    "Step 1 needs an empty slot. Take the cartridge out of the slot now.\n\nIs the slot empty?":
        "Schritt 1 braucht einen leeren Slot. Bitte jetzt die Cartridge aus dem Slot ziehen.\n\nIst der Slot leer?",
    "the same game after switching off and on (also after 5 s off): not a power-on multicart, or the cartridge supply does not switch off - run the board test":
        "Nach Aus- und Einschalten (auch nach 5 s aus) dasselbe Spiel: keine Einschalt-Multicard, oder die Cartridge-Versorgung schaltet nicht ab – Platinentest ausführen.",
    "All lines released.": "Alle Leitungen freigegeben.",
    "Board test...": "Platinentest...",
    "1. Test board (empty slot)": "1. Platine testen (Slot leer)",
    "2. Test with cartridge": "2. Mit Cartridge testen",
    "Copy report": "Bericht kopieren",
    "Testing...": "Teste...",
    "Step {n}": "Schritt {n}",
    "PASSED": "BESTANDEN",
    "FAILED": "FEHLER",
    "Board OK. Next: step 2 with a cartridge.": "Platine ok. Weiter mit Schritt 2 und einer Cartridge.",
    "A board this program has not seen before is connected. Run the board test now?":
        "Eine Platine, die das Programm noch nicht kennt, ist angeschlossen. Jetzt den Platinentest ausführen?",
    "Step 1 checks a new board before its first use: take any cartridge out of the slot. The cartridge supply stays off; only the weak pull-ups of the Arduino are used, so lines tied to GND or to each other are found.<br>Step 2 checks the basic function: insert a cartridge that is known to work, label towards pins 13-24.":
        "Schritt 1 prüft eine neue Platine vor der ersten Benutzung: Cartridge aus dem Slot nehmen. Die Cartridge-Versorgung bleibt aus; nur die schwachen Pull-ups des Arduino werden benutzt, so fallen Leitungen auf, die an GND oder aneinander hängen.<br>Schritt 2 prüft die Grundfunktion: eine Cartridge einstecken, die sicher funktioniert, Etikett zu den Pins 13-24.",
    "MCP23017 (address bus chip)": "MCP23017 (Adressbus-Baustein)",
    "All lines high with pull-ups": "Alle Leitungen high mit Pull-ups",
    "Shorts between lines": "Kurzschlüsse zwischen Leitungen",
    "Address lines (74HC595)": "Adressleitungen (74HC595)",
    "Cartridge supply off": "Cartridge-Versorgung aus",
    "Cartridge supply on": "Cartridge-Versorgung an",
    "Cartridge supply switches off": "Cartridge-Versorgung schaltet ab",
    "Cartridge orientation": "Richtung der Cartridge",
    "Supply with cartridge": "Versorgung mit Cartridge",
    "Reset vector": "Reset-Vektor",
    "Data lines": "Datenleitungen",
    "Address lines": "Adressleitungen",
    "2K cartridge": "2K-Cartridge",
    "Reading twice": "Zweimal lesen",
    "Cartridge answers": "Cartridge antwortet",
    "Slot plugged into a socket header? Its thin pins often make poor contact there (Mega shield, 29.11.2026): tin the slot pins lightly and plug it in again. Wiggling the slot while measuring shows a loose pin.":
        "Slot in eine Buchsenleiste gesteckt? Seine dünnen Pins haben dort oft schlechten Kontakt (Mega-Shield, 29.11.2026): Slot-Pins leicht verzinnen und wieder einstecken. Wackeln am Slot beim Messen zeigt einen losen Pin.",
    "Every data line reads 1: the cartridge does not answer at all. Is a cartridge inserted, pushed all the way in? Otherwise: no +5 V at slot pin 23 under load (measure while the test runs), GND missing at slot pins 12/24, or A12 (slot pin 18) never goes high.":
        "Alle Datenleitungen lesen 1: Die Cartridge antwortet gar nicht. Steckt eine Cartridge, ganz eingeschoben? Sonst: keine +5 V an Slot-Pin 23 unter Last (während des Tests messen), GND fehlt an Slot-Pin 12/24, oder A12 (Slot-Pin 18) geht nie auf high.",
    "No answer at I2C address 0x20. Check: MCP23017 turned round (notch), A0-A2 to GND, RESET to +5 V, VDD/VSS, SDA = A4 and SCL = A5, the two I2C pull-up resistors.":
        "Keine Antwort an I2C-Adresse 0x20. Prüfen: MCP23017 verdreht (Kerbe), A0-A2 an GND, RESET an +5 V, VDD/VSS, SDA = A4 und SCL = A5, die beiden I2C-Pull-up-Widerstände.",
    "The MCP23017 answers but does not keep its registers: bad joint on SDA/SCL, missing I2C pull-up or missing decoupling capacitor.":
        "Der MCP23017 antwortet, behält aber seine Register nicht: schlechte Lötstelle an SDA/SCL, fehlender I2C-Pull-up oder fehlender Abblockkondensator.",
    "These lines are low with only the pull-ups on. Remove any cartridge first. Otherwise: solder bridge to GND (slot pins 12 and 24) or to a GND track at the named slot pins.":
        "Diese Leitungen sind low, obwohl nur die Pull-ups an sind. Zuerst eine eventuell steckende Cartridge herausnehmen. Sonst: Lötbrücke nach GND (Slot-Pins 12 und 24) oder zu einer GND-Leiterbahn an den genannten Slot-Pins.",
    "X-Y: solder bridge between these two lines, mostly neighbouring slot pins or pins of the Arduino / MCP23017. X=1: the line does not go low: open joint at the Arduino or MCP23017 pin, or a short to +5 V (slot pin 23).":
        "X-Y: Lötbrücke zwischen diesen beiden Leitungen, meist benachbarte Slot-Pins oder Pins am Arduino / MCP23017. X=1: Die Leitung geht nicht auf low: offene Lötstelle am Arduino- oder MCP23017-Pin oder Kurzschluss nach +5 V (Slot-Pin 23).",
    "Information, not a fault: the outputs of the 74HC595 cannot be read back, so this test cannot find shorts between two address lines. Step 2 with a cartridge covers them; to check by hand, click A0-A12 one by one in the tab Measure lines and measure with a multimeter.":
        "Nur ein Hinweis, kein Fehler: Die Ausgänge der 74HC595 lassen sich nicht zurücklesen, daher findet dieser Test keine Kurzschlüsse zwischen zwei Adressleitungen. Schritt 2 mit Cartridge deckt sie ab; von Hand im Reiter „Leitungen messen“ A0–A12 einzeln anklicken und mit dem Multimeter messen.",
    "The cartridge supply is on although switched off: BC327 shorted or turned round (check the footprint), control line (D10, Mega D8) tied low.":
        "Die Cartridge-Versorgung ist an, obwohl sie aus sein soll: BC327 durchlegiert oder verdreht (Footprint prüfen), Steuerleitung (D10, Mega D8) hängt auf low.",
    "The cartridge supply does not come on: BC327 turned round or not soldered, base resistor missing, PTC fuse open, 10 kOhm sense resistor to A0 open.":
        "Die Cartridge-Versorgung kommt nicht: BC327 verdreht oder nicht gelötet, Basiswiderstand fehlt, PTC-Sicherung offen, 10-kOhm-Messwiderstand an A0 offen.",
    "The supply does not fall after switching off: BC327 shorted (collector-emitter), or no discharge path on the sense input.":
        "Die Versorgung fällt nach dem Abschalten nicht ab: BC327 durchlegiert (Kollektor-Emitter) oder kein Entladepfad am Messeingang.",
    "D2 (slot pin 11) reads low: cartridge turned round (label towards pins 13-24), or slot pin 11 shorted to GND.":
        "D2 (Slot-Pin 11) ist low: Cartridge verkehrt herum (Etikett zu den Pins 13-24) oder Slot-Pin 11 hat Schluss nach GND.",
    "The supply breaks down with the cartridge: short in the cartridge, PTC fuse trips, or the BC327 gets too little base current.":
        "Die Versorgung bricht mit Cartridge ein: Kurzschluss in der Cartridge, PTC-Sicherung löst aus oder der BC327 bekommt zu wenig Basisstrom.",
    "The reset vector does not point into the cartridge: no valid data. Clean the cartridge contacts, check A12 (slot pin 18) and the data bus.":
        "Der Reset-Vektor zeigt nicht in die Cartridge: keine gültigen Daten. Cartridge-Kontakte reinigen, A12 (Slot-Pin 18) und den Datenbus prüfen.",
    "These data lines never change (=0 always low, =1 always high or open): joint at the named slot pin, or a short to a neighbour.":
        "Diese Datenleitungen ändern sich nie (=0 immer low, =1 immer high oder offen): Lötstelle am genannten Slot-Pin oder Schluss zum Nachbarn.",
    "Switching these address lines changes nothing: open joint between Arduino / MCP23017 / 74HC595 and the named slot pin, or bad cartridge contact.":
        "Das Umschalten dieser Adressleitungen ändert nichts: offene Lötstelle zwischen Arduino / MCP23017 / 74HC595 und dem genannten Slot-Pin oder schlechter Cartridge-Kontakt.",
    "A11 has no effect: a 2K cartridge, not a fault. Use a 4K or bigger cartridge to test A11.":
        "A11 hat keine Wirkung: eine 2K-Cartridge, kein Fehler. Zum Prüfen von A11 eine Cartridge mit 4K oder mehr nehmen.",
    "Two reads differ: loose contact. Reseat and clean the cartridge, check the slot joints.":
        "Zwei Lesevorgänge unterscheiden sich: Wackelkontakt. Cartridge neu einstecken und reinigen, Lötstellen am Slot prüfen.",
}

_language = "en"


def set_language(code: str) -> None:
    global _language
    _language = code if code in LANGUAGES else "en"


def tr(text: str, **values: object) -> str:
    translated = _DE.get(text, text) if _language == "de" else text
    return translated.format(**values) if values else translated
