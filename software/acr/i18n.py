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
}

_language = "en"


def set_language(code: str) -> None:
    global _language
    _language = code if code in LANGUAGES else "en"


def tr(text: str, **values: object) -> str:
    translated = _DE.get(text, text) if _language == "de" else text
    return translated.format(**values) if values else translated
